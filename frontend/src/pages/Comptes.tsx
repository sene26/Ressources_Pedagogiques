import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { useTranslation } from "react-i18next";

import { useSession } from "../features/auth/session";
import {
  envoyerFormulaire,
  messagesErreur,
  requete,
  type CompteApi,
  type Page,
  type RapportImport,
  type RoleApi,
} from "../services/api";

const CHAMP = "rounded-lg border border-slate-300 bg-white px-2 py-1 dark:border-slate-600 dark:bg-slate-800";
const BOUTON = "rounded-lg bg-institution-600 px-3 py-1.5 text-sm text-white disabled:opacity-60";
const BOUTON_SECONDAIRE = "rounded-lg border border-slate-300 px-2 py-1 text-xs dark:border-slate-600";
const CARTE = "rounded-xl border border-slate-300 bg-white p-4 dark:border-slate-700 dark:bg-slate-900";

function useRoles() {
  return useQuery({ queryKey: ["roles"], queryFn: () => requete<RoleApi[]>("/roles/"), staleTime: Infinity });
}

function CasesRoles({ valeur, onChange }: { valeur: string[]; onChange: (v: string[]) => void }) {
  const { t } = useTranslation();
  const roles = useRoles();
  return (
    <fieldset className="flex flex-wrap gap-x-4 gap-y-1">
      <legend className="sr-only">{t("comptes.roles")}</legend>
      {roles.data?.map((r) => (
        <label key={r.code} className="flex items-center gap-1 text-sm">
          <input type="checkbox" checked={valeur.includes(r.code)}
            onChange={(e) => onChange(e.target.checked ? [...valeur, r.code] : valeur.filter((c) => c !== r.code))} />
          {t(`roles.${r.code}`)}
        </label>
      ))}
    </fieldset>
  );
}

function Creation() {
  const { t } = useTranslation();
  const client = useQueryClient();
  const [roles, setRoles] = useState<string[]>([]);
  const [message, setMessage] = useState<string | null>(null);
  const { register, handleSubmit, reset } = useForm<{ identifiant: string; nom: string; prenoms: string; matricule: string }>();
  const creation = useMutation({
    mutationFn: (f: { identifiant: string; nom: string; prenoms: string; matricule: string }) =>
      requete<CompteApi>("/comptes/", { methode: "POST", corps: { ...f, roles } }),
    onSuccess: (c) => {
      setMessage(c.compte_active ? t("comptes.rattache") : t("comptes.cree"));
      reset();
      setRoles([]);
      void client.invalidateQueries({ queryKey: ["comptes"] });
    },
    onError: (e) => setMessage(messagesErreur(e)),
  });
  return (
    <form onSubmit={handleSubmit((f) => creation.mutate(f))} className={`${CARTE} grid gap-3 md:grid-cols-4`}>
      <h2 className="font-semibold md:col-span-4">{t("comptes.nouveau")}</h2>
      <label className="flex flex-col text-sm">
        {t("connexion.identifiant")}
        <input className={CHAMP} required {...register("identifiant", { required: true })} />
      </label>
      <label className="flex flex-col text-sm">
        {t("comptes.nom")}
        <input className={CHAMP} required {...register("nom", { required: true })} />
      </label>
      <label className="flex flex-col text-sm">
        {t("comptes.prenoms")}
        <input className={CHAMP} required {...register("prenoms", { required: true })} />
      </label>
      <label className="flex flex-col text-sm">
        {t("comptes.matricule")}
        <input className={CHAMP} {...register("matricule")} />
      </label>
      <div className="md:col-span-3">
        <CasesRoles valeur={roles} onChange={setRoles} />
      </div>
      <div className="flex items-end justify-end">
        <button type="submit" disabled={creation.isPending} className={BOUTON}>
          {t("comptes.creer")}
        </button>
      </div>
      {message && (
        <p role="status" className="text-sm md:col-span-4">
          {message}
        </p>
      )}
    </form>
  );
}

function Import() {
  const { t } = useTranslation();
  const client = useQueryClient();
  const [fichier, setFichier] = useState<File | null>(null);
  const [rapport, setRapport] = useState<RapportImport | null>(null);
  const [erreur, setErreur] = useState<string | null>(null);
  const envoi = useMutation({
    mutationFn: (simulation: boolean) => {
      const donnees = new FormData();
      donnees.append("fichier", fichier as File);
      donnees.append("simulation", String(simulation));
      return envoyerFormulaire<RapportImport>("/comptes/import/", donnees);
    },
    onSuccess: (r) => {
      setErreur(null);
      setRapport(r);
      if (!r.simulation) void client.invalidateQueries({ queryKey: ["comptes"] });
    },
    onError: (e) => {
      setRapport(null);
      setErreur(messagesErreur(e));
    },
  });

  return (
    <section className={`${CARTE} space-y-3`}>
      <h2 className="font-semibold">{t("comptes.import")}</h2>
      <p className="text-xs text-slate-500">{t("comptes.importFormat")}</p>
      <div className="flex flex-wrap items-center gap-2">
        <label className="text-sm">
          <span className="sr-only">{t("comptes.fichier")}</span>
          <input type="file" accept=".csv,.xlsx" onChange={(e) => { setFichier(e.target.files?.[0] ?? null); setRapport(null); }} />
        </label>
        <button type="button" className={BOUTON_SECONDAIRE} disabled={!fichier || envoi.isPending} onClick={() => envoi.mutate(true)}>
          {t("comptes.simuler")}
        </button>
        <button type="button" className={BOUTON} disabled={!fichier || envoi.isPending || !rapport?.simulation}
          onClick={() => envoi.mutate(false)} title={t("comptes.simulerDabord")}>
          {t("comptes.importer")}
        </button>
      </div>
      {erreur && <p role="alert" className="text-sm text-red-700">{erreur}</p>}
      {rapport && (
        <div role="status" className="text-sm">
          <p className="font-medium">
            {rapport.simulation ? t("comptes.resultatSimulation") : t("comptes.resultatImport")} :{" "}
            {t("comptes.bilan", { total: rapport.total, crees: rapport.crees, rattaches: rapport.rattaches, erreurs: rapport.erreurs.length })}
          </p>
          {rapport.erreurs.length > 0 && (
            <table className="mt-2 w-full text-xs">
              <thead>
                <tr className="text-left"><th className="p-1">{t("comptes.ligne")}</th><th className="p-1">{t("comptes.problemes")}</th></tr>
              </thead>
              <tbody>
                {rapport.erreurs.map((e) => (
                  <tr key={e.ligne} className="border-t border-slate-200 dark:border-slate-700">
                    <td className="p-1">{e.ligne}</td>
                    <td className="p-1">{e.messages.join(" ; ")}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}
    </section>
  );
}

function LigneCompte({ compte, moi }: { compte: CompteApi; moi: boolean }) {
  const { t } = useTranslation();
  const client = useQueryClient();
  const [edition, setEdition] = useState(false);
  const [roles, setRoles] = useState(compte.roles);
  const [message, setMessage] = useState<string | null>(null);
  const rafraichir = () => void client.invalidateQueries({ queryKey: ["comptes"] });
  const action = useMutation({
    mutationFn: ({ chemin, methode, corps }: { chemin: string; methode: string; corps?: unknown }) =>
      requete<CompteApi | { detail: string }>(`/comptes/${compte.uuid}/${chemin}`, { methode, corps }),
    onSuccess: (r) => {
      setMessage("detail" in r ? r.detail : t("comptes.enregistre"));
      setEdition(false);
      rafraichir();
    },
    onError: (e) => setMessage(messagesErreur(e)),
  });
  const suspendu = compte.statut !== "ACTIVE";

  return (
    <tr className="border-b border-slate-200 align-top dark:border-slate-800">
      <td className="p-2">
        <div className="font-medium">{compte.prenoms} {compte.nom}</div>
        <div className="text-xs text-slate-500">{compte.identifiant}{compte.matricule && ` · ${compte.matricule}`}</div>
      </td>
      <td className="p-2">
        {edition ? (
          <div className="space-y-2">
            <CasesRoles valeur={roles} onChange={setRoles} />
            <button type="button" className={BOUTON} onClick={() => action.mutate({ chemin: "roles/", methode: "PUT", corps: { roles } })}>
              {t("comptes.enregistrer")}
            </button>
          </div>
        ) : (
          <span className="text-sm">{compte.roles.map((r) => t(`roles.${r}`)).join(", ") || "—"}</span>
        )}
      </td>
      <td className="p-2 text-xs">
        <div>{suspendu ? t("comptes.suspendu") : t("comptes.actif")}</div>
        <div>{compte.compte_active ? t("comptes.motDePasseDefini") : t("comptes.enAttenteActivation")}</div>
        <div>{compte.totp_actif ? t("comptes.deuxFacteursActive") : t("comptes.deuxFacteursInactive")}</div>
      </td>
      <td className="space-y-1 p-2">
        <div className="flex flex-wrap gap-1">
          <button type="button" className={BOUTON_SECONDAIRE} onClick={() => { setRoles(compte.roles); setEdition((x) => !x); }}>
            {t("comptes.modifierRoles")}
          </button>
          {!moi && (
            <button type="button" className={BOUTON_SECONDAIRE}
              onClick={() => action.mutate({ chemin: "", methode: "PATCH", corps: { statut: suspendu ? "ACTIVE" : "SUSPENDUE" } })}>
              {suspendu ? t("comptes.reactiver") : t("comptes.suspendre")}
            </button>
          )}
          {!compte.compte_active && (
            <button type="button" className={BOUTON_SECONDAIRE} onClick={() => action.mutate({ chemin: "activation/", methode: "POST" })}>
              {t("comptes.renvoyerActivation")}
            </button>
          )}
          {compte.totp_actif && !moi && (
            <button type="button" className={BOUTON_SECONDAIRE}
              onClick={() => { if (window.confirm(t("comptes.confirmer2fa"))) action.mutate({ chemin: "second-facteur/reinitialiser/", methode: "POST" }); }}>
              {t("comptes.reinitialiser2fa")}
            </button>
          )}
        </div>
        {message && <p role="status" className="text-xs">{message}</p>}
      </td>
    </tr>
  );
}

export function Comptes() {
  const { t } = useTranslation();
  const { utilisateur, etablissement } = useSession();
  const [recherche, setRecherche] = useState("");
  const [page, setPage] = useState(1);
  const liste = useQuery({
    queryKey: ["comptes", etablissement?.uuid, recherche, page],
    queryFn: () => requete<Page<CompteApi>>(`/comptes/?q=${encodeURIComponent(recherche)}&page=${page}`),
    enabled: Boolean(etablissement),
  });
  const pages = liste.data ? Math.max(1, Math.ceil(liste.data.count / 25)) : 1;

  return (
    <div className="space-y-5">
      <h1 className="text-xl font-semibold">{t("comptes.titre")} — {etablissement?.nom}</h1>
      <Creation />
      <Import />
      <section className={CARTE}>
        <label className="mb-3 flex items-center gap-2 text-sm">
          {t("comptes.rechercher")}
          <input className={CHAMP} value={recherche} onChange={(e) => { setRecherche(e.target.value); setPage(1); }} />
        </label>
        {liste.isPending && <p>{t("commun.chargement")}</p>}
        {liste.isError && <p role="alert" className="text-red-700">{t("commun.erreur", { message: liste.error.message })}</p>}
        {liste.data && (
          <>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-slate-300 text-left dark:border-slate-700">
                    <th className="p-2">{t("comptes.personne")}</th>
                    <th className="p-2">{t("comptes.roles")}</th>
                    <th className="p-2">{t("comptes.etat")}</th>
                    <th className="p-2">{t("comptes.actions")}</th>
                  </tr>
                </thead>
                <tbody>
                  {liste.data.results.map((c) => (
                    <LigneCompte key={c.uuid} compte={c} moi={c.uuid === utilisateur?.uuid} />
                  ))}
                </tbody>
              </table>
            </div>
            <div className="mt-3 flex items-center gap-2 text-sm">
              <button type="button" className={BOUTON_SECONDAIRE} disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>‹</button>
              <span>{t("comptes.page", { page, pages, total: liste.data.count })}</span>
              <button type="button" className={BOUTON_SECONDAIRE} disabled={page >= pages} onClick={() => setPage((p) => p + 1)}>›</button>
            </div>
          </>
        )}
      </section>
    </div>
  );
}
