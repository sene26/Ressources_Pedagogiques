import { afterEach, describe, expect, it, vi } from "vitest";

import { construireEntetes, definirEtablissement, definirJeton, ErreurApi, requete } from "../src/services/api";

afterEach(() => {
  definirJeton(null);
  definirEtablissement(null);
  vi.restoreAllMocks();
});

describe("en-têtes", () => {
  it("n'envoie ni jeton ni établissement par défaut", () => {
    expect(construireEntetes(false)).toEqual({ Accept: "application/json" });
  });

  it("ajoute le jeton et l'établissement actif", () => {
    definirJeton("abc");
    definirEtablissement("11111111-1111-1111-1111-111111111111");
    const e = construireEntetes(true);
    expect(e.Authorization).toBe("Bearer abc");
    expect(e["X-Etablissement"]).toBe("11111111-1111-1111-1111-111111111111");
    expect(e["Content-Type"]).toBe("application/json");
  });
});

describe("requete", () => {
  it("rafraîchit le jeton une fois sur 401 puis rejoue la requête", async () => {
    const appels: string[] = [];
    vi.stubGlobal("fetch", vi.fn(async (url: string) => {
      appels.push(url);
      if (url.endsWith("/moi/") && appels.length === 1) return new Response("{}", { status: 401 });
      if (url.endsWith("/auth/rafraichir/")) return new Response(JSON.stringify({ acces: "nouveau" }), { status: 200 });
      return new Response(JSON.stringify({ ok: true }), { status: 200 });
    }));
    await expect(requete("/moi/")).resolves.toEqual({ ok: true });
    expect(appels.map((u) => u.replace(/^.*\/api\/v1/, ""))).toEqual(["/moi/", "/auth/rafraichir/", "/moi/"]);
  });

  it("transmet le message d'erreur de l'API", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ detail: "Établissement non autorisé." }), { status: 403 })));
    await expect(requete("/parametres/")).rejects.toThrowError(new ErreurApi(403, { detail: "Établissement non autorisé." }).message);
  });
});

describe("messagesErreur", async () => {
  const { messagesErreur } = await import("../src/services/api");
  it("met en forme les erreurs de validation par champ", () => {
    expect(messagesErreur(new ErreurApi(400, { roles: ["Rôle non attribuable : X"] }))).toBe("roles : Rôle non attribuable : X");
    expect(messagesErreur(new ErreurApi(401, { detail: "Code incorrect." }))).toBe("Code incorrect.");
  });
});
