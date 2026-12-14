/*
 * Copyright (c) 2026 SpeakCV Team
 * This project is licensed under the MIT License.
 * See the LICENSE file in the project root for more information.
 */

import "@/components/css/globals.css";
import { AuthProvider } from "@/context/AuthContext";
import { SubscriptionProvider } from "@/context/SubscriptionContext";
import { ThemeProvider } from "@/context/ThemeContext";
import { LanguageProvider } from "@/context/LanguageContext";
import { Toaster } from "react-hot-toast";
import type { Metadata } from "next";
import { Be_Vietnam_Pro } from "next/font/google";
import { GoogleOAuthProvider } from "@react-oauth/google";

const beVietnamPro = Be_Vietnam_Pro({
  subsets: ["vietnamese", "latin"],
  weight: ["400", "500", "600", "700", "800", "900"],
  display: "swap",
  variable: "--font-be-vietnam-pro",
});

export const metadata: Metadata = {
  title: "SpeakCV – AI Interview Practice & ATS CV Copilot",
  description:
    "Practice realistic 1-on-1 interviews with AI, receive instant detailed scoring, and optimize ATS-ready CVs for every job description.",
  keywords: [
    "AI interview",
    "interview practice",
    "ATS CV builder",
    "SpeakCV",
    "mock interview",
    "interview scoring",
  ],
  authors: [{ name: "SpeakCV Team" }],
  openGraph: {
    title: "SpeakCV – AI Interview Practice & ATS CV Copilot",
    description:
      "Practice realistic 1-on-1 interviews with AI, get instant detailed scoring, and build ATS-ready CVs.",
    type: "website",
    locale: "vi_VN",
    siteName: "SpeakCV",
  },
  twitter: {
    card: "summary_large_image",
    title: "SpeakCV – AI Interview Practice & ATS CV Copilot",
    description:
      "Practice realistic 1-on-1 interviews with AI, get instant detailed scoring, and build ATS-ready CVs.",
  },
  icons: {
    icon: [
      { url: "/favicon/favicon-16x16.png", sizes: "16x16", type: "image/png" },
      { url: "/favicon/favicon-32x32.png", sizes: "32x32", type: "image/png" },
      { url: "/favicon/favicon-96x96.png", sizes: "96x96", type: "image/png" },
      { url: "/favicon/android-icon-192x192.png", sizes: "192x192", type: "image/png" },
    ],
    apple: [
      { url: "/favicon/apple-icon-180x180.png", sizes: "180x180", type: "image/png" },
    ],
  },
  manifest: "/favicon/manifest.json",
};

const themeInitScript = `
(function() {
  try {
    var t = localStorage.getItem('theme') || 'dark';
    document.documentElement.setAttribute('data-theme', t === 'light' ? 'light' : 'dark');
    var l = localStorage.getItem('speakcv_lang') || 'vi';
    document.documentElement.lang = l === 'en' ? 'en' : 'vi';
  } catch (e) {}
})();
`;

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const googleClientId = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID || "disabled-google-oauth";

  return (
    <html lang="vi" data-theme="dark" suppressHydrationWarning className={beVietnamPro.variable}>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeInitScript }} />
      </head>
      <body className={beVietnamPro.className}>
        <GoogleOAuthProvider clientId={googleClientId}>
          <LanguageProvider>
            <AuthProvider>
              <SubscriptionProvider>
                <ThemeProvider>
                  <Toaster position="top-right" />
                  {children}
                </ThemeProvider>
              </SubscriptionProvider>
            </AuthProvider>
          </LanguageProvider>
        </GoogleOAuthProvider>
      </body>
    </html>
  );
}
