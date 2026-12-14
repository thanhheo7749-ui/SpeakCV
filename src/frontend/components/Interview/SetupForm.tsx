/*
 * Copyright (c) 2026 SpeakCV Team
 * This project is licensed under the MIT License.
 * See the LICENSE file in the project root for more information.
 */

"use client";

import { useEffect, useState } from "react";
import { Briefcase, Play, Sparkles } from "lucide-react";
import toast from "react-hot-toast";
import { getJdTemplates } from "@/services/api";
import { useLanguage } from "@/context/LanguageContext";

interface SetupFormProps {
  config: any;
  setConfig: (c: any) => void;
  onStart: () => void;
  masterCvAvailable: boolean;
  masterCvStatus: string;
}

export function SetupForm({
  config,
  setConfig,
  onStart,
  masterCvAvailable,
  masterCvStatus,
}: SetupFormProps) {
  const { t } = useLanguage();
  const [templates, setTemplates] = useState<Array<{ id: number; title: string; description: string }>>([]);

  useEffect(() => {
    getJdTemplates()
      .then((data) => {
        if (Array.isArray(data?.templates)) {
          setTemplates(data.templates.slice(0, 4));
        }
      })
      .catch(() => {});
  }, []);

  const handleStart = () => {
    if (config.interviewType === "timed" && !config.position.trim()) {
      toast.error(t.interview.enterPositionErr);
      return;
    }
    onStart();
  };

  const applyPreset = (tpl: { title: string; description: string }) => {
    setConfig({
      ...config,
      position: tpl.title,
      jd: tpl.description,
    });
    toast.success(tpl.title);
  };

  return (
    <div className="mt-6 bg-theme-primary p-7 sm:p-8 rounded-2xl border border-theme-border w-full max-w-2xl shadow-xl flex flex-col gap-5">
      <div className="text-center mb-1">
        <h2 className="text-2xl font-black text-theme-text flex items-center justify-center gap-2">
          <Briefcase className="text-blue-500" /> {t.interview.setupTitle}
        </h2>
        <p className="text-theme-text-secondary text-sm mt-1.5">
          {t.interview.setupSubtitle}
        </p>
      </div>

      {templates.length > 0 && (
        <div>
          <p className="text-xs font-bold text-theme-muted uppercase mb-2 flex items-center gap-1.5">
            <Sparkles size={13} className="text-blue-500" /> {t.interview.quickPresets}
          </p>
          <div className="flex flex-wrap gap-2">
            {templates.map((tpl) => (
              <button
                key={tpl.id}
                type="button"
                onClick={() => applyPreset(tpl)}
                className="text-xs font-semibold px-3 py-1.5 rounded-full bg-theme-secondary hover:bg-blue-500/15 text-theme-text border border-theme-border hover:border-blue-500/50 transition-colors"
              >
                {tpl.title}
              </button>
            ))}
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div>
          <label className="text-xs font-bold text-theme-muted uppercase block mb-2">
            {t.interview.positionLabel}
          </label>
          <input
            className="w-full bg-theme-secondary border border-theme-border p-3 rounded-xl text-theme-text focus:border-blue-500 outline-none"
            placeholder={t.interview.positionPlaceholder}
            value={config.position}
            onChange={(e) => setConfig({ ...config, position: e.target.value })}
          />
        </div>
        <div>
          <label className="text-xs font-bold text-theme-muted uppercase block mb-2">
            {t.interview.companyLabel}
          </label>
          <input
            className="w-full bg-theme-secondary border border-theme-border p-3 rounded-xl text-theme-text focus:border-blue-500 outline-none"
            placeholder={t.interview.companyPlaceholder}
            value={config.company}
            onChange={(e) => setConfig({ ...config, company: e.target.value })}
          />
        </div>
      </div>

      <div>
        <label className="text-xs font-bold text-theme-muted uppercase block mb-2">
          {t.interview.jdLabel}
        </label>
        <textarea
          className="w-full bg-theme-secondary border border-theme-border p-3 rounded-xl text-theme-text h-24 focus:border-blue-500 outline-none custom-scrollbar"
          placeholder={t.interview.jdPlaceholder}
          value={config.jd}
          onChange={(e) => setConfig({ ...config, jd: e.target.value })}
        />
      </div>

      <div className="text-xs sm:text-sm text-theme-text-secondary rounded-xl bg-theme-secondary/80 border border-theme-border px-4 py-3">
        {masterCvStatus ||
          (masterCvAvailable
            ? "Using your structured Master CV as the default interview context source."
            : "No saved Master CV yet — interview will use JD only.")}
      </div>

      <button
        id="tour-step-start"
        type="button"
        onClick={handleStart}
        className="mt-2 bg-blue-600 hover:bg-blue-700 text-white font-black py-4 px-8 rounded-xl text-base shadow-lg shadow-blue-500/25 active:scale-95 transition-all flex items-center justify-center gap-3"
      >
        <Play fill="currentColor" size={18} /> {t.interview.startButton}
      </button>
    </div>
  );
}
