import { useState } from "react";
import { useForm } from "react-hook-form";
import { useTranslation } from "react-i18next";

import { useSession } from "../features/auth/session";
import { ErreurApi } from "../services/api";

interface Champs {
  identifiant: string;
  motDePasse: string;
}

export function Connexion() {
  const { t } = useTranslation();
  const { connecter } = useSession();
  const [erreur, setErreur] = useState<string | null>(null);
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<Champs>();

  const soumettre = handleSubmit(async ({ identifiant, motDePasse }) => {
    setErreur(null);
    try {
      await connecter(identifiant, motDePasse);
    } catch (e) {
      setErreur(e instanceof ErreurApi ? e.message : String(e));
    }
  });

  const champ = "mt-1 mb-3 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 dark:border-slate-600 dark:bg-slate-800";

  return (
    <div className="grid min-h-screen place-items-center bg-gradient-to-br from-institution-900 to-institution-600 p-4">
      <form onSubmit={soumettre} noValidate className="w-full max-w-sm rounded-2xl bg-white p-7 shadow-xl dark:bg-slate-900 dark:text-slate-100">
        <p className="font-semibold">{t("app.nom")}</p>
        <p className="text-sm text-slate-500">{t("app.sousTitre")}</p>
        <h1 className="mt-5 mb-4 text-xl font-semibold">{t("connexion.titre")}</h1>

        <label htmlFor="identifiant" className="text-sm font-medium">
          {t("connexion.identifiant")}
        </label>
        <input
          id="identifiant"
          autoComplete="username"
          className={champ}
          aria-invalid={errors.identifiant ? true : undefined}
          aria-describedby={errors.identifiant ? "err-identifiant" : undefined}
          {...register("identifiant", { required: true })}
        />
        {errors.identifiant && (
          <p id="err-identifiant" className="-mt-2 mb-2 text-sm text-red-700">
            {t("connexion.obligatoire")}
          </p>
        )}

        <label htmlFor="mdp" className="text-sm font-medium">
          {t("connexion.motDePasse")}
        </label>
        <input
          id="mdp"
          type="password"
          autoComplete="current-password"
          className={champ}
          aria-invalid={errors.motDePasse ? true : undefined}
          {...register("motDePasse", { required: true })}
        />
        {errors.motDePasse && <p className="-mt-2 mb-2 text-sm text-red-700">{t("connexion.obligatoire")}</p>}

        {erreur && (
          <p role="alert" className="mb-3 rounded-lg bg-red-50 p-2 text-sm text-red-800">
            {erreur}
          </p>
        )}
        <button
          type="submit"
          disabled={isSubmitting}
          className="w-full rounded-lg bg-institution-600 px-4 py-2 font-medium text-white disabled:opacity-60"
        >
          {isSubmitting ? t("connexion.enCours") : t("connexion.valider")}
        </button>
      </form>
    </div>
  );
}
