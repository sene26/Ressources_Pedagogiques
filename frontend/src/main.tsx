import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Navigate, Route, Routes } from "react-router";

import "./i18n";
import "./index.css";
import { FournisseurSession, useSession } from "./features/auth/session";
import { Coque } from "./layouts/Coque";
import { Accueil } from "./pages/Accueil";
import { Comptes } from "./pages/Comptes";
import { Connexion } from "./pages/Connexion";
import { Etablissements } from "./pages/Etablissements";
import { MotDePasseOublie, Reinitialisation } from "./pages/MotDePasse";
import { Parametres } from "./pages/Parametres";

try {
  if (localStorage.getItem("pp.theme") === "sombre") document.documentElement.classList.add("dark");
} catch {
  /* thème clair par défaut */
}

const client = new QueryClient({ defaultOptions: { queries: { retry: 1, staleTime: 30_000 } } });

function Routage() {
  const { utilisateur, chargement } = useSession();
  if (chargement) return <p className="p-6">…</p>;
  if (!utilisateur) {
    return (
      <Routes>
        <Route path="mot-de-passe-oublie" element={<MotDePasseOublie />} />
        <Route path="reinitialiser" element={<Reinitialisation />} />
        <Route path="*" element={<Connexion />} />
      </Routes>
    );
  }
  return (
    <Routes>
      <Route element={<Coque />}>
        <Route index element={<Accueil />} />
        <Route path="etablissements" element={<Etablissements />} />
        <Route path="parametres" element={<Parametres />} />
        <Route path="comptes" element={<Comptes />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}

createRoot(document.getElementById("racine")!).render(
  <StrictMode>
    <QueryClientProvider client={client}>
      <BrowserRouter>
        <FournisseurSession>
          <Routage />
        </FournisseurSession>
      </BrowserRouter>
    </QueryClientProvider>
  </StrictMode>,
);
