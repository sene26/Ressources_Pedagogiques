/**
 * Client de l'API REST /api/v1.
 * - Jeton d'accès conservé en mémoire uniquement (jamais dans localStorage).
 * - Jeton de rafraîchissement : cookie HttpOnly géré par le navigateur.
 * - En-tête X-Etablissement ajouté pour l'établissement actif.
 */
export const URL_API: string = import.meta.env.VITE_API_URL ?? "/api/v1";

let jetonAcces: string | null = null;
let etablissementActif: string | null = null;
let rafraichissementEnCours: Promise<boolean> | null = null;

export function definirJeton(jeton: string | null): void {
  jetonAcces = jeton;
}

export function definirEtablissement(uuid: string | null): void {
  etablissementActif = uuid;
}

export function etablissementCourant(): string | null {
  return etablissementActif;
}

export class ErreurApi extends Error {
  constructor(
    public readonly statut: number,
    public readonly corps: unknown,
  ) {
    super(messageErreur(corps, statut));
  }
}

function messageErreur(corps: unknown, statut: number): string {
  if (corps && typeof corps === "object" && "detail" in corps) {
    return String((corps as { detail: unknown }).detail);
  }
  return `Erreur ${statut}`;
}

export function construireEntetes(avecCorps: boolean): Record<string, string> {
  const entetes: Record<string, string> = { Accept: "application/json" };
  if (avecCorps) entetes["Content-Type"] = "application/json";
  if (jetonAcces) entetes.Authorization = `Bearer ${jetonAcces}`;
  if (etablissementActif) entetes["X-Etablissement"] = etablissementActif;
  return entetes;
}

export async function rafraichir(): Promise<boolean> {
  // Un seul rafraîchissement à la fois, même si plusieurs requêtes échouent ensemble.
  rafraichissementEnCours ??= fetch(`${URL_API}/auth/rafraichir/`, { method: "POST", credentials: "include" })
    .then(async (r) => {
      if (!r.ok) {
        definirJeton(null);
        return false;
      }
      definirJeton(((await r.json()) as { acces: string }).acces);
      return true;
    })
    .catch(() => false)
    .finally(() => {
      rafraichissementEnCours = null;
    });
  return rafraichissementEnCours;
}

export async function requete<T>(chemin: string, options: { methode?: string; corps?: unknown } = {}, reessai = true): Promise<T> {
  const reponse = await fetch(`${URL_API}${chemin}`, {
    method: options.methode ?? "GET",
    headers: construireEntetes(options.corps !== undefined),
    body: options.corps !== undefined ? JSON.stringify(options.corps) : undefined,
    credentials: "include",
  });
  if (reponse.status === 401 && reessai && (await rafraichir())) {
    return requete<T>(chemin, options, false);
  }
  const texte = await reponse.text();
  const corps: unknown = texte ? JSON.parse(texte) : null;
  if (!reponse.ok) throw new ErreurApi(reponse.status, corps);
  return corps as T;
}

// --- Types des ressources du sprint 1 ------------------------------------------------
export interface AppartenanceApi {
  uuid: string;
  nom: string;
  sigle: string;
  statut: string;
  roles: string[];
}

export interface UtilisateurApi {
  uuid: string;
  identifiant: string;
  nom: string;
  prenoms: string;
  langue: string;
  est_admin_plateforme: boolean;
  etablissements: AppartenanceApi[];
}

export interface EtablissementApi {
  uuid: string;
  nom: string;
  sigle: string;
  code_officiel: string | null;
  type_etablissement: string;
  region: number;
  region_nom: string;
  devise: string;
  actif: boolean;
}

export interface Page<T> {
  count: number;
  results: T[];
}

export interface ParametreApi {
  cle: string;
  libelle: string;
  valeur: unknown;
  defaut: unknown;
  personnalise: boolean;
}

export interface SessionOuverte {
  etape: "connecte";
  acces: string;
  utilisateur: UtilisateurApi;
  codes_secours?: string[];
}

export interface EtapeSecondFacteur {
  etape: "second_facteur" | "activation_second_facteur";
  jeton_intermediaire: string;
}

export type ReponseConnexion = SessionOuverte | EtapeSecondFacteur;

export interface CompteApi {
  uuid: string;
  identifiant: string;
  nom: string;
  prenoms: string;
  email: string | null;
  telephone: string | null;
  statut: "ACTIVE" | "SUSPENDUE" | "CLOSE";
  matricule: string;
  roles: string[];
  totp_actif: boolean;
  compte_active: boolean;
  derniere_connexion: string | null;
}

export interface RoleApi {
  code: string;
  libelle: string;
  exige_2fa: boolean;
}

export interface RapportImport {
  simulation: boolean;
  total: number;
  crees: number;
  rattaches: number;
  erreurs: { ligne: number; messages: string[] }[];
}

/** Envoi multipart (fichiers) : pas de Content-Type, le navigateur pose la frontière. */
export async function envoyerFormulaire<T>(chemin: string, donnees: FormData, reessai = true): Promise<T> {
  const entetes = construireEntetes(false);
  const reponse = await fetch(`${URL_API}${chemin}`, { method: "POST", headers: entetes, body: donnees, credentials: "include" });
  if (reponse.status === 401 && reessai && (await rafraichir())) return envoyerFormulaire<T>(chemin, donnees, false);
  const texte = await reponse.text();
  const corps: unknown = texte ? JSON.parse(texte) : null;
  if (!reponse.ok) throw new ErreurApi(reponse.status, corps);
  return corps as T;
}

/** Message lisible à partir d'une erreur de validation DRF ({champ: [messages]} ou {detail}). */
export function messagesErreur(e: unknown): string {
  if (!(e instanceof ErreurApi)) return String(e);
  const corps = e.corps;
  if (corps && typeof corps === "object") {
    return Object.entries(corps as Record<string, unknown>)
      .map(([cle, v]) => `${cle === "detail" ? "" : `${cle} : `}${Array.isArray(v) ? v.join(" ") : String(v)}`)
      .join(" · ");
  }
  return e.message;
}
