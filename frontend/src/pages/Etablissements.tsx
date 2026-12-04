import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { useTranslation } from "react-i18next";

import { useSession } from "../features/auth/session";
import { ErreurApi, requete, type EtablissementApi, type Page } from "../services/api";

interface Region {
  id: number;
  nom: string;
}
interface TypeEtab {
  code: string;
  libelle: string;
}
interface Formulaire {
  nom: string;
  sigle: string;
  code_officiel: string;
  type_etablissement: string;
  region: string;
}

function FormulaireCreation() {
  const { t } = useTranslation();
  const client = useQueryClient();
  const [message, setMessage] = useState<string | null>(null);
  const regions = useQuery({ queryKey: ["regions"], queryFn: () => requete<Region[]>("/referentiels/regions/") });
  const types = useQuery({ queryKey: ["types"], queryFn: () => requete<TypeEtab[]>("/referentiels/types-etablissement/") });
  const { register, handleSubmit, reset } = useForm<Formulaire>();
  const creation = useMutation({
    mutationFn: (f: Formulaire) =>
      requete<EtablissementApi>("/etablissements/", {
        methode: "POST",
        corps: { ...f, region: Number(f.region), code_officiel: f.code_officiel || null },
      }),
    onSuccess: () => {
      setMessage(t("etablissements.cree"));
      reset();
      void client.invalidateQueries({ queryKey: ["etablissements"] });
    },
    onError: (e) => setMessage(e instanceof ErreurApi ? JSON.stringify(e.corps) : String(e)),
  });
  const champ = "rounded-lg border border-slate-300 bg-white px-2 py-1 dark:border-slate-600 dark:bg-slate-800";

  return (
    <form
      onSubmit={handleSubmit((f) => creation.mutate(f))}
      className="grid gap-3 rounded-xl border border-slate-300 bg-white p-4 md:grid-cols-3 dark:border-slate-700 dark:bg-slate-900"
    >
      <h2 className="font-semibold md:col-span-3">{t("etablissements.nouveau")}</h2>
      <label className="flex flex-col text-sm">
        {t("etablissements.nom")}
        <input className={champ} required {...register("nom", { required: true })} />
      </label>
      <label className="flex flex-col text-sm">
        {t("etablissements.sigle")}
        <input className={champ} {...register("sigle")} />
      </label>
      <label className="flex flex-col text-sm">
        {t("etablissements.code")}
        <input className={champ} {...register("code_officiel")} />
      </label>
      <label className="flex flex-col text-sm">
        {t("etablissements.type")}
        <select className={champ} required {...register("type_etablissement", { required: true })}>
          {types.data?.map((ty) => (
            <option key={ty.code} value={ty.code}>
              {ty.libelle}
            </option>
          ))}
        </select>
      </label>
      <label className="flex flex-col text-sm">
        {t("etablissements.region")}
        <select className={champ} required {...register("region", { required: true })}>
          {regions.data?.map((r) => (
            <option key={r.id} value={r.id}>
              {r.nom}
            </option>
          ))}
        </select>
      </label>
      <div className="flex items-end">
        <button type="submit" disabled={creation.isPending} className="rounded-lg bg-institution-600 px-4 py-2 text-white disabled:opacity-60">
          {t("etablissements.creer")}
        </button>
      </div>
      {message && (
        <p role="status" className="text-sm md:col-span-3">
          {message}
        </p>
      )}
    </form>
  );
}

export function Etablissements() {
  const { t } = useTranslation();
  const { utilisateur } = useSession();
  const liste = useQuery({
    queryKey: ["etablissements"],
    queryFn: () => requete<Page<EtablissementApi>>("/etablissements/"),
  });

  return (
    <div className="space-y-5">
      <h1 className="text-xl font-semibold">{t("etablissements.titre")}</h1>
      {utilisateur?.est_admin_plateforme && <FormulaireCreation />}
      <div className="overflow-x-auto rounded-xl border border-slate-300 bg-white dark:border-slate-700 dark:bg-slate-900">
        {liste.isPending && <p className="p-4">{t("commun.chargement")}</p>}
        {liste.isError && (
          <p role="alert" className="p-4 text-red-700">
            {t("commun.erreur", { message: liste.error.message })}
          </p>
        )}
        {liste.data && (
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-300 text-left dark:border-slate-700">
                <th className="p-3">{t("etablissements.nom")}</th>
                <th className="p-3">{t("etablissements.sigle")}</th>
                <th className="p-3">{t("etablissements.type")}</th>
                <th className="p-3">{t("etablissements.region")}</th>
                <th className="p-3">{t("etablissements.actif")}</th>
              </tr>
            </thead>
            <tbody>
              {liste.data.results.length === 0 && (
                <tr>
                  <td className="p-3" colSpan={5}>
                    {t("etablissements.vide")}
                  </td>
                </tr>
              )}
              {liste.data.results.map((e) => (
                <tr key={e.uuid} className="border-b border-slate-200 dark:border-slate-800">
                  <td className="p-3">{e.nom}</td>
                  <td className="p-3">{e.sigle}</td>
                  <td className="p-3">{e.type_etablissement}</td>
                  <td className="p-3">{e.region_nom}</td>
                  <td className="p-3">{e.actif ? t("commun.oui") : t("commun.non")}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
