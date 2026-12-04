import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { useTranslation } from "react-i18next";

import { useSession } from "../features/auth/session";
import { ErreurApi, requete, type ParametreApi } from "../services/api";

function convertir(brut: string, modele: unknown): unknown {
  if (typeof modele === "boolean") return brut === "true";
  if (typeof modele === "number" || modele === null) return brut === "" ? null : Number(brut);
  return brut;
}

function LigneParametre({ p, modifiable }: { p: ParametreApi; modifiable: boolean }) {
  const { t } = useTranslation();
  const client = useQueryClient();
  const [valeur, setValeur] = useState(p.valeur === null ? "" : String(p.valeur));
  const [message, setMessage] = useState<string | null>(null);
  const enregistrement = useMutation({
    mutationFn: () =>
      requete<ParametreApi>(`/parametres/${encodeURIComponent(p.cle)}/`, {
        methode: "PUT",
        corps: { valeur: convertir(valeur, p.defaut ?? p.valeur) },
      }),
    onSuccess: () => {
      setMessage(t("parametres.enregistre"));
      void client.invalidateQueries({ queryKey: ["parametres"] });
    },
    onError: (e) => setMessage(e instanceof ErreurApi ? JSON.stringify(e.corps) : String(e)),
  });
  const id = `param-${p.cle}`;

  return (
    <tr className="border-b border-slate-200 align-top dark:border-slate-800">
      <td className="p-3">
        <label htmlFor={id} className="font-medium">
          {p.libelle}
        </label>
        <div className="text-xs text-slate-500">
          {p.cle} — {t("parametres.parDefaut")} : {p.defaut === null ? t("parametres.nonDefini") : String(p.defaut)}
        </div>
      </td>
      <td className="p-3">
        {typeof p.defaut === "boolean" ? (
          <select id={id} disabled={!modifiable} value={valeur} onChange={(e) => setValeur(e.target.value)}
            className="rounded-lg border border-slate-300 bg-white px-2 py-1 dark:border-slate-600 dark:bg-slate-800">
            <option value="true">{t("commun.oui")}</option>
            <option value="false">{t("commun.non")}</option>
          </select>
        ) : (
          <input id={id} disabled={!modifiable} value={valeur} onChange={(e) => setValeur(e.target.value)}
            className="w-40 rounded-lg border border-slate-300 bg-white px-2 py-1 dark:border-slate-600 dark:bg-slate-800" />
        )}
        {message && (
          <p role="status" className="mt-1 text-xs">
            {message}
          </p>
        )}
      </td>
      <td className="p-3">
        {modifiable && (
          <button type="button" onClick={() => enregistrement.mutate()} disabled={enregistrement.isPending}
            className="rounded-lg bg-institution-600 px-3 py-1 text-sm text-white disabled:opacity-60">
            {t("parametres.enregistrer")}
          </button>
        )}
      </td>
    </tr>
  );
}

export function Parametres() {
  const { t } = useTranslation();
  const { etablissement } = useSession();
  const modifiable = etablissement?.roles.includes("ADMIN_ETAB") ?? false;
  const requeteParams = useQuery({
    queryKey: ["parametres", etablissement?.uuid],
    queryFn: () => requete<ParametreApi[]>("/parametres/"),
    enabled: Boolean(etablissement),
  });

  return (
    <div className="space-y-4">
      <h1 className="text-xl font-semibold">
        {t("parametres.titre")} — {etablissement?.nom}
      </h1>
      {requeteParams.isPending && <p>{t("commun.chargement")}</p>}
      {requeteParams.isError && (
        <p role="alert" className="text-red-700">
          {t("commun.erreur", { message: requeteParams.error.message })}
        </p>
      )}
      {requeteParams.data && (
        <table className="w-full rounded-xl border border-slate-300 bg-white text-sm dark:border-slate-700 dark:bg-slate-900">
          <tbody>
            {requeteParams.data.map((p) => (
              <LigneParametre key={p.cle} p={p} modifiable={modifiable} />
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
