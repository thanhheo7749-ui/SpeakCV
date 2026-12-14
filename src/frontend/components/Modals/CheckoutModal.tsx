/*
 * Copyright (c) 2026 SpeakCV Team
 * This project is licensed under the MIT License.
 * See the LICENSE file in the project root for more information.
 */

"use client";

import { useEffect, useState } from "react";
import { useAuth } from "@/context/AuthContext";
import { useLanguage } from "@/context/LanguageContext";
import { API_BASE_URL, getPublicConfig } from "@/services/api";
import toast from "react-hot-toast";
import {
  X,
  Crown,
  Check,
  ArrowRight,
  CreditCard,
  Phone,
  User,
  CheckCircle2,
  Home,
  Sparkles,
} from "lucide-react";

interface CheckoutModalProps {
  show: boolean;
  onClose: () => void;
  onSuccess: () => void;
}

export default function CheckoutModal({
  show,
  onClose,
  onSuccess,
}: CheckoutModalProps) {
  const { token } = useAuth();
  const { t } = useLanguage();
  const [step, setStep] = useState<1 | 2 | 3>(1);
  const [formData, setFormData] = useState({ name: "", phone: "" });
  const [isProcessing, setIsProcessing] = useState(false);
  const [publicCfg, setPublicCfg] = useState<{
    demo_upgrade_enabled?: boolean;
    vnpay_configured?: boolean;
  } | null>(null);

  useEffect(() => {
    if (!show) return;
    getPublicConfig()
      .then((cfg) => {
        if (cfg) setPublicCfg(cfg);
      })
      .catch(() => {});
  }, [show]);

  if (!show) return null;

  const handleClose = () => {
    setStep(1);
    setFormData({ name: "", phone: "" });
    setIsProcessing(false);
    onClose();
  };

  const handleInstantUpgrade = async () => {
    if (!formData.name.trim() || !formData.phone.trim()) return;
    setIsProcessing(true);
    try {
      const res = await fetch(`${API_BASE_URL}/api/payment/instant-upgrade`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Upgrade failed");
      }
      setStep(3);
      toast.success(t.checkout.successTitle);
      if (onSuccess) onSuccess();
    } catch (error: any) {
      toast.error(error.message || "Upgrade failed. Please try again.");
    } finally {
      setIsProcessing(false);
    }
  };

  const handlePayment = async () => {
    if (!formData.name.trim() || !formData.phone.trim()) return;
    setIsProcessing(true);
    try {
      const res = await fetch(`${API_BASE_URL}/api/payment/create-url`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Failed to create payment URL");
      }
      const data = await res.json();
      if (data.url) {
        window.location.href = data.url;
      } else {
        throw new Error("No payment URL received from server.");
      }
    } catch (error: any) {
      toast.error(error.message || "Could not connect to payment gateway.");
      setIsProcessing(false);
    }
  };

  const demoUpgradeEnabled = publicCfg === null || publicCfg.demo_upgrade_enabled !== false;
  const vnpayConfigured = Boolean(publicCfg?.vnpay_configured);

  return (
    <div
      className="fixed inset-0 bg-black/75 backdrop-blur-sm z-50 flex items-center justify-center p-4"
      role="dialog"
      aria-modal="true"
      aria-label={t.checkout.title}
      onClick={handleClose}
    >
      <div
        className="bg-theme-primary w-full max-w-lg rounded-3xl border border-theme-border p-7 sm:p-8 relative shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <button
          type="button"
          onClick={handleClose}
          className="absolute top-4 right-4 text-theme-muted hover:text-theme-text transition-colors p-1.5 hover:bg-theme-secondary rounded-lg"
          aria-label={t.common.close}
        >
          <X size={20} />
        </button>

        {/* Step Indicator */}
        <div className="flex items-center justify-center gap-2 mb-7">
          {[1, 2, 3].map((s) => (
            <div key={s} className="flex items-center gap-2">
              <div
                className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-black transition-all ${
                  s <= step
                    ? "bg-gradient-to-br from-blue-600 to-cyan-500 text-white shadow-md"
                    : "bg-theme-secondary text-theme-muted border border-theme-border"
                }`}
              >
                {s < step ? <Check size={14} /> : s}
              </div>
              {s < 3 && (
                <div className={`w-10 h-[2px] rounded-full ${s < step ? "bg-blue-500" : "bg-theme-border"}`} />
              )}
            </div>
          ))}
        </div>

        {/* STEP 1 */}
        {step === 1 && (
          <div>
            <div className="text-center mb-6">
              <div className="w-14 h-14 bg-blue-500/15 rounded-2xl flex items-center justify-center mx-auto mb-3">
                <Crown className="text-amber-400" size={28} />
              </div>
              <h2 className="text-2xl font-black text-theme-text mb-1">{t.checkout.title}</h2>
              <p className="text-theme-text-secondary text-sm">{t.checkout.subtitle}</p>
            </div>

            <div className="bg-theme-secondary rounded-2xl border border-theme-border p-5 mb-6 space-y-3.5 text-sm">
              <div className="flex justify-between items-center">
                <span className="text-theme-text-secondary">{t.checkout.planLabel}</span>
                <span className="text-theme-text font-bold flex items-center gap-1.5">
                  <Crown size={14} className="text-amber-400" /> Pro
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-theme-text-secondary">{t.checkout.turnsLabel}</span>
                <span className="text-blue-500 font-bold">{t.checkout.turnsValue}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-theme-text-secondary">{t.checkout.interviewsLabel}</span>
                <span className="text-emerald-500 font-bold">{t.checkout.unlimited}</span>
              </div>
              <div className="border-t border-theme-border pt-3.5">
                <div className="flex justify-between items-center">
                  <span className="text-theme-text font-bold">{t.checkout.totalLabel}</span>
                  <span className="text-2xl font-black text-transparent bg-clip-text bg-gradient-to-r from-blue-500 to-cyan-400">
                    99.000đ
                  </span>
                </div>
                <p className="text-theme-muted text-xs text-right mt-0.5">{t.checkout.perMonth}</p>
              </div>
            </div>

            <button
              type="button"
              onClick={() => setStep(2)}
              className="w-full py-3.5 rounded-2xl font-bold text-sm bg-gradient-to-r from-blue-600 to-cyan-500 hover:opacity-95 text-white transition-all shadow-lg flex items-center justify-center gap-2"
            >
              {t.checkout.continueBtn} <ArrowRight size={16} />
            </button>
          </div>
        )}

        {/* STEP 2 */}
        {step === 2 && (
          <div>
            <div className="text-center mb-6">
              <div className="w-14 h-14 bg-purple-500/15 rounded-2xl flex items-center justify-center mx-auto mb-3">
                <CreditCard className="text-purple-500" size={28} />
              </div>
              <h2 className="text-2xl font-black text-theme-text mb-1">{t.checkout.paymentTitle}</h2>
              <p className="text-theme-text-secondary text-sm">{t.checkout.paymentSubtitle}</p>
            </div>

            {demoUpgradeEnabled && (
              <div className="mb-5 p-3.5 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-xs text-emerald-500 font-medium">
                {t.checkout.demoHint}
              </div>
            )}

            <div className="space-y-4 mb-6">
              <div>
                <label className="text-xs font-bold text-theme-muted uppercase tracking-wider flex items-center gap-1.5 mb-1.5">
                  <User size={12} /> {t.checkout.nameLabel}
                </label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  placeholder="Nguyễn Văn An"
                  className="w-full bg-theme-secondary border border-theme-border rounded-xl p-3.5 text-theme-text text-sm focus:outline-none focus:border-blue-500"
                />
              </div>
              <div>
                <label className="text-xs font-bold text-theme-muted uppercase tracking-wider flex items-center gap-1.5 mb-1.5">
                  <Phone size={12} /> {t.checkout.phoneLabel}
                </label>
                <input
                  type="tel"
                  value={formData.phone}
                  onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                  placeholder="0912 345 678"
                  className="w-full bg-theme-secondary border border-theme-border rounded-xl p-3.5 text-theme-text text-sm focus:outline-none focus:border-blue-500"
                />
              </div>
            </div>

            <div className="flex flex-col gap-3">
              {demoUpgradeEnabled && (
                <button
                  type="button"
                  onClick={handleInstantUpgrade}
                  disabled={!formData.name.trim() || !formData.phone.trim() || isProcessing}
                  className="w-full py-3.5 rounded-2xl font-bold text-sm transition-all flex items-center justify-center gap-2 bg-gradient-to-r from-emerald-600 to-teal-500 hover:opacity-95 text-white shadow-lg disabled:opacity-50"
                >
                  <Sparkles size={16} />
                  {isProcessing ? t.common.processing : t.checkout.demoBtn}
                </button>
              )}

              {vnpayConfigured && (
                <button
                  type="button"
                  onClick={handlePayment}
                  disabled={!formData.name.trim() || !formData.phone.trim() || isProcessing}
                  className="w-full py-3.5 rounded-2xl font-bold text-sm transition-all flex items-center justify-center gap-2 bg-gradient-to-r from-blue-600 to-cyan-500 hover:opacity-95 text-white shadow-lg disabled:opacity-50"
                >
                  <CreditCard size={16} />
                  {isProcessing ? t.common.processing : t.checkout.vnpayBtn}
                </button>
              )}
            </div>

            <button
              type="button"
              onClick={() => setStep(1)}
              className="w-full mt-3 py-2 text-sm text-theme-muted hover:text-theme-text transition-colors font-medium"
            >
              {t.checkout.goBack}
            </button>
          </div>
        )}

        {/* STEP 3 */}
        {step === 3 && (
          <div className="text-center">
            <div className="w-20 h-20 bg-gradient-to-br from-emerald-500 to-cyan-500 rounded-full flex items-center justify-center mx-auto mb-5 shadow-xl">
              <CheckCircle2 className="text-white" size={40} />
            </div>
            <h2 className="text-2xl font-black text-theme-text mb-2">{t.checkout.successTitle}</h2>
            <p className="text-theme-text-secondary text-sm mb-1">
              {t.checkout.successDesc} <span className="text-blue-500 font-bold">Pro</span>
            </p>
            <p className="text-theme-muted text-xs mb-6">{t.checkout.successNote}</p>

            <button
              type="button"
              onClick={handleClose}
              className="w-full py-3.5 rounded-2xl font-bold text-sm bg-gradient-to-r from-emerald-600 to-cyan-500 hover:opacity-95 text-white transition-all shadow-lg flex items-center justify-center gap-2"
            >
              <Home size={16} /> {t.common.close}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
