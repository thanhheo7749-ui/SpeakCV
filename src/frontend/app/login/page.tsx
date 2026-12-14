/*
 * Copyright (c) 2026 SpeakCV Team
 * This project is licensed under the MIT License.
 * See the LICENSE file in the project root for more information.
 */

"use client";
import { useEffect, useState } from "react";
import { LogIn, Loader2, ArrowLeft, Sparkles } from "lucide-react";
import { loginUser, loginGoogle, getPublicConfig } from "@/services/api";
import { useGoogleLogin } from "@react-oauth/google";
import Link from "next/link";
import { useAuth } from "@/context/AuthContext";
import { useLanguage } from "@/context/LanguageContext";
import { ThemeLangControls } from "@/components/Common/ThemeLangControls";
import toast from "react-hot-toast";

const GOOGLE_CLIENT_ID = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID || "";
const HAS_GOOGLE_AUTH =
  Boolean(GOOGLE_CLIENT_ID) &&
  GOOGLE_CLIENT_ID !== "YOUR_GOOGLE_CLIENT_ID" &&
  GOOGLE_CLIENT_ID !== "disabled-google-oauth";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [demoLoading, setDemoLoading] = useState(false);
  const [error, setError] = useState("");
  const [demoConfig, setDemoConfig] = useState<{
    demo_mode?: boolean;
    demo_email?: string;
    demo_password?: string;
  } | null>(null);

  const { login } = useAuth();
  const { t } = useLanguage();

  useEffect(() => {
    getPublicConfig()
      .then((cfg) => {
        if (cfg) setDemoConfig(cfg);
      })
      .catch(() => {});
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const data = await loginUser(email, password);
      login(data.access_token, data.user_name, data.role || "user");
    } catch (err: any) {
      setError(err.message || t.auth.loginError);
    } finally {
      setLoading(false);
    }
  };

  const handleDemoLogin = async () => {
    const demoEmail = demoConfig?.demo_email || "demo@speakcv.app";
    const demoPassword = demoConfig?.demo_password || "Demo1234!";
    setError("");
    setDemoLoading(true);
    try {
      const data = await loginUser(demoEmail, demoPassword);
      toast.success(t.auth.demoBoxTitle);
      login(data.access_token, data.user_name, data.role || "user");
    } catch (err: any) {
      setError(err.message || t.auth.loginError);
    } finally {
      setDemoLoading(false);
    }
  };

  const handleGoogleLogin = useGoogleLogin({
    onSuccess: async (tokenResponse) => {
      try {
        setLoading(true);
        setError("");
        const data = await loginGoogle(tokenResponse.access_token);
        login(data.access_token, data.user_name, data.role || "user");
      } catch (err: any) {
        setError(err.message || t.auth.googleError);
        setLoading(false);
      }
    },
    onError: () => {
      setError(t.auth.googleError);
    },
  });

  return (
    <div className="min-h-screen bg-theme-secondary flex items-center justify-center p-4 relative">
      <Link
        href="/"
        className="absolute top-5 left-5 text-theme-text-secondary hover:text-theme-text flex items-center gap-2 font-bold text-sm transition-colors bg-theme-primary border border-theme-border px-4 py-2 rounded-xl"
      >
        <ArrowLeft size={18} /> {t.common.exit}
      </Link>

      <div className="absolute top-5 right-5">
        <ThemeLangControls />
      </div>

      <div className="bg-theme-primary w-full max-w-md rounded-3xl border border-theme-border p-8 shadow-2xl relative z-10 mt-12">
        <h2 className="text-3xl font-black text-theme-text mb-2 text-center">
          {t.auth.loginTitle}
        </h2>
        <p className="text-theme-text-secondary text-sm text-center mb-6">
          {t.auth.loginSubtitle}
        </p>

        {/* 1-Click Demo Tester Box */}
        {(demoConfig === null || demoConfig.demo_mode !== false) && (
          <div className="mb-6 p-4 rounded-2xl bg-blue-500/10 border border-blue-500/30">
            <div className="flex items-center gap-2 text-blue-500 font-bold text-xs uppercase tracking-wider mb-1">
              <Sparkles size={14} /> {t.auth.demoBoxTitle}
            </div>
            <p className="text-xs text-theme-text-secondary mb-3 leading-relaxed">
              {t.auth.demoBoxDesc}
            </p>
            <button
              type="button"
              onClick={handleDemoLogin}
              disabled={demoLoading || loading}
              className="w-full py-2.5 bg-gradient-to-r from-blue-600 to-cyan-500 hover:opacity-95 text-white rounded-xl font-bold text-sm flex items-center justify-center gap-2 shadow-md transition-all active:scale-[0.98] disabled:opacity-70"
            >
              {demoLoading ? <Loader2 size={16} className="animate-spin" /> : <Sparkles size={16} />}
              {demoLoading ? t.auth.loggingIn : t.auth.demoButton}
            </button>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-bold text-theme-muted mb-1.5 uppercase">
              {t.auth.emailLabel}
            </label>
            <input
              type="email"
              required
              className="w-full bg-theme-secondary border border-theme-border rounded-xl p-3.5 text-theme-text focus:border-blue-500 outline-none transition-colors"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="email@example.com"
            />
          </div>

          <div>
            <label className="block text-xs font-bold text-theme-muted mb-1.5 uppercase">
              {t.auth.passwordLabel}
            </label>
            <input
              type="password"
              required
              className="w-full bg-theme-secondary border border-theme-border rounded-xl p-3.5 text-theme-text focus:border-blue-500 outline-none transition-colors"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
            />
          </div>

          {error && (
            <p className="text-red-500 text-sm bg-red-500/10 p-3 rounded-xl border border-red-500/30">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={loading || demoLoading}
            className="w-full py-3.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold flex justify-center items-center gap-2 transition-all shadow-lg shadow-blue-900/20 active:scale-[0.98] disabled:opacity-70"
          >
            {loading ? <Loader2 className="animate-spin" size={18} /> : <LogIn size={18} />}
            {loading ? t.auth.loggingIn : t.auth.loginButton}
          </button>
        </form>

        {HAS_GOOGLE_AUTH && (
          <>
            <div className="mt-6 flex items-center justify-between">
              <span className="border-b border-theme-border flex-grow" />
              <span className="text-theme-muted text-xs px-2 uppercase font-semibold">
                {t.auth.orContinue}
              </span>
              <span className="border-b border-theme-border flex-grow" />
            </div>

            <button
              type="button"
              onClick={() => handleGoogleLogin()}
              disabled={loading || demoLoading}
              className="mt-5 w-full py-3.5 bg-theme-secondary hover:bg-theme-surface border border-theme-border text-theme-text rounded-xl font-bold flex justify-center items-center gap-3 transition-all active:scale-[0.98]"
            >
              <svg className="w-5 h-5" viewBox="0 0 24 24">
                <path fill="currentColor" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" />
                <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" />
                <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" />
                <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" />
              </svg>
              Google
            </button>
          </>
        )}

        <p className="text-center text-theme-text-secondary text-sm mt-7">
          {t.auth.noAccount}{" "}
          <Link href="/register" className="text-blue-500 hover:text-blue-400 font-bold hover:underline">
            {t.auth.registerNow}
          </Link>
        </p>
      </div>
    </div>
  );
}
