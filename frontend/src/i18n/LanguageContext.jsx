import React, { createContext, useContext, useState, useEffect } from 'react';
import { translations, translateCategory, translateCondition, translateLocation } from './translations';

const LanguageContext = createContext();

export function LanguageProvider({ children }) {
  // Read saved language or default to 'pt'
  const [lang, setLang] = useState(() => {
    const saved = localStorage.getItem('unidesapego_lang');
    return saved === 'en' ? 'en' : 'pt';
  });

  useEffect(() => {
    localStorage.setItem('unidesapego_lang', lang);
    document.documentElement.lang = lang;
  }, [lang]);

  const toggleLanguage = () => {
    setLang((prev) => (prev === 'pt' ? 'en' : 'pt'));
  };

  const t = (key) => {
    return translations[lang]?.[key] || translations['pt']?.[key] || key;
  };

  const value = {
    lang,
    setLang,
    toggleLanguage,
    t,
    translateCategory: (cat) => translateCategory(cat, lang),
    translateCondition: (cond) => translateCondition(cond, lang),
    translateLocation: (loc) => translateLocation(loc, lang)
  };

  return (
    <LanguageContext.Provider value={value}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error('useLanguage must be used within a LanguageProvider');
  }
  return context;
}
