"use client";

import { createContext, ReactNode, useContext, useEffect, useState } from "react";
import { vi, type TranslationDict } from "@/locales/vi";
import { en } from "@/locales/en";

export type Lang = "vi" | "en";

interface LanguageContextType {
  lang: Lang;
  setLang: (lang: Lang) => void;
  toggleLang: () => void;
  t: TranslationDict;
}

const DICTS: Record<Lang, TranslationDict> = { vi, en };

const LanguageContext = createContext<LanguageContextType>({
  lang: "vi",
  setLang: () => {},
  toggleLang: () => {},
  t: vi,
});

export const LanguageProvider = ({ children }: { children: ReactNode }) => {
  const [lang, setLangState] = useState<Lang>("vi");

  useEffect(() => {
    const stored = localStorage.getItem("speakcv_lang");
    const active: Lang = stored === "en" ? "en" : "vi";
    setLangState(active);
    document.documentElement.lang = active;
  }, []);

  const setLang = (next: Lang) => {
    setLangState(next);
    localStorage.setItem("speakcv_lang", next);
    document.documentElement.lang = next;
  };

  const toggleLang = () => {
    setLang(lang === "vi" ? "en" : "vi");
  };

  return (
    <LanguageContext.Provider value={{ lang, setLang, toggleLang, t: DICTS[lang] }}>
      {children}
    </LanguageContext.Provider>
  );
};

export const useLanguage = () => useContext(LanguageContext);
