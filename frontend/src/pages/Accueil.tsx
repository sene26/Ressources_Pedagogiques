import { useTranslation } from "react-i18next";

import { useSession } from "../features/auth/session";

export function Accueil() {
  const { t } = useTranslation();
  const { utilisateur, etablissement } = useSession();
  if (!utilisateur) return null;

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-xl font-semibold">{t("accueil.bonjour", { prenoms: utilisateur.prenoms })}</h1>
        {utilisateur.est_admin_plateforme && <p className="text-slate-600 dark:text-slate-400">{t("accueil.adminPlateforme")}</p>}
      </div>
      {etablissement && (
        <section className="rounded-xl border border-slate-300 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
          <h2 className="mb-2 font-semibold">
            {t("accueil.roles")} — {etablissement.nom}
          </h2>
          {etablissement.roles.length === 0 ? (
            <p>{t("accueil.aucunRole")}</p>
          ) : (
            <ul className="flex flex-wrap gap-2">
              {etablissement.roles.map((r) => (
                <li key={r} className="rounded-full bg-institution-100 px-3 py-1 text-sm font-medium text-institution-700">
                  {t(`roles.${r}`)}
                </li>
              ))}
            </ul>
          )}
        </section>
      )}
      <section className="rounded-xl border border-slate-300 bg-white p-4 dark:border-slate-700 dark:bg-slate-900">
        <h2 className="mb-2 font-semibold">{t("accueil.etablissements")}</h2>
        <ul className="list-disc pl-5">
          {utilisateur.etablissements.map((e) => (
            <li key={e.uuid}>{e.nom}</li>
          ))}
        </ul>
      </section>
    </div>
  );
}
