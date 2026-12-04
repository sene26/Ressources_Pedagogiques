import { useState } from "react";
import { useTranslation } from "react-i18next";
import { NavLink, Outlet } from "react-router";

import { useSession } from "../features/auth/session";

function basculerTheme(): void {
  const sombre = document.documentElement.classList.toggle("dark");
  try {
    localStorage.setItem("pp.theme", sombre ? "sombre" : "clair");
  } catch {
    /* préférence non mémorisée */
  }
}

const lien = ({ isActive }: { isActive: boolean }) =>
  `block rounded-lg px-3 py-2 text-sm ${isActive ? "bg-white/15 text-white" : "text-blue-100 hover:bg-white/10"}`;

export function Coque() {
  const { t, i18n } = useTranslation();
  const { utilisateur, etablissement, changerEtablissement, deconnecter } = useSession();
  const [menuOuvert, setMenuOuvert] = useState(false);
  if (!utilisateur) return null;

  const estAdminEtab = etablissement?.roles.includes("ADMIN_ETAB") ?? false;

  return (
    <div className="min-h-screen bg-slate-100 text-slate-900 md:grid md:grid-cols-[232px_1fr] dark:bg-slate-950 dark:text-slate-100">
      <aside
        className={`${menuOuvert ? "block" : "hidden"} bg-institution-900 p-3 md:block`}
        aria-label={t("menu.principal")}
      >
        <div className="mb-4 flex items-center gap-2 px-2 font-semibold text-white">
          <span className="grid size-7 place-items-center rounded-lg bg-white font-bold text-institution-900">P</span>
          {t("app.nom")}
        </div>
        <nav className="space-y-1">
          <NavLink to="/" end className={lien}>
            {t("menu.accueil")}
          </NavLink>
          {(utilisateur.est_admin_plateforme || utilisateur.etablissements.length > 0) && (
            <NavLink to="/etablissements" className={lien}>
              {t("menu.etablissements")}
            </NavLink>
          )}
          {estAdminEtab && (
            <NavLink to="/comptes" className={lien}>
              {t("menu.comptes")}
            </NavLink>
          )}
          {etablissement && (
            <NavLink to="/parametres" className={lien}>
              {t("menu.parametres")}
            </NavLink>
          )}
        </nav>
      </aside>

      <div className="flex min-w-0 flex-col">
        <header className="flex flex-wrap items-center gap-3 border-b border-slate-300 bg-white px-4 py-2 dark:border-slate-700 dark:bg-slate-900">
          <button
            type="button"
            className="rounded-lg border border-slate-300 px-2 py-1 md:hidden dark:border-slate-600"
            aria-expanded={menuOuvert}
            onClick={() => setMenuOuvert((o) => !o)}
          >
            ☰ <span className="sr-only">{t("menu.principal")}</span>
          </button>
          <label className="flex items-center gap-2 text-sm">
            <span className="sr-only">{t("barre.etablissement")}</span>
            <select
              className="rounded-lg border border-slate-300 bg-white px-2 py-1 dark:border-slate-600 dark:bg-slate-800"
              value={etablissement?.uuid ?? ""}
              onChange={(e) => changerEtablissement(e.target.value)}
              disabled={utilisateur.etablissements.length === 0}
            >
              {utilisateur.etablissements.length === 0 && <option value="">{t("barre.aucunEtablissement")}</option>}
              {utilisateur.etablissements.map((e) => (
                <option key={e.uuid} value={e.uuid}>
                  {e.nom}
                </option>
              ))}
            </select>
          </label>
          <span className="flex-1" />
          <label className="text-sm">
            <span className="sr-only">{t("barre.langue")}</span>
            <select
              className="rounded-lg border border-slate-300 bg-white px-2 py-1 dark:border-slate-600 dark:bg-slate-800"
              value={i18n.language}
              onChange={(e) => void i18n.changeLanguage(e.target.value)}
            >
              <option value="fr">Français</option>
              <option value="en">English</option>
            </select>
          </label>
          <button
            type="button"
            onClick={basculerTheme}
            className="rounded-lg border border-slate-300 px-2 py-1 text-sm dark:border-slate-600"
          >
            {t("barre.theme")}
          </button>
          <button
            type="button"
            onClick={() => void deconnecter()}
            className="rounded-lg border border-slate-300 px-2 py-1 text-sm dark:border-slate-600"
          >
            {t("menu.deconnexion")}
          </button>
          <span
            className="grid size-8 place-items-center rounded-full bg-institution-100 text-sm font-bold text-institution-700"
            title={`${utilisateur.prenoms} ${utilisateur.nom}`}
            aria-hidden="true"
          >
            {utilisateur.prenoms.charAt(0)}
            {utilisateur.nom.charAt(0)}
          </span>
        </header>
        <main className="p-4 md:p-6" key={`${etablissement?.uuid ?? "aucun"}-${String(estAdminEtab)}`}>
          <Outlet />
        </main>
      </div>
    </div>
  );
}
