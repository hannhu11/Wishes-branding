"use client";
import React, { createContext, useContext, useState, useEffect, ReactNode } from "react";

export type WishLanguage = "vi" | "en";

interface LanguageContextType {
  lang: WishLanguage;
  setLang: (lang: WishLanguage) => void;
  toggleLang: () => void;
}

const LanguageContext = createContext<LanguageContextType>({
  lang: "vi",
  setLang: () => {},
  toggleLang: () => {},
});

const LANG_STORAGE_KEY = "wish_store_lang";

export function LanguageProvider({ children }: { children: ReactNode }) {
  const [lang, setLangState] = useState<WishLanguage>("vi");

  useEffect(() => {
    try {
      const saved = sessionStorage.getItem(LANG_STORAGE_KEY);
      if (saved === "vi" || saved === "en") {
        setLangState(saved);
      }
    } catch {
      // Ignore storage access restriction
    }
  }, []);

  const setLang = (next: WishLanguage) => {
    setLangState(next);
    try {
      sessionStorage.setItem(LANG_STORAGE_KEY, next);
    } catch {
      // Ignore storage access restriction
    }
  };

  const toggleLang = () => setLang(lang === "vi" ? "en" : "vi");

  return (
    <LanguageContext.Provider value={{ lang, setLang, toggleLang }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  return useContext(LanguageContext);
}
