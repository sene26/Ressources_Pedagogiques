"""Lecture et contrôle d'un fichier d'import de comptes CSV ou Excel (F-02).

Module sans dépendance à Django (openpyxl seulement pour Excel) : testable isolément.

Colonnes reconnues (l'ordre est libre, les accents et la casse des en-têtes sont ignorés) :
  identifiant*, nom*, prenoms*, roles, matricule, date_naissance, email, telephone
- `roles` : codes séparés par « | » (ex. « ENSEIGNANT|VALIDEUR ») ;
- `date_naissance` : AAAA-MM-JJ ou JJ/MM/AAAA.
"""
from __future__ import annotations

import csv
import io
import unicodedata
from dataclasses import dataclass, field
from datetime import date, datetime

from .identifiants import est_valide, normaliser_identifiant

OBLIGATOIRES = ("identifiant", "nom", "prenoms")
RECONNUES = OBLIGATOIRES + ("roles", "matricule", "date_naissance", "email", "telephone")
ALIAS = {"prenom": "prenoms", "role": "roles", "naissance": "date_naissance", "date_de_naissance": "date_naissance"}


class FichierInvalide(ValueError):
    pass


@dataclass
class LigneImport:
    numero: int  # numéro de ligne dans le fichier (en-tête = 1)
    donnees: dict = field(default_factory=dict)
    erreurs: list[str] = field(default_factory=list)

    @property
    def valide(self) -> bool:
        return not self.erreurs


def _cle_entete(brut) -> str:
    texte = unicodedata.normalize("NFKD", str(brut or "")).encode("ascii", "ignore").decode().strip().lower()
    texte = texte.replace(" ", "_").replace("-", "_")
    return ALIAS.get(texte, texte)


def _texte(valeur) -> str:
    if valeur is None:
        return ""
    if isinstance(valeur, float) and valeur.is_integer():  # numéro de téléphone lu comme nombre par Excel
        valeur = int(valeur)
    return str(valeur).strip()


class _PointVirgule(csv.excel):
    delimiter = ";"


def lire_csv(contenu: bytes) -> list[dict]:
    for encodage in ("utf-8-sig", "cp1252"):
        try:
            texte = contenu.decode(encodage)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise FichierInvalide("Encodage du fichier non reconnu (UTF-8 attendu).")
    echantillon = texte[:4096]
    try:
        dialecte = csv.Sniffer().sniff(echantillon, delimiters=";,\t")
    except csv.Error:
        dialecte = _PointVirgule
    lecteur = csv.reader(io.StringIO(texte), dialecte)
    return _lignes_en_dictionnaires(list(lecteur))


def lire_xlsx(contenu: bytes) -> list[dict]:
    from openpyxl import load_workbook

    try:
        classeur = load_workbook(io.BytesIO(contenu), read_only=True, data_only=True)
    except Exception as exc:  # noqa: BLE001 — tout fichier illisible est refusé avec un message clair
        raise FichierInvalide("Fichier Excel illisible.") from exc
    feuille = classeur.worksheets[0]
    lignes = [list(r) for r in feuille.iter_rows(values_only=True)]
    classeur.close()
    return _lignes_en_dictionnaires(lignes)


def _lignes_en_dictionnaires(lignes: list[list]) -> list[dict]:
    if not lignes:
        raise FichierInvalide("Fichier vide.")
    entetes = [_cle_entete(e) for e in lignes[0]]
    manquantes = [c for c in OBLIGATOIRES if c not in entetes]
    if manquantes:
        raise FichierInvalide(f"Colonnes obligatoires absentes : {', '.join(manquantes)}.")
    resultat = []
    for cellules in lignes[1:]:
        if not any(_texte(c) for c in cellules):
            resultat.append(None)  # ligne vide : conservée pour garder la numérotation
            continue
        resultat.append(
            {e: cellules[i] if i < len(cellules) else None for i, e in enumerate(entetes) if e in RECONNUES}
        )
    return resultat


def _date(valeur) -> date | None:
    if valeur in (None, ""):
        return None
    if isinstance(valeur, datetime):
        return valeur.date()
    if isinstance(valeur, date):
        return valeur
    texte = _texte(valeur)
    for format_ in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(texte, format_).date()
        except ValueError:
            continue
    raise ValueError(texte)


def valider(lignes: list[dict | None], roles_autorises: set[str], *, max_lignes: int = 5000) -> list[LigneImport]:
    """Contrôle chaque ligne ; aucune ligne n'est écartée silencieusement."""
    non_vides = [x for x in lignes if x is not None]
    if len(non_vides) > max_lignes:
        raise FichierInvalide(f"Trop de lignes ({len(non_vides)}) : maximum {max_lignes} par import.")
    resultat: list[LigneImport] = []
    vus: dict[str, int] = {}
    for index, brut in enumerate(lignes, start=2):
        if brut is None:
            continue
        ligne = LigneImport(numero=index)
        saisi = _texte(brut.get("identifiant"))
        identifiant = normaliser_identifiant(saisi)
        nom, prenoms = _texte(brut.get("nom")), _texte(brut.get("prenoms"))
        if not saisi:
            ligne.erreurs.append("identifiant manquant")
        elif not est_valide(identifiant):
            ligne.erreurs.append(f"identifiant invalide : « {saisi} »")
        elif identifiant in vus:
            ligne.erreurs.append(f"identifiant en double (déjà ligne {vus[identifiant]})")
        else:
            vus[identifiant] = index
        if not nom:
            ligne.erreurs.append("nom manquant")
        if not prenoms:
            ligne.erreurs.append("prénoms manquants")
        roles = [r.strip().upper() for r in _texte(brut.get("roles")).split("|") if r.strip()]
        inconnus = [r for r in roles if r not in roles_autorises]
        if inconnus:
            ligne.erreurs.append(f"rôle(s) non autorisé(s) : {', '.join(inconnus)}")
        try:
            naissance = _date(brut.get("date_naissance"))
        except ValueError:
            naissance = None
            ligne.erreurs.append("date de naissance invalide (AAAA-MM-JJ ou JJ/MM/AAAA)")
        if naissance and naissance > date.today():
            ligne.erreurs.append("date de naissance dans le futur")
        ligne.donnees = {
            "identifiant": identifiant, "nom": nom[:150], "prenoms": prenoms[:150], "roles": sorted(set(roles)),
            "matricule": _texte(brut.get("matricule"))[:50], "date_naissance": naissance,
        }
        resultat.append(ligne)
    return resultat
