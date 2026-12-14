/*
 * Copyright (c) 2026 SpeakCV Team
 * This project is licensed under the MIT License.
 * See the LICENSE file in the project root for more information.
 */

"use client";

import { useRouter } from "next/navigation";
import { Check, Zap, Crown, Sparkles } from "lucide-react";
import { useSubscription } from "@/context/SubscriptionContext";
import { useLanguage } from "@/context/LanguageContext";

interface PricingSectionProps {
  onUpgrade: () => void;
}

export default function PricingSection({ onUpgrade }: PricingSectionProps) {
  const router = useRouter();
  const { plan } = useSubscription();
  const { t } = useLanguage();

  return (
    <section
      id="pricing"
      className="py-20 bg-theme-primary/40 border-y border-theme-border/60 relative overflow-hidden"
    >
      <div className="max-w-7xl mx-auto px-6 relative z-10">
        <div className="text-center mb-14">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-theme-primary border border-theme-border text-sm font-semibold text-blue-500 mb-5">
            <Sparkles size={16} /> {t.pricing.badge}
          </div>
          <h2 className="text-3xl sm:text-5xl font-black text-theme-text mb-4">
            {t.pricing.title}
          </h2>
          <p className="text-theme-text-secondary text-base sm:text-lg max-w-2xl mx-auto">
            {t.pricing.subtitle}
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-4xl mx-auto">
          {/* FREE Card */}
          <div className="relative bg-theme-primary rounded-3xl border border-theme-border p-8 hover:border-blue-500/40 transition-all duration-300 shadow-lg flex flex-col justify-between">
            <div>
              <div className="flex items-center gap-3 mb-6">
                <div className="w-12 h-12 bg-theme-secondary border border-theme-border rounded-2xl flex items-center justify-center">
                  <Zap className="text-theme-text-secondary" size={24} />
                </div>
                <div>
                  <h3 className="text-xl font-black text-theme-text">{t.pricing.freeTitle}</h3>
                  <p className="text-theme-muted text-sm font-medium">{t.pricing.freeSub}</p>
                </div>
              </div>

              <div className="mb-7">
                <span className="text-5xl font-black text-theme-text">0đ</span>
                <span className="text-theme-muted text-sm font-medium ml-2">
                  {t.pricing.freePeriod}
                </span>
              </div>

              <ul className="space-y-3.5 mb-8">
                {t.pricing.freeBenefits.map((b, i) => (
                  <li key={i} className="flex items-center gap-3 text-theme-text-secondary">
                    <div className="w-5 h-5 rounded-full bg-theme-secondary border border-theme-border flex items-center justify-center shrink-0">
                      <Check size={12} className="text-blue-500" />
                    </div>
                    <span className="text-sm font-medium">{b}</span>
                  </li>
                ))}
              </ul>
            </div>

            <button
              type="button"
              onClick={() => router.push("/register")}
              className="w-full py-3.5 rounded-2xl font-bold text-sm bg-theme-secondary hover:bg-theme-surface text-theme-text border border-theme-border transition-all active:scale-[0.98]"
            >
              {plan === "free" ? t.pricing.freeCtaCurrent : t.pricing.freeCtaSignup}
            </button>
          </div>

          {/* PRO Card */}
          <div className="relative bg-theme-primary rounded-3xl border-2 border-blue-500/70 p-8 transition-all duration-300 shadow-2xl flex flex-col justify-between">
            <div className="absolute -top-4 left-1/2 -translate-x-1/2 z-10">
              <div className="px-4 py-1.5 rounded-full bg-gradient-to-r from-blue-600 to-cyan-500 text-white text-xs font-black uppercase tracking-wider shadow-lg">
                {t.pricing.proBadge}
              </div>
            </div>

            <div>
              <div className="flex items-center gap-3 mb-6">
                <div className="w-12 h-12 bg-gradient-to-br from-blue-500/20 to-cyan-500/20 rounded-2xl flex items-center justify-center">
                  <Crown className="text-amber-400" size={24} />
                </div>
                <div>
                  <h3 className="text-xl font-black text-theme-text">{t.pricing.proTitle}</h3>
                  <p className="text-blue-500 text-sm font-semibold">{t.pricing.proSub}</p>
                </div>
              </div>

              <div className="mb-7">
                <span className="text-5xl font-black text-transparent bg-clip-text bg-gradient-to-r from-blue-500 to-cyan-400">
                  99.000đ
                </span>
                <span className="text-theme-muted text-sm font-medium ml-2">
                  {t.pricing.proPeriod}
                </span>
              </div>

              <ul className="space-y-3.5 mb-8">
                {t.pricing.proBenefits.map((b, i) => (
                  <li key={i} className="flex items-center gap-3 text-theme-text">
                    <div className="w-5 h-5 rounded-full bg-blue-500/15 flex items-center justify-center shrink-0">
                      <Check size={12} className="text-blue-500" />
                    </div>
                    <span className="text-sm font-medium">{b}</span>
                  </li>
                ))}
              </ul>
            </div>

            <button
              type="button"
              onClick={onUpgrade}
              disabled={plan === "pro"}
              className={`w-full py-3.5 rounded-2xl font-bold text-sm transition-all active:scale-[0.98] ${
                plan === "pro"
                  ? "bg-emerald-600/15 text-emerald-500 border border-emerald-500/40 cursor-default"
                  : "bg-gradient-to-r from-blue-600 to-cyan-500 hover:opacity-95 text-white shadow-lg shadow-blue-500/25"
              }`}
            >
              {plan === "pro" ? t.pricing.proCtaCurrent : t.pricing.proCtaUpgrade}
            </button>
          </div>
        </div>
      </div>
    </section>
  );
}
