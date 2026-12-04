import i18n from "i18next";
import { initReactI18next } from "react-i18next";

import en from "./locales/en.json";
import fr from "./locales/fr.json";

function langueInitiale(): string {
  try {
    return localStorage.getItem("pp.langue") ?? "fr";
  } catch {
    return "fr";
  }
}

void i18n.use(initReactI18next).init({
  resources: { fr: { translation: fr }, en: { translation: en } },
  lng: langueInitiale(),
  fallbackLng: "fr",
  interpolation: { escapeValue: false },
});

i18n.on("languageChanged", (langue) => {
  document.documentElement.lang = langue;
  try {
    localStorage.setItem("pp.langue", langue);
  } catch {
    /* préférence non mémorisée */
  }
});

export default i18n;
