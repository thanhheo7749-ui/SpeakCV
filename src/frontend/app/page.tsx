/*
 * Copyright (c) 2026 SpeakCV Team
 * This project is licensed under the MIT License.
 * See the LICENSE file in the project root for more information.
 */

"use client";
import { useState, useEffect, useRef, useCallback } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { useSubscription } from "@/context/SubscriptionContext";
import PricingSection from "@/components/Landing/PricingSection";
import { CheckoutModal } from "@/components/Modals";
import {
  Mic,
  BarChart,
  FileText,
  Star,
  ChevronRight,
  PlayCircle,
  CheckCircle2,
  Sparkles,
  Upload,
  MessageSquare,
  Award,
  ArrowRight,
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
      { threshold: 0.15, rootMargin: "0px 0px -60px 0px" },
    );

    observer.observe(el);
    return () => observer.disconnect();
  }, []);

  const translateMap = {
    up: "translateY(50px)",
    left: "translateX(-50px)",
    right: "translateX(50px)",
  };

  return (
    <div
      ref={ref}
      className={className}
      style={{
        opacity: isVisible ? 1 : 0,
        transform: isVisible ? "translate(0)" : translateMap[direction],
        transition: `opacity 0.7s cubic-bezier(0.16, 1, 0.3, 1) ${delay}ms, transform 0.7s cubic-bezier(0.16, 1, 0.3, 1) ${delay}ms`,
        willChange: "opacity, transform",
      }}
    >
      {children}
    </div>
  );
}

export default function LandingPage() {
  const router = useRouter();
  const { user, isLoading } = useAuth();
  const { upgradeToPro } = useSubscription();
  const [showCheckout, setShowCheckout] = useState(false);

  const handleStart = () => {
    router.push("/interview");
  };

  const handleLogin = () => {
    router.push("/login");
  };

  const handleSmoothScroll = (e: React.MouseEvent<HTMLAnchorElement>) => {
    e.preventDefault();
    const href = e.currentTarget.getAttribute("href");
    if (href && href.startsWith("#") && href.length > 1) {
      const id = href.substring(1);
      document.getElementById(id)?.scrollIntoView({ behavior: "smooth" });
    }
  };

  if (isLoading) return <div className="min-h-screen bg-slate-950"></div>;

  return (
    <div className="min-h-screen bg-slate-950 text-slate-200 font-sans selection:bg-blue-500/30 overflow-x-hidden">
      {/* 1. NAVBAR (Sticky & Glassmorphism) */}
      <nav className="fixed top-0 w-full z-50 bg-slate-950/60 backdrop-blur-xl border-b border-slate-800/50">
        <div className="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
          <div
            className="flex items-center gap-2 cursor-pointer group"
            onClick={() => window.scrollTo(0, 0)}
          >
            <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-cyan-400 rounded-xl flex items-center justify-center shadow-lg shadow-blue-500/20 group-hover:scale-105 transition-transform duration-300">
              <Mic className="text-white" size={24} />
            </div>
            <span className="text-2xl font-black italic tracking-tight text-white group-hover:text-blue-400 transition-colors duration-300">
              Speak<span className="text-blue-500">CV</span>
            </span>
          </div>

          <div className="hidden md:flex items-center gap-8 text-sm font-bold text-slate-400">
            <a
              href="#features"
              onClick={handleSmoothScroll}
              className="hover:text-white transition-colors"
            >
              Features
            </a>
            <a
              href="#testimonials"
              onClick={handleSmoothScroll}
              className="hover:text-white transition-colors"
            >
              Reviews
            </a>
            <a
              href="#pricing"
              onClick={handleSmoothScroll}
              className="hover:text-white transition-colors"
            >
              Pricing
            </a>
          </div>

          <div className="flex gap-4 items-center">
            {user ? (
              <button
                onClick={() => router.push("/interview")}
                className="text-sm font-bold text-slate-300 hover:text-white transition-colors hidden sm:block"
              >
                Hi, {user}
              </button>
            ) : (
              <button
                onClick={handleLogin}
                className="text-sm font-bold text-slate-300 hover:text-white transition-colors hidden sm:block"
              >
                Sign In
              </button>
            )}
            <button
              onClick={handleStart}
              className="bg-gradient-to-r from-blue-600 to-cyan-500 text-white px-6 py-2.5 rounded-full font-bold text-sm hover:opacity-90 transition-all shadow-lg shadow-blue-500/30 active:scale-95 flex items-center gap-2"
            >
              Get Started <ChevronRight size={16} />
            </button>
          </div>
        </div>
      </nav>

      {/* 2. HERO SECTION – float up on page load */}
      <section className="relative pt-40 pb-24 overflow-hidden">
        <div className="absolute top-20 left-1/2 -translate-x-1/2 w-[600px] sm:w-[800px] h-[400px] bg-blue-600/20 blur-[120px] rounded-full pointer-events-none"></div>

        <div className="max-w-7xl mx-auto px-6 relative z-10 flex flex-col items-center text-center">
          <ScrollReveal delay={0}>
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-slate-800/50 border border-slate-700/50 text-sm font-medium text-cyan-400 mb-8">
              <Sparkles size={16} /> The Leading AI Mock Interview Platform
            </div>
          </ScrollReveal>

          <ScrollReveal delay={120}>
            <h1 className="text-5xl sm:text-7xl lg:text-8xl font-black text-white leading-[1.1] tracking-tight mb-8 max-w-5xl">
              Conquer your interview with{" "}
              <span className="text-transparent bg-clip-text bg-gradient-to-br from-blue-400 via-cyan-400 to-emerald-400">
                AI
              </span>
            </h1>
          </ScrollReveal>

          <ScrollReveal delay={240}>
            <p className="text-lg sm:text-xl text-slate-400 max-w-2xl mx-auto mb-12 leading-relaxed">
              Practice realistic interviews, get instant detailed scoring, and auto-generate
              professional CVs. Stop doubting, start succeeding.
            </p>
          </ScrollReveal>

          <ScrollReveal delay={360}>
            <div className="flex flex-col sm:flex-row items-center justify-center gap-4 mb-20 w-full sm:w-auto">
              <button
                onClick={handleStart}
                className="w-full sm:w-auto px-8 py-4 rounded-full bg-white text-slate-900 font-bold text-lg hover:bg-slate-100 transition-all flex items-center justify-center gap-3 active:scale-95"
              >
                <Mic size={22} className="text-blue-600" /> Free Interview
              </button>
              <button
                onClick={() =>
                  document
                    .getElementById("pricing")
                    ?.scrollIntoView({ behavior: "smooth" })
                }
                className="w-full sm:w-auto px-8 py-4 rounded-full bg-slate-800/80 hover:bg-slate-800 text-white font-bold text-lg border border-slate-700/50 transition-all flex items-center justify-center gap-3 backdrop-blur-md active:scale-95"
              >
                View Pricing
              </button>
            </div>
          </ScrollReveal>

          {/* Hero Visual Mockup */}
          <ScrollReveal delay={500}>
            <div className="relative w-full max-w-4xl mx-auto">
              <div className="absolute inset-0 bg-gradient-to-t from-slate-950 via-transparent to-transparent z-10 w-full h-full pointer-events-none"></div>
              <div className="bg-slate-900/80 backdrop-blur-2xl border border-slate-700/60 rounded-3xl p-6 sm:p-10 shadow-[0_0_50px_rgba(59,130,246,0.15)] relative overflow-hidden">
                <div className="absolute top-0 right-0 w-64 h-64 bg-cyan-500/10 blur-[80px] rounded-full"></div>

                <div className="flex flex-col sm:flex-row items-center sm:items-start justify-between gap-8 relative z-10">
                  <div className="text-left flex-1">
                    <div className="flex items-center gap-3 mb-6">
                      <div className="w-12 h-12 bg-blue-500/20 rounded-full flex items-center justify-center">
                        <Mic className="text-blue-400" size={24} />
                      </div>
                      <div>
                        <h3 className="text-white font-bold text-xl">
                          React Native Developer
                        </h3>
                        <p className="text-slate-400 text-sm">
                          TechCorp Inc. • Timed Mode
                        </p>
                      </div>
                    </div>
                    <div className="space-y-4">
                      <div className="flex gap-3">
                        <div className="w-8 h-8 rounded-full bg-slate-800 flex items-center justify-center shrink-0">
                          <span className="text-xs font-bold text-blue-400">
                            AI
                          </span>
                        </div>
                        <div className="bg-slate-800/50 p-4 rounded-2xl rounded-tl-sm text-sm text-slate-300 border border-slate-700/50">
                          Can you explain the difference between useMemo and
                          useCallback in React?
                        </div>
                      </div>
                      <div className="flex gap-3 flex-row-reverse">
                        <div className="w-8 h-8 rounded-full bg-blue-600 flex items-center justify-center shrink-0">
                          <span className="text-xs font-bold text-white">
                            You
                          </span>
                        </div>
                        <div className="bg-blue-600/20 p-4 rounded-2xl rounded-tr-sm text-sm text-blue-100 border border-blue-500/30">
                          Sure! useMemo is used to memoize values,
                          while useCallback memoizes functions...
                        </div>
                      </div>
                    </div>
                  </div>

                  <div className="w-full sm:w-64 bg-slate-950/80 p-6 rounded-2xl border border-emerald-500/30 shadow-[0_0_30px_rgba(16,185,129,0.15)] flex flex-col items-center justify-center text-center shrink-0">
                    <p className="text-slate-400 text-sm font-bold mb-2 uppercase tracking-wider">
                      Interview Score
                    </p>
                    <div className="text-6xl font-black text-transparent bg-clip-text bg-gradient-to-br from-emerald-400 to-cyan-400 mb-2">
                      95<span className="text-2xl text-slate-500">/100</span>
                    </div>
                    <div className="flex items-center gap-1 text-emerald-400 text-sm font-medium mt-2 bg-emerald-500/10 px-3 py-1.5 rounded-full">
                      <CheckCircle2 size={16} /> Excellent Answer
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </ScrollReveal>
        </div>
      </section>

      {/* 2.5. HOW IT WORKS SECTION (3 Steps) */}
      <section className="py-24 relative">
        <div className="max-w-7xl mx-auto px-6">
          <ScrollReveal>
            <div className="text-center mb-16">
              <h2 className="text-3xl sm:text-5xl font-black text-white mb-6">
                Just 3 Simple Steps
              </h2>
              <p className="text-slate-400 text-lg sm:text-xl max-w-2xl mx-auto">
                Start your interview journey in just a few minutes.
              </p>
            </div>
          </ScrollReveal>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 md:gap-4 relative">
            {/* Step 1 */}
            <ScrollReveal delay={0}>
              <div className="relative flex flex-col items-center text-center p-8">
                <div className="w-20 h-20 bg-gradient-to-br from-blue-500 to-cyan-400 rounded-3xl flex items-center justify-center mb-6 shadow-lg shadow-blue-500/25">
                  <Upload className="text-white" size={36} />
                </div>
                <div className="absolute -top-2 -left-2 w-10 h-10 bg-blue-600 rounded-full flex items-center justify-center text-white font-black text-lg shadow-lg">
                  1
                </div>
                <h3 className="text-xl font-bold text-white mb-3">
                  Enter JD & Position
                </h3>
                <p className="text-slate-400 leading-relaxed text-sm">
                  Paste the job description (JD) or choose from templates. Select an interview style that fits.
                </p>
              </div>
            </ScrollReveal>

            {/* Arrow 1→2 (desktop only) */}
            <div className="hidden md:flex absolute left-[33%] top-[60px] -translate-x-1/2 z-20">
              <ArrowRight className="text-slate-700" size={28} />
            </div>

            {/* Step 2 */}
            <ScrollReveal delay={150}>
              <div className="relative flex flex-col items-center text-center p-8">
                <div className="w-20 h-20 bg-gradient-to-br from-purple-500 to-pink-400 rounded-3xl flex items-center justify-center mb-6 shadow-lg shadow-purple-500/25">
                  <MessageSquare className="text-white" size={36} />
                </div>
                <div className="absolute -top-2 -left-2 w-10 h-10 bg-purple-600 rounded-full flex items-center justify-center text-white font-black text-lg shadow-lg">
                  2
                </div>
                <h3 className="text-xl font-bold text-white mb-3">
                  Interview with AI
                </h3>
                <p className="text-slate-400 leading-relaxed text-sm">
                  Chat via voice with the AI interviewer. Q&A system simulates a real interview experience.
                </p>
              </div>
            </ScrollReveal>

            {/* Arrow 2→3 (desktop only) */}
            <div className="hidden md:flex absolute left-[67%] top-[60px] -translate-x-1/2 z-20">
              <ArrowRight className="text-slate-700" size={28} />
            </div>

            {/* Step 3 */}
            <ScrollReveal delay={300}>
              <div className="relative flex flex-col items-center text-center p-8">
                <div className="w-20 h-20 bg-gradient-to-br from-emerald-500 to-teal-400 rounded-3xl flex items-center justify-center mb-6 shadow-lg shadow-emerald-500/25">
                  <Award className="text-white" size={36} />
                </div>
                <div className="absolute -top-2 -left-2 w-10 h-10 bg-emerald-600 rounded-full flex items-center justify-center text-white font-black text-lg shadow-lg">
                  3
                </div>
                <h3 className="text-xl font-bold text-white mb-3">
                  Get Results & CV
                </h3>
                <p className="text-slate-400 leading-relaxed text-sm">
                  View detailed scores, AI feedback, and auto-generate a professional CV from your answers.
                </p>
              </div>
            </ScrollReveal>
          </div>
        </div>
      </section>

      {/* 3. FEATURES SECTION (Grid of 3 Cards) */}
      <section
        id="features"
        className="py-24 bg-slate-900/30 border-y border-slate-800/50 relative"
      >
        <div className="max-w-7xl mx-auto px-6 relative z-10">
          <ScrollReveal>
            <div className="text-center mb-16">
              <h2 className="text-3xl sm:text-5xl font-black text-white mb-6">
                Why Choose SpeakCV?
              </h2>
              <p className="text-slate-400 text-lg sm:text-xl max-w-2xl mx-auto">
                Everything you need to confidently ace your software interview and
                land the job offer.
              </p>
            </div>
          </ScrollReveal>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {/* Card 1 */}
            <ScrollReveal delay={0}>
              <div className="bg-slate-900/80 p-8 rounded-3xl border border-slate-700/50 hover:border-blue-500/50 transition-all duration-300 hover:-translate-y-2 group shadow-xl h-full">
                <div className="w-16 h-16 bg-blue-500/10 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 group-hover:bg-blue-500/20 transition-all duration-300">
                  <Mic className="text-blue-400" size={32} />
                </div>
                <h3 className="text-2xl font-bold text-white mb-4">
                  Real-Time AI Voice Interview
                </h3>
                <p className="text-slate-400 leading-relaxed">
                  Talk naturally with our low-latency AI interviewer. The system
                  listens, processes context, and automatically adjusts questions
                  based on your specialized field and previous answers.
                </p>
              </div>
            </ScrollReveal>

            {/* Card 2 */}
            <ScrollReveal delay={150}>
              <div className="bg-slate-900/80 p-8 rounded-3xl border border-slate-700/50 hover:border-purple-500/50 transition-all duration-300 hover:-translate-y-2 group shadow-xl h-full">
                <div className="w-16 h-16 bg-purple-500/10 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 group-hover:bg-purple-500/20 transition-all duration-300">
                  <BarChart className="text-purple-400" size={32} />
                </div>
                <h3 className="text-2xl font-bold text-white mb-4">
                  Deep Analysis & Scoring
                </h3>
                <p className="text-slate-400 leading-relaxed">
                  Get instant scoring on expertise, soft skills, and communication.
                  Review detailed feedback, chat history, and ideal sample answers.
                </p>
              </div>
            </ScrollReveal>

            {/* Card 3 */}
            <ScrollReveal delay={300}>
              <div className="bg-slate-900/80 p-8 rounded-3xl border border-slate-700/50 hover:border-emerald-500/50 transition-all duration-300 hover:-translate-y-2 group shadow-xl h-full">
                <div className="w-16 h-16 bg-emerald-500/10 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 group-hover:bg-emerald-500/20 transition-all duration-300">
                  <FileText className="text-emerald-400" size={32} />
                </div>
                <h3 className="text-2xl font-bold text-white mb-4">
                  One-Touch Auto CV Generation
                </h3>
                <p className="text-slate-400 leading-relaxed">
                  Automatically transform your best answers into a professional,
                  ATS-ready CV. We extract your skills and experience to create
                  an instantly downloadable PDF.
                </p>
              </div>
            </ScrollReveal>
          </div>
        </div>
      </section>

      {/* 4. SOCIAL PROOF / TESTIMONIALS SECTION */}
      <section
        id="testimonials"
        className="py-24 bg-slate-950 relative overflow-hidden"
      >
        <div className="absolute top-1/2 left-0 w-[500px] h-[500px] bg-purple-600/10 blur-[120px] rounded-full pointer-events-none -translate-y-1/2"></div>

        <div className="max-w-7xl mx-auto px-6 relative z-10">
          <ScrollReveal>
            <div className="text-center mb-16">
              <h2 className="text-3xl sm:text-5xl font-black text-white mb-6">
                Loved by thousands of candidates
              </h2>
            </div>
          </ScrollReveal>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {/* Testimonial 1 */}
            <ScrollReveal delay={0}>
              <div className="bg-slate-900 border border-slate-800 p-8 rounded-3xl relative h-full">
                <div className="flex gap-1 mb-6">
                  {[1, 2, 3, 4, 5].map((i) => (
                    <Star
                      key={i}
                      size={18}
                      className="fill-yellow-500 text-yellow-500"
                    />
                  ))}
                </div>
                <p className="text-slate-300 mb-8 italic leading-relaxed text-lg">
                   "I was extremely nervous before my first React Native
                  interview. SpeakCV's timed mode helped me get used to the
                  pressure. The feedback was spot-on, and I got the job!"
                </p>
                <div className="flex items-center gap-4">
                  <div className="w-12 h-12 bg-gradient-to-br from-blue-400 to-indigo-500 rounded-full flex items-center justify-center text-white font-bold text-xl">
                    M
                  </div>
                  <div>
                    <h4 className="text-white font-bold">Mike P.</h4>
                    <p className="text-slate-500 text-sm">
                      Frontend Developer at TechCorp
                    </p>
                  </div>
                </div>
              </div>
            </ScrollReveal>

            {/* Testimonial 2 */}
            <ScrollReveal delay={150}>
              <div className="bg-slate-900 border border-slate-800 p-8 rounded-3xl relative h-full">
                <div className="flex gap-1 mb-6">
                  {[1, 2, 3, 4, 5].map((i) => (
                    <Star
                      key={i}
                      size={18}
                      className="fill-yellow-500 text-yellow-500"
                    />
                  ))}
                </div>
                <p className="text-slate-300 mb-8 italic leading-relaxed text-lg">
                  "The AI asked questions closely aligned with the JD. I was
                  a bit surprised at first, but practicing made my real interview
                  at Shopee feel so easy."
                </p>
                <div className="flex items-center gap-4">
                  <div className="w-12 h-12 bg-gradient-to-br from-emerald-400 to-teal-500 rounded-full flex items-center justify-center text-white font-bold text-xl">
                    T
                  </div>
                  <div>
                    <h4 className="text-white font-bold">Tracy N.</h4>
                    <p className="text-slate-500 text-sm">
                      Data Analyst at Shopee
                    </p>
                  </div>
                </div>
              </div>
            </ScrollReveal>

            {/* Testimonial 3 */}
            <ScrollReveal delay={300}>
              <div className="bg-slate-900 border border-slate-800 p-8 rounded-3xl relative h-full">
                <div className="flex gap-1 mb-6">
                  {[1, 2, 3, 4, 5].map((i) => (
                    <Star
                      key={i}
                      size={18}
                      className="fill-yellow-500 text-yellow-500"
                    />
                  ))}
                </div>
                <p className="text-slate-300 mb-8 italic leading-relaxed text-lg">
                  "What surprised me most was the auto CV generation feature.
                  The system took my answers from mock interviews and structured
                  them perfectly using the STAR method. Saved me hours!"
                </p>
                <div className="flex items-center gap-4">
                  <div className="w-12 h-12 bg-gradient-to-br from-rose-400 to-orange-500 rounded-full flex items-center justify-center text-white font-bold text-xl">
                    D
                  </div>
                  <div>
                    <h4 className="text-white font-bold">David T.</h4>
                    <p className="text-slate-500 text-sm">
                      Backend Engineer at FPT
                    </p>
                  </div>
                </div>
              </div>
            </ScrollReveal>
          </div>
        </div>
      </section>

      {/* 5. PRICING SECTION */}
      <ScrollReveal>
        <PricingSection onUpgrade={() => setShowCheckout(true)} />
      </ScrollReveal>

      {/* 6. FINAL CALL TO ACTION & FOOTER */}
      <ScrollReveal>
        <section className="py-24 relative px-6">
          <div className="max-w-5xl mx-auto bg-gradient-to-br from-slate-900 to-slate-950 p-1 md:p-[1px] rounded-[2.5rem] relative overflow-hidden">
            <div className="absolute inset-0 bg-gradient-to-r from-blue-500 via-cyan-400 to-emerald-500 opacity-20"></div>

            <div className="bg-slate-950 rounded-[2.4rem] p-10 md:p-20 text-center relative z-10">
              <h2 className="text-4xl md:text-5xl font-black text-white mb-6">
                Ready to land your dream job?
              </h2>
              <p className="text-xl text-slate-400 mb-10 max-w-2xl mx-auto">
                Join thousands of developers who have upgraded their interview
                skills. Get{" "}
                <span className="text-cyan-400 font-bold">
                  100 free turns
                </span>{" "}
                today.
              </p>
              <button
                onClick={handleStart}
                className="px-10 py-5 rounded-full bg-gradient-to-r from-blue-600 to-cyan-500 text-white font-black text-xl hover:scale-105 transition-transform shadow-[0_0_40px_rgba(59,130,246,0.4)] flex items-center justify-center gap-3 mx-auto"
              >
                Get Started Now <ChevronRight size={24} />
              </button>
            </div>
          </div>
        </section>
      </ScrollReveal>

      {/* Footer */}
      <ScrollReveal>
        <footer className="border-t border-slate-800/60 bg-slate-950 py-12">
          <div className="max-w-7xl mx-auto px-6 flex flex-col md:flex-row items-center justify-between gap-6">
            <div className="flex items-center gap-2">
              <Mic className="text-blue-500" size={20} />
              <span className="text-xl font-black italic tracking-tight text-white">
                Speak<span className="text-blue-500">CV</span>
              </span>
            </div>
            <div className="flex gap-6 text-sm text-slate-500 font-medium">
              <a href="#" className="hover:text-white transition-colors">
                Privacy Policy
              </a>
              <a href="#" className="hover:text-white transition-colors">
                Terms of Service
              </a>
              <a href="#" className="hover:text-white transition-colors">
                Contact Support
              </a>
            </div>
            <p className="text-slate-600 text-sm">
              © {new Date().getFullYear()} SpeakCV. All Rights Reserved.
            </p>
          </div>
        </footer>
      </ScrollReveal>

      {/* Checkout Modal */}
      <CheckoutModal
        show={showCheckout}
        onClose={() => setShowCheckout(false)}
        onSuccess={upgradeToPro}
      />
    </div>
  );
}
