/*
 * Copyright (c) 2026 SpeakCV Team
 * This project is licensed under the MIT License.
 * See the LICENSE file in the project root for more information.
 */

"use client";
import { useState, useEffect, useRef } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { useSubscription } from "@/context/SubscriptionContext";
import { useLanguage } from "@/context/LanguageContext";
import { ThemeLangControls } from "@/components/Common/ThemeLangControls";
import PricingSection from "@/components/Landing/PricingSection";
import { CheckoutModal } from "@/components/Modals";
import {
  Mic,
  BarChart,
  FileText,
  Star,
  ChevronRight,
  CheckCircle2,
  Sparkles,
  Upload,
  MessageSquare,
  Award,
  ArrowRight,
  Zap,
} from "lucide-react";

function ScrollReveal({
  children,
  className = "",
  delay = 0,
  direction = "up",
}: {
  children: React.ReactNode;
  className?: string;
  delay?: number;
  direction?: "up" | "left" | "right";
}) {
  const ref = useRef<HTMLDivElement>(null);
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;

    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setIsVisible(true);
          observer.unobserve(el);
        }
      },
      { threshold: 0.12, rootMargin: "0px 0px -40px 0px" },
    );

    observer.observe(el);
    return () => observer.disconnect();
  }, []);

  const translateMap = {
    up: "translateY(32px)",
    left: "translateX(-32px)",
    right: "translateX(32px)",
  };

  return (
    <div
      ref={ref}
      className={className}
      style={{
        opacity: isVisible ? 1 : 0,
        transform: isVisible ? "translate(0)" : translateMap[direction],
        transition: `opacity 0.6s cubic-bezier(0.16, 1, 0.3, 1) ${delay}ms, transform 0.6s cubic-bezier(0.16, 1, 0.3, 1) ${delay}ms`,
      }}
    >
      {children}
    </div>
  );
}

export default function LandingPage() {
  const router = useRouter();
  const { user, isLoading } = useAuth();
  const { refreshSubscription } = useSubscription();
  const { t } = useLanguage();
  const [showCheckout, setShowCheckout] = useState(false);

  const handleStart = () => router.push("/interview");
  const handleLogin = () => router.push("/login");

  const handleSmoothScroll = (e: React.MouseEvent<HTMLAnchorElement>) => {
    e.preventDefault();
    const href = e.currentTarget.getAttribute("href");
    if (href && href.startsWith("#") && href.length > 1) {
      document.getElementById(href.substring(1))?.scrollIntoView({ behavior: "smooth" });
    }
  };

  if (isLoading) return <div className="min-h-screen bg-theme-secondary" />;

  return (
    <div className="min-h-screen bg-theme-secondary text-theme-text font-sans selection:bg-blue-500/30 overflow-x-hidden">
      {/* 1. NAVBAR */}
      <nav className="fixed top-0 w-full z-50 bg-theme-primary/80 backdrop-blur-xl border-b border-theme-border/60">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-20 flex items-center justify-between gap-4">
          <button
            type="button"
            className="flex items-center gap-2.5 cursor-pointer group"
            onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}
          >
            <div className="w-10 h-10 bg-gradient-to-br from-blue-600 to-cyan-500 rounded-xl flex items-center justify-center shadow-lg shadow-blue-500/20 group-hover:scale-105 transition-transform duration-300">
              <Mic className="text-white" size={22} />
            </div>
            <span className="text-2xl font-black italic tracking-tight text-theme-text group-hover:text-blue-500 transition-colors">
              Speak<span className="text-blue-500">CV</span>
            </span>
          </button>

          <div className="hidden lg:flex items-center gap-7 text-sm font-semibold text-theme-text-secondary">
            <a href="#how-it-works" onClick={handleSmoothScroll} className="hover:text-theme-text transition-colors">
              {t.nav.howItWorks}
            </a>
            <a href="#features" onClick={handleSmoothScroll} className="hover:text-theme-text transition-colors">
              {t.nav.features}
            </a>
            <a href="#testimonials" onClick={handleSmoothScroll} className="hover:text-theme-text transition-colors">
              {t.nav.testimonials}
            </a>
            <a href="#pricing" onClick={handleSmoothScroll} className="hover:text-theme-text transition-colors">
              {t.nav.pricing}
            </a>
            <button
              type="button"
              onClick={() => router.push("/questions")}
              className="hover:text-theme-text transition-colors"
            >
              {t.nav.questions}
            </button>
          </div>

          <div className="flex gap-2.5 sm:gap-3 items-center">
            <ThemeLangControls compact />
            {user ? (
              <button
                type="button"
                onClick={() => router.push("/dashboard")}
                className="text-sm font-semibold text-theme-text-secondary hover:text-theme-text transition-colors hidden sm:block px-2"
              >
                {t.nav.hello}, {user}
              </button>
            ) : (
              <button
                type="button"
                onClick={handleLogin}
                className="text-sm font-semibold text-theme-text-secondary hover:text-theme-text transition-colors hidden sm:block px-2"
              >
                {t.nav.login}
              </button>
            )}
            <button
              type="button"
              onClick={handleStart}
              className="bg-gradient-to-r from-blue-600 to-cyan-500 text-white px-4 sm:px-5 py-2.5 rounded-full font-bold text-sm hover:opacity-95 transition-all shadow-lg shadow-blue-500/25 active:scale-95 flex items-center gap-1.5"
            >
              {t.nav.startNow} <ChevronRight size={16} />
            </button>
          </div>
        </div>
      </nav>

      {/* 2. HERO SECTION */}
      <section className="relative pt-36 pb-20 overflow-hidden">
        <div className="absolute top-20 left-1/2 -translate-x-1/2 w-[600px] sm:w-[820px] h-[380px] bg-blue-600/15 blur-[120px] rounded-full pointer-events-none" />

        <div className="max-w-7xl mx-auto px-6 relative z-10 flex flex-col items-center text-center">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-theme-primary/90 border border-theme-border text-sm font-semibold text-blue-500 mb-7 shadow-sm">
            <Sparkles size={16} /> {t.landing.badge}
          </div>

          <h1 className="text-4xl sm:text-6xl lg:text-7xl font-black text-theme-text leading-[1.12] tracking-tight mb-7 max-w-4xl">
            {t.landing.heroTitlePrefix}{" "}
            <span className="text-transparent bg-clip-text bg-gradient-to-br from-blue-500 via-cyan-400 to-emerald-400">
              {t.landing.heroTitleAccent}
            </span>
          </h1>

          <p className="text-base sm:text-xl text-theme-text-secondary max-w-2xl mx-auto mb-10 leading-relaxed">
            {t.landing.heroSubtitle}
          </p>

          <div className="flex flex-col sm:flex-row items-center justify-center gap-3.5 mb-16 w-full sm:w-auto">
            <button
              type="button"
              onClick={handleStart}
              className="w-full sm:w-auto px-7 py-4 rounded-full bg-blue-600 hover:bg-blue-700 text-white font-bold text-base shadow-lg shadow-blue-500/30 transition-all flex items-center justify-center gap-2.5 active:scale-95"
            >
              <Mic size={20} /> {t.landing.ctaPrimary}
            </button>
            <button
              type="button"
              onClick={handleLogin}
              className="w-full sm:w-auto px-7 py-4 rounded-full bg-theme-primary hover:bg-theme-surface text-theme-text font-bold text-base border border-theme-border transition-all flex items-center justify-center gap-2.5 shadow-sm active:scale-95"
            >
              <Zap size={18} className="text-amber-500" /> {t.landing.ctaDemo}
            </button>
          </div>

          {/* Hero Live Interview Preview Card */}
          <div className="relative w-full max-w-4xl mx-auto">
            <div className="bg-theme-primary border border-theme-border rounded-3xl p-6 sm:p-9 shadow-2xl relative overflow-hidden">
              <div className="absolute top-0 right-0 w-64 h-64 bg-cyan-500/10 blur-[80px] rounded-full pointer-events-none" />

              <div className="flex flex-col md:flex-row items-center md:items-start justify-between gap-8 relative z-10">
                <div className="text-left flex-1">
                  <div className="flex items-center gap-3 mb-6">
                    <div className="w-12 h-12 bg-blue-500/15 rounded-2xl flex items-center justify-center shrink-0">
                      <Mic className="text-blue-500" size={24} />
                    </div>
                    <div>
                      <h3 className="text-theme-text font-bold text-lg sm:text-xl">
                        {t.landing.mockupRole}
                      </h3>
                      <p className="text-theme-text-secondary text-sm">
                        {t.landing.mockupMeta}
                      </p>
                    </div>
                  </div>
                  <div className="space-y-4">
                    <div className="flex gap-3">
                      <div className="w-8 h-8 rounded-full bg-theme-surface border border-theme-border flex items-center justify-center shrink-0">
                        <span className="text-xs font-bold text-blue-500">AI</span>
                      </div>
                      <div className="bg-theme-secondary p-4 rounded-2xl rounded-tl-sm text-sm text-theme-text border border-theme-border">
                        {t.landing.mockupAiMsg}
                      </div>
                    </div>
                    <div className="flex gap-3 flex-row-reverse">
                      <div className="w-8 h-8 rounded-full bg-blue-600 flex items-center justify-center shrink-0">
                        <span className="text-xs font-bold text-white">{t.landing.mockupYou}</span>
                      </div>
                      <div className="bg-blue-600/15 p-4 rounded-2xl rounded-tr-sm text-sm text-theme-text border border-blue-500/30">
                        {t.landing.mockupUserMsg}
                      </div>
                    </div>
                  </div>
                </div>

                <div className="w-full md:w-64 bg-theme-secondary p-6 rounded-2xl border border-emerald-500/30 shadow-lg flex flex-col items-center justify-center text-center shrink-0">
                  <p className="text-theme-text-secondary text-xs font-bold mb-2 uppercase tracking-wider">
                    {t.landing.mockupScoreLabel}
                  </p>
                  <div className="text-6xl font-black text-transparent bg-clip-text bg-gradient-to-br from-emerald-500 to-cyan-500 mb-2">
                    95<span className="text-2xl text-theme-muted">/100</span>
                  </div>
                  <div className="flex items-center gap-1.5 text-emerald-500 text-xs font-semibold mt-2 bg-emerald-500/10 px-3 py-1.5 rounded-full">
                    <CheckCircle2 size={15} /> {t.landing.mockupScoreBadge}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 3. HOW IT WORKS */}
      <section id="how-it-works" className="py-20 relative">
        <div className="max-w-7xl mx-auto px-6">
          <ScrollReveal>
            <div className="text-center mb-14">
              <h2 className="text-3xl sm:text-5xl font-black text-theme-text mb-4">
                {t.landing.stepsTitle}
              </h2>
              <p className="text-theme-text-secondary text-lg max-w-2xl mx-auto">
                {t.landing.stepsSubtitle}
              </p>
            </div>
          </ScrollReveal>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 relative">
            {[
              {
                num: 1,
                icon: <Upload className="text-white" size={32} />,
                gradient: "from-blue-600 to-cyan-500",
                badgeBg: "bg-blue-600",
                title: t.landing.step1Title,
                desc: t.landing.step1Desc,
              },
              {
                num: 2,
                icon: <MessageSquare className="text-white" size={32} />,
                gradient: "from-purple-600 to-pink-500",
                badgeBg: "bg-purple-600",
                title: t.landing.step2Title,
                desc: t.landing.step2Desc,
              },
              {
                num: 3,
                icon: <Award className="text-white" size={32} />,
                gradient: "from-emerald-600 to-teal-500",
                badgeBg: "bg-emerald-600",
                title: t.landing.step3Title,
                desc: t.landing.step3Desc,
              },
            ].map((step, i) => (
              <ScrollReveal key={step.num} delay={i * 120}>
                <div className="relative flex flex-col items-center text-center p-8 bg-theme-primary rounded-3xl border border-theme-border h-full shadow-sm">
                  <div className={`w-18 h-18 p-4 bg-gradient-to-br ${step.gradient} rounded-2xl flex items-center justify-center mb-6 shadow-lg`}>
                    {step.icon}
                  </div>
                  <div className={`absolute top-5 left-5 w-8 h-8 ${step.badgeBg} rounded-full flex items-center justify-center text-white font-black text-sm shadow`}>
                    {step.num}
                  </div>
                  <h3 className="text-xl font-bold text-theme-text mb-3">{step.title}</h3>
                  <p className="text-theme-text-secondary leading-relaxed text-sm">{step.desc}</p>
                </div>
              </ScrollReveal>
            ))}
          </div>
        </div>
      </section>

      {/* 4. FEATURES */}
      <section id="features" className="py-20 bg-theme-primary/50 border-y border-theme-border/60">
        <div className="max-w-7xl mx-auto px-6">
          <ScrollReveal>
            <div className="text-center mb-14">
              <h2 className="text-3xl sm:text-5xl font-black text-theme-text mb-4">
                {t.landing.featuresTitle}
              </h2>
              <p className="text-theme-text-secondary text-lg max-w-2xl mx-auto">
                {t.landing.featuresSubtitle}
              </p>
            </div>
          </ScrollReveal>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-7">
            {[
              {
                icon: <Mic className="text-blue-500" size={30} />,
                iconBg: "bg-blue-500/10",
                title: t.landing.feat1Title,
                desc: t.landing.feat1Desc,
              },
              {
                icon: <BarChart className="text-purple-500" size={30} />,
                iconBg: "bg-purple-500/10",
                title: t.landing.feat2Title,
                desc: t.landing.feat2Desc,
              },
              {
                icon: <FileText className="text-emerald-500" size={30} />,
                iconBg: "bg-emerald-500/10",
                title: t.landing.feat3Title,
                desc: t.landing.feat3Desc,
              },
            ].map((feat, i) => (
              <ScrollReveal key={feat.title} delay={i * 120}>
                <div className="bg-theme-primary p-8 rounded-3xl border border-theme-border hover:border-blue-500/50 transition-all duration-300 hover:-translate-y-1 shadow-md h-full">
                  <div className={`w-14 h-14 ${feat.iconBg} rounded-2xl flex items-center justify-center mb-6`}>
                    {feat.icon}
                  </div>
                  <h3 className="text-xl font-bold text-theme-text mb-3">{feat.title}</h3>
                  <p className="text-theme-text-secondary leading-relaxed text-sm">{feat.desc}</p>
                </div>
              </ScrollReveal>
            ))}
          </div>
        </div>
      </section>

      {/* 5. TESTIMONIALS */}
      <section id="testimonials" className="py-20 bg-theme-secondary">
        <div className="max-w-7xl mx-auto px-6">
          <ScrollReveal>
            <div className="text-center mb-14">
              <h2 className="text-3xl sm:text-5xl font-black text-theme-text">
                {t.landing.testimonialsTitle}
              </h2>
            </div>
          </ScrollReveal>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-7">
            {[
              { initial: "M", name: "Minh Phạm", role: t.landing.t1Role, quote: t.landing.t1Quote, grad: "from-blue-500 to-indigo-600" },
              { initial: "T", name: "Trang Nguyễn", role: t.landing.t2Role, quote: t.landing.t2Quote, grad: "from-emerald-500 to-teal-600" },
              { initial: "D", name: "Đức Trần", role: t.landing.t3Role, quote: t.landing.t3Quote, grad: "from-rose-500 to-orange-500" },
            ].map((item, idx) => (
              <ScrollReveal key={item.name} delay={idx * 120}>
                <div className="bg-theme-primary border border-theme-border p-7 rounded-3xl h-full flex flex-col justify-between shadow-sm">
                  <div>
                    <div className="flex gap-1 mb-5">
                      {[1, 2, 3, 4, 5].map((i) => (
                        <Star key={i} size={17} className="fill-amber-400 text-amber-400" />
                      ))}
                    </div>
                    <p className="text-theme-text-secondary mb-7 italic leading-relaxed text-base">
                      {item.quote}
                    </p>
                  </div>
                  <div className="flex items-center gap-3.5">
                    <div className={`w-11 h-11 bg-gradient-to-br ${item.grad} rounded-full flex items-center justify-center text-white font-bold text-lg`}>
                      {item.initial}
                    </div>
                    <div>
                      <h4 className="text-theme-text font-bold text-sm">{item.name}</h4>
                      <p className="text-theme-muted text-xs">{item.role}</p>
                    </div>
                  </div>
                </div>
              </ScrollReveal>
            ))}
          </div>
        </div>
      </section>

      {/* 6. PRICING */}
      <ScrollReveal>
        <PricingSection
          onUpgrade={() => {
            if (!user) {
              router.push("/login");
              return;
            }
            setShowCheckout(true);
          }}
        />
      </ScrollReveal>

      {/* 7. FINAL CTA */}
      <ScrollReveal>
        <section className="py-20 px-6">
          <div className="max-w-5xl mx-auto rounded-[2rem] p-[1px] bg-gradient-to-r from-blue-500/40 via-cyan-400/40 to-emerald-500/40 shadow-xl">
            <div className="bg-theme-primary rounded-[1.95rem] p-10 md:p-16 text-center">
              <h2 className="text-3xl md:text-5xl font-black text-theme-text mb-5">
                {t.landing.ctaBottomTitle}
              </h2>
              <p className="text-lg text-theme-text-secondary mb-9 max-w-2xl mx-auto">
                {t.landing.ctaBottomSubtitlePrefix}{" "}
                <span className="text-blue-500 font-bold">{t.landing.ctaBottomHighlight}</span>.
              </p>
              <button
                type="button"
                onClick={handleStart}
                className="px-9 py-4 rounded-full bg-gradient-to-r from-blue-600 to-cyan-500 text-white font-black text-lg hover:scale-[1.02] transition-transform shadow-xl shadow-blue-500/30 inline-flex items-center justify-center gap-2.5"
              >
                {t.landing.ctaBottomButton} <ArrowRight size={20} />
              </button>
            </div>
          </div>
        </section>
      </ScrollReveal>

      {/* FOOTER */}
      <footer className="border-t border-theme-border bg-theme-primary py-10">
        <div className="max-w-7xl mx-auto px-6 flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <Mic className="text-blue-500" size={20} />
            <span className="text-xl font-black italic tracking-tight text-theme-text">
              Speak<span className="text-blue-500">CV</span>
            </span>
          </div>
          <div className="flex gap-6 text-sm text-theme-muted font-medium">
            <a href="#features" onClick={handleSmoothScroll} className="hover:text-theme-text transition-colors">
              {t.nav.features}
            </a>
            <a href="#pricing" onClick={handleSmoothScroll} className="hover:text-theme-text transition-colors">
              {t.nav.pricing}
            </a>
            <a
              href="https://github.com/thanhheo7749-ui/SpeakCV"
              target="_blank"
              rel="noreferrer"
              className="hover:text-theme-text transition-colors"
            >
              {t.landing.footerGithub}
            </a>
          </div>
          <p className="text-theme-muted text-xs">
            © {new Date().getFullYear()} SpeakCV. {t.landing.footerCopyright}
          </p>
        </div>
      </footer>

      <CheckoutModal
        show={showCheckout}
        onClose={() => setShowCheckout(false)}
        onSuccess={() => {
          refreshSubscription();
        }}
      />
    </div>
  );
}
