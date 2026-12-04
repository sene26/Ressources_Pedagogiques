import { QRCodeSVG } from "qrcode.react";
import { useState, type ReactNode } from "react";
import { useForm } from "react-hook-form";
import { useTranslation } from "react-i18next";
import { Link } from "react-router";

import { useSession } from "../features/auth/session";
import { messagesErreur, requete, type EtapeSecondFacteur, type SessionOuverte } from "../services/api";

const CHAMP = "mt-1 mb-3 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800";
const BOUTON = "w-full rounded-lg bg-institution-600 px-4 py-2 font-medium text-white disabled:opacity-60";

export function Cadre({ titre, children }: { titre: string; children: ReactNode }) {
  const { t } = useTranslation();
  return (
    <div className="grid min-h-screen place-items-center bg-gradient-to-br from-institution-900 to-institution-600 p-4">
      <div className="w-full max-w-sm rounded-2xl bg-white p-7 shadow-xl dark:bg-slate-900 dark:text-slate-100">
        <p className="font-semibold">{t("app.nom")}</p>
        <p className="text-sm text-slate-500">{t("app.sousTitre")}</p>
        <h1 className="mt-5 mb-4 text-xl font-semibold">{titre}</h1>
        {children}
      </div>
    </div>
  );
}

function Alerte({ message }: { message: string | null }) {
  if (!message) return null;
  return (
    <p role="alert" className="mb-3 rounded-lg bg-red-50 p-2 text-sm text-red-800">
      {message}
    </p>
  );
}

function Identifiants({ suite }: { suite: (e: EtapeSecondFacteur) => void }) {
  const { t } = useTranslation();
  const { connecter, ouvrir } = useSession();
  const [erreur, setErreur] = useState<string | null>(null);
  const { register, handleSubmit, formState } = useForm<{ identifiant: string; motDePasse: string }>();

  const soumettre = handleSubmit(async ({ identifiant, motDePasse }) => {
    setErreur(null);
    try {
      const r = await connecter(identifiant, motDePasse);
      if (r.etape === "connecte") ouvrir(r);
      else suite(r);
    } catch (e) {
      setErreur(messagesErreur(e));
    }
  });

  return (
    <form onSubmit={soumettre} noValidate>
      <label htmlFor="identifiant" className="text-sm font-medium">
        {t("connexion.identifiant")}
      </label>
      <input id="identifiant" autoComplete="username" className={CHAMP}
        aria-invalid={formState.errors.identifiant ? true : undefined} {...register("identifiant", { required: true })} />
      <label htmlFor="mdp" className="text-sm font-medium">
        {t("connexion.motDePasse")}
      </label>
      <input id="mdp" type="password" autoComplete="current-password" className={CHAMP}
        aria-invalid={formState.errors.motDePasse ? true : undefined} {...register("motDePasse", { required: true })} />
      {(formState.errors.identifiant || formState.errors.motDePasse) && (
        <p className="mb-2 text-sm text-red-700">{t("connexion.obligatoire")}</p>
      )}
      <Alerte message={erreur} />
      <button type="submit" disabled={formState.isSubmitting} className={BOUTON}>
        {formState.isSubmitting ? t("connexion.enCours") : t("connexion.valider")}
      </button>
      <p className="mt-4 text-center text-sm">
        <Link to="/mot-de-passe-oublie" className="text-institution-600 underline">
          {t("connexion.oubli")}
        </Link>
      </p>
    </form>
  );
}

function SaisieCode({ etape, suite }: { etape: EtapeSecondFacteur; suite: (s: SessionOuverte) => void }) {
  const { t } = useTranslation();
  const [erreur, setErreur] = useState<string | null>(null);
  const { register, handleSubmit, formState } = useForm<{ code: string }>();
  const soumettre = handleSubmit(async ({ code }) => {
    setErreur(null);
    try {
      suite(await requete<SessionOuverte>("/auth/second-facteur/", {
        methode: "POST", corps: { jeton_intermediaire: etape.jeton_intermediaire, code },
      }));
    } catch (e) {
      setErreur(messagesErreur(e));
    }
  });
  return (
    <form onSubmit={soumettre} noValidate>
      <p className="mb-3 text-sm">{t("deuxFacteurs.consigne")}</p>
      <label htmlFor="code" className="text-sm font-medium">
        {t("deuxFacteurs.code")}
      </label>
      <input id="code" inputMode="text" autoComplete="one-time-code" className={`${CHAMP} tracking-widest`}
        {...register("code", { required: true })} />
      <p className="-mt-2 mb-3 text-xs text-slate-500">{t("deuxFacteurs.secours")}</p>
      <Alerte message={erreur} />
      <button type="submit" disabled={formState.isSubmitting} className={BOUTON}>
        {t("deuxFacteurs.valider")}
      </button>
    </form>
  );
}

function Activation({ etape, suite }: { etape: EtapeSecondFacteur; suite: (s: SessionOuverte) => void }) {
  const { t } = useTranslation();
  const [provision, setProvision] = useState<{ secret: string; uri: string } | null>(null);
  const [erreur, setErreur] = useState<string | null>(null);
  const { register, handleSubmit, formState } = useForm<{ code: string }>();

  const demarrer = async () => {
    setErreur(null);
    try {
      setProvision(await requete<{ secret: string; uri: string }>("/auth/second-facteur/activation/", {
        methode: "POST", corps: { jeton_intermediaire: etape.jeton_intermediaire },
      }));
    } catch (e) {
      setErreur(messagesErreur(e));
    }
  };
  const confirmer = handleSubmit(async ({ code }) => {
    setErreur(null);
    try {
      suite(await requete<SessionOuverte>("/auth/second-facteur/confirmation/", {
        methode: "POST", corps: { jeton_intermediaire: etape.jeton_intermediaire, code },
      }));
    } catch (e) {
      setErreur(messagesErreur(e));
    }
  });

  if (!provision) {
    return (
      <div>
        <p className="mb-4 text-sm">{t("deuxFacteurs.activationExplication")}</p>
        <Alerte message={erreur} />
        <button type="button" onClick={() => void demarrer()} className={BOUTON}>
          {t("deuxFacteurs.activer")}
        </button>
      </div>
    );
  }
  return (
    <form onSubmit={confirmer} noValidate>
      <p className="mb-3 text-sm">{t("deuxFacteurs.scanner")}</p>
      <div className="mb-3 flex justify-center rounded-lg bg-white p-3">
        <QRCodeSVG value={provision.uri} size={168} title={t("deuxFacteurs.qr")} />
      </div>
      <p className="mb-3 text-xs break-all">
        {t("deuxFacteurs.cleManuelle")} <code className="font-mono">{provision.secret}</code>
      </p>
      <label htmlFor="code-activation" className="text-sm font-medium">
        {t("deuxFacteurs.code")}
      </label>
      <input id="code-activation" autoComplete="one-time-code" className={CHAMP} {...register("code", { required: true })} />
      <Alerte message={erreur} />
      <button type="submit" disabled={formState.isSubmitting} className={BOUTON}>
        {t("deuxFacteurs.confirmer")}
      </button>
    </form>
  );
}

function CodesSecours({ session }: { session: SessionOuverte }) {
  const { t } = useTranslation();
  const { ouvrir } = useSession();
  return (
    <div>
      <p className="mb-3 text-sm">{t("deuxFacteurs.codesExplication")}</p>
      <ul className="mb-4 grid grid-cols-2 gap-2 rounded-lg bg-slate-100 p-3 font-mono text-sm dark:bg-slate-800">
        {session.codes_secours?.map((c) => <li key={c}>{c}</li>)}
      </ul>
      <button type="button" onClick={() => ouvrir(session)} className={BOUTON}>
        {t("deuxFacteurs.codesNotes")}
      </button>
    </div>
  );
}

export function Connexion() {
  const { t } = useTranslation();
  const { ouvrir } = useSession();
  const [etape, setEtape] = useState<EtapeSecondFacteur | null>(null);
  const [aAfficher, setAAfficher] = useState<SessionOuverte | null>(null);

  const terminer = (s: SessionOuverte) => (s.codes_secours?.length ? setAAfficher(s) : ouvrir(s));

  if (aAfficher) return <Cadre titre={t("deuxFacteurs.codesTitre")}><CodesSecours session={aAfficher} /></Cadre>;
  if (etape?.etape === "activation_second_facteur") {
    return <Cadre titre={t("deuxFacteurs.activationTitre")}><Activation etape={etape} suite={terminer} /></Cadre>;
  }
  if (etape?.etape === "second_facteur") {
    return <Cadre titre={t("deuxFacteurs.titre")}><SaisieCode etape={etape} suite={terminer} /></Cadre>;
  }
  return <Cadre titre={t("connexion.titre")}><Identifiants suite={setEtape} /></Cadre>;
}
