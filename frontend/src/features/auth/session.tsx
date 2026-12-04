import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

import {
  definirEtablissement,
  definirJeton,
  rafraichir,
  requete,
  type AppartenanceApi,
  type ReponseConnexion,
  type SessionOuverte,
  type UtilisateurApi,
} from "../../services/api";

interface Session {
  utilisateur: UtilisateurApi | null;
  etablissement: AppartenanceApi | null;
  chargement: boolean;
  /** Première étape : renvoie la réponse pour que l'écran enchaîne sur le second facteur si besoin. */
  connecter: (identifiant: string, motDePasse: string) => Promise<ReponseConnexion>;
  /** Ouvre la session après la dernière étape de connexion. */
  ouvrir: (session: SessionOuverte) => void;
  deconnecter: () => Promise<void>;
  changerEtablissement: (uuid: string) => void;
}

const ContexteSession = createContext<Session | null>(null);
const CLE_ETAB = "pp.etablissement"; // simple préférence d'affichage, aucune donnée sensible

function choisirEtablissement(u: UtilisateurApi, prefere: string | null): AppartenanceApi | null {
  return u.etablissements.find((e) => e.uuid === prefere) ?? u.etablissements[0] ?? null;
}

function lirePreference(): string | null {
  try {
    return localStorage.getItem(CLE_ETAB);
  } catch {
    return null;
  }
}

export function FournisseurSession({ children }: { children: ReactNode }) {
  const [utilisateur, setUtilisateur] = useState<UtilisateurApi | null>(null);
  const [etablissement, setEtablissement] = useState<AppartenanceApi | null>(null);
  const [chargement, setChargement] = useState(true);

  const appliquer = useCallback((u: UtilisateurApi | null) => {
    setUtilisateur(u);
    const etab = u ? choisirEtablissement(u, lirePreference()) : null;
    definirEtablissement(etab?.uuid ?? null);
    setEtablissement(etab);
  }, []);

  // Reprise de session au chargement grâce au cookie de rafraîchissement.
  useEffect(() => {
    rafraichir()
      .then(async (ok) => appliquer(ok ? await requete<UtilisateurApi>("/moi/") : null))
      .catch(() => appliquer(null))
      .finally(() => setChargement(false));
  }, [appliquer]);

  const connecter = useCallback(
    async (identifiant: string, motDePasse: string) => {
      return requete<ReponseConnexion>("/auth/connexion/", {
        methode: "POST",
        corps: { identifiant, mot_de_passe: motDePasse },
      });
    },
    [],
  );

  const ouvrir = useCallback(
    (session: SessionOuverte) => {
      definirJeton(session.acces);
      appliquer(session.utilisateur);
    },
    [appliquer],
  );

  const deconnecter = useCallback(async () => {
    await requete("/auth/deconnexion/", { methode: "POST" }).catch(() => undefined);
    definirJeton(null);
    appliquer(null);
  }, [appliquer]);

  const changerEtablissement = useCallback(
    (uuid: string) => {
      const etab = utilisateur?.etablissements.find((e) => e.uuid === uuid) ?? null;
      if (!etab) return;
      try {
        localStorage.setItem(CLE_ETAB, uuid);
      } catch {
        /* stockage indisponible : la préférence n'est simplement pas mémorisée */
      }
      definirEtablissement(uuid);
      setEtablissement(etab);
    },
    [utilisateur],
  );

  const valeur = useMemo(
    () => ({ utilisateur, etablissement, chargement, connecter, ouvrir, deconnecter, changerEtablissement }),
    [utilisateur, etablissement, chargement, connecter, ouvrir, deconnecter, changerEtablissement],
  );
  return <ContexteSession.Provider value={valeur}>{children}</ContexteSession.Provider>;
}

export function useSession(): Session {
  const s = useContext(ContexteSession);
  if (!s) throw new Error("useSession doit être utilisé dans FournisseurSession");
  return s;
}
