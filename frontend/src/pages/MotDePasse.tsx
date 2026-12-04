import { useState } from "react";
import { useForm } from "react-hook-form";
import { useTranslation } from "react-i18next";
import { Link, useSearchParams } from "react-router";

import { messagesErreur, requete } from "../services/api";
import { Cadre } from "./Connexion";

const CHAMP = "mt-1 mb-3 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800";
const BOUTON = "w-full rounded-lg bg-institution-600 px-4 py-2 font-medium text-white disabled:opacity-60";

function Retour() {
  const { t } = useTranslation();
  return (
    <p className="mt-4 text-center text-sm">
      <Link to="/" className="text-institution-600 underline">
        {t("motDePasse.retour")}
      </Link>
    </p>
  );
}

export function MotDePasseOublie() {
  const { t } = useTranslation();
  const [message, setMessage] = useState<string | null>(null);
  const { register, handleSubmit, formState } = useForm<{ identifiant: string }>();
  const soumettre = handleSubmit(async ({ identifiant }) => {
    try {
      const r = await requete<{ detail: string }>("/auth/mot-de-passe/oubli/", { methode: "POST", corps: { identifiant } });
      setMessage(r.detail);
    } catch (e) {
      setMessage(messagesErreur(e));
    }
  });
  return (
    <Cadre titre={t("motDePasse.oubliTitre")}>
      {message ? (
        <p role="status" className="rounded-lg bg-institution-50 p-3 text-sm">
          {message}
        </p>
      ) : (
        <form onSubmit={soumettre} noValidate>
          <label htmlFor="identifiant" className="text-sm font-medium">
            {t("connexion.identifiant")}
          </label>
          <input id="identifiant" autoComplete="username" className={CHAMP} {...register("identifiant", { required: true })} />
          <button type="submit" disabled={formState.isSubmitting} className={BOUTON}>
            {t("motDePasse.envoyer")}
          </button>
        </form>
      )}
      <Retour />
    </Cadre>
  );
}

export function Reinitialisation() {
  const { t } = useTranslation();
  const [parametres] = useSearchParams();
  const jeton = parametres.get("jeton") ?? "";
  const [succes, setSucces] = useState<string | null>(null);
  const [erreur, setErreur] = useState<string | null>(null);
  const { register, handleSubmit, formState, watch } = useForm<{ motDePasse: string; confirmation: string }>();

  const soumettre = handleSubmit(async ({ motDePasse }) => {
    setErreur(null);
    try {
      const r = await requete<{ detail: string }>("/auth/mot-de-passe/reinitialiser/", {
        methode: "POST", corps: { jeton, mot_de_passe: motDePasse },
      });
      setSucces(r.detail);
    } catch (e) {
      setErreur(messagesErreur(e));
    }
  });

  return (
    <Cadre titre={t("motDePasse.nouveauTitre")}>
      {succes ? (
        <p role="status" className="rounded-lg bg-green-50 p-3 text-sm text-green-900">
          {succes}
        </p>
      ) : (
        <form onSubmit={soumettre} noValidate>
          <p className="mb-3 text-xs text-slate-500">{t("motDePasse.regles")}</p>
          <label htmlFor="mdp" className="text-sm font-medium">
            {t("motDePasse.nouveau")}
          </label>
          <input id="mdp" type="password" autoComplete="new-password" className={CHAMP}
            {...register("motDePasse", { required: true, minLength: 10 })} />
          <label htmlFor="mdp2" className="text-sm font-medium">
            {t("motDePasse.confirmation")}
          </label>
          <input id="mdp2" type="password" autoComplete="new-password" className={CHAMP}
            {...register("confirmation", { validate: (v) => v === watch("motDePasse") })} />
          {formState.errors.motDePasse && <p className="mb-2 text-sm text-red-700">{t("motDePasse.tropCourt")}</p>}
          {formState.errors.confirmation && <p className="mb-2 text-sm text-red-700">{t("motDePasse.differents")}</p>}
          {erreur && (
            <p role="alert" className="mb-3 rounded-lg bg-red-50 p-2 text-sm text-red-800">
              {erreur}
            </p>
          )}
          <button type="submit" disabled={formState.isSubmitting || !jeton} className={BOUTON}>
            {t("motDePasse.enregistrer")}
          </button>
        </form>
      )}
      <Retour />
    </Cadre>
  );
}
