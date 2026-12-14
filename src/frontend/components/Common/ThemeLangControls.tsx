"use client";

import { Moon, Sun, Languages } from "lucide-react";
import { useTheme } from "@/context/ThemeContext";
import { useLanguage } from "@/context/LanguageContext";

interface ThemeLangControlsProps {
  compact?: boolean;
  className?: string;
}

export function ThemeLangControls({ compact = false, className = "" }: ThemeLangControlsProps) {
  const { theme, toggleTheme } = useTheme();
  const { lang, toggleLang, t } = useLanguage();

  return (
    <div className={`inline-flex items-center gap-1.5 ${className}`}>
      <button
        type="button"
        onClick={toggleLang}
        title={t.common.switchLang}
        aria-label={t.common.switchLang}
        className={`inline-flex items-center gap-1.5 rounded-xl border border-theme-border bg-theme-surface/90 text-theme-text hover:border-blue-500/60 hover:text-blue-400 transition-colors font-bold text-xs ${
          compact ? "px-2.5 py-1.5" : "px-3 py-2"
        }`}
      >
        <Languages size={14} className="text-blue-400" />
        <span>{lang === "vi" ? "VI" : "EN"}</span>
      </button>

      <button
        type="button"
        onClick={toggleTheme}
        title={theme === "dark" ? t.common.switchToLight : t.common.switchToDark}
        aria-label={theme === "dark" ? t.common.switchToLight : t.common.switchToDark}
        className={`inline-flex items-center justify-center rounded-xl border border-theme-border bg-theme-surface/90 text-theme-text-secondary hover:text-amber-400 hover:border-amber-400/50 transition-colors ${
          compact ? "p-1.5" : "p-2"
        }`}
      >
        {theme === "dark" ? <Sun size={16} /> : <Moon size={16} />}
      </button>
    </div>
  );
}
