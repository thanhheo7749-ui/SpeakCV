/*
 * Copyright (c) 2026 SpeakCV Team
 * This project is licensed under the MIT License.
 * See the LICENSE file in the project root for more information.
 */

"use client";
import { useState } from "react";
import { UserPlus, Loader2, ArrowLeft } from "lucide-react";
import { registerUser, loginGoogle } from "@/services/api";
import { useGoogleLogin } from "@react-oauth/google";
import { useAuth } from "@/context/AuthContext";
import { useLanguage } from "@/context/LanguageContext";
import { ThemeLangControls } from "@/components/Common/ThemeLangControls";
import Link from "next/link";
import { useRouter } from "next/navigation";
import toast from "react-hot-toast";

const GOOGLE_CLIENT_ID = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID || "";
const HAS_GOOGLE_AUTH =
  Boolean(GOOGLE_CLIENT_ID) &&
  GOOGLE_CLIENT_ID !== "YOUR_GOOGLE_CLIENT_ID" &&
  GOOGLE_CLIENT_ID !== "disabled-google-oauth";

export default function RegisterPage() {
  const [ho, setHo] = useState("");
  const [ten, setTen] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const { login } = useAuth();
  const { t } = useLanguage();
  const router = useRouter();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    const fullName = `${ho.trim()} ${ten.trim()}`.trim();

    try {
      await registerUser(email, password, fullName);
      toast.success(t.auth.registerSuccess);
      router.push("/login");
    } catch (err: any) {
      setError(err.message || t.auth.loginError);
    } finally {
      setLoading(false);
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

      <div className="bg-theme-primary w-full max-w-md rounded-3xl border border-theme-border p-8 shadow-2xl mt-12">
        <h2 className="text-3xl font-black text-theme-text mb-2 text-center">
          {t.auth.registerTitle}
        </h2>
        <p className="text-theme-text-secondary text-sm text-center mb-6">
          {t.auth.registerSubtitle}
        </p>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-2 gap-3.5">
            <div>
              <label className="block text-xs font-bold text-theme-muted mb-1.5 uppercase">
                {t.auth.lastNameLabel}
              </label>
              <input
                type="text"
                required
                className="w-full bg-theme-secondary border border-theme-border rounded-xl p-3.5 text-theme-text focus:border-blue-500 outline-none transition-colors"
                value={ho}
                onChange={(e) => setHo(e.target.value)}
                placeholder="Nguyễn Văn"
              />
            </div>
            <div>
              <label className="block text-xs font-bold text-theme-muted mb-1.5 uppercase">
                {t.auth.firstNameLabel}
              </label>
              <input
                type="text"
                required
                className="w-full bg-theme-secondary border border-theme-border rounded-xl p-3.5 text-theme-text focus:border-blue-500 outline-none transition-colors"
                value={ten}
                onChange={(e) => setTen(e.target.value)}
                placeholder="An"
              />
            </div>
          </div>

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
              minLength={6}
              className="w-full bg-theme-secondary border border-theme-border rounded-xl p-3.5 text-theme-text focus:border-blue-500 outline-none transition-colors"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder={t.auth.passwordPlaceholder}
            />
          </div>

          {error && (
            <p className="text-red-500 text-sm bg-red-500/10 p-3 rounded-xl border border-red-500/30">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full py-3.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-bold flex justify-center items-center gap-2 transition-all shadow-lg shadow-emerald-900/20 active:scale-[0.98]"
          >
            {loading ? <Loader2 className="animate-spin" size={18} /> : <UserPlus size={18} />}
            {loading ? t.auth.creatingAccount : t.auth.registerButton}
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
              disabled={loading}
              className="mt-5 w-full py-3.5 bg-theme-secondary hover:bg-theme-surface border border-theme-border text-theme-text rounded-xl font-bold flex justify-center items-center gap-3 transition-all active:scale-[0.98]"
            >
              Google
            </button>
          </>
        )}

        <p className="text-center text-theme-text-secondary text-sm mt-7">
          {t.auth.hasAccount}{" "}
          <Link href="/login" className="text-emerald-500 hover:text-emerald-400 font-bold hover:underline">
            {t.auth.loginNow}
          </Link>
        </p>
      </div>
    </div>
  );
}
