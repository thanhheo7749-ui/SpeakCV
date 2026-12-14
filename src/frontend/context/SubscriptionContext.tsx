/*
 * Copyright (c) 2026 SpeakCV Team
 * This project is licensed under the MIT License.
 * See the LICENSE file in the project root for more information.
 */

"use client";
import {
  createContext,
  useContext,
  useState,
  useEffect,
  useCallback,
  ReactNode,
} from "react";
import { getMyProfile, upgradeToPro as upgradeApi } from "@/services/api";
import { getStoredAuthToken } from "@/context/AuthContext";

interface SubscriptionContextType {
  plan: "free" | "pro";
  tokens: number;
  upgradeToPro: () => Promise<void>;
  refreshSubscription: () => Promise<void>;
}

const SubscriptionContext = createContext<SubscriptionContextType>(
  {} as SubscriptionContextType,
);

export const SubscriptionProvider = ({ children }: { children: ReactNode }) => {
  const [plan, setPlan] = useState<"free" | "pro">("free");
  const [tokens, setTokens] = useState(100);

  const refreshSubscription = useCallback(async () => {
    const token = getStoredAuthToken();
    if (!token) {
      setPlan("free");
      setTokens(100);
      return;
    }

    try {
      const profile = await getMyProfile();
      const userPlan = profile.plan === "pro" ? "pro" : "free";
      setPlan(userPlan);
      setTokens(profile.credits ?? (userPlan === "pro" ? 10000 : 100));
    } catch {
      setPlan("free");
      setTokens(100);
    }
  }, []);

  useEffect(() => {
    refreshSubscription();

    const handleStorage = (e: StorageEvent) => {
      if (e.key === "token") {
        refreshSubscription();
      }
    };
    const handleAuthChanged = () => refreshSubscription();
    window.addEventListener("auth-changed", handleAuthChanged);
    window.addEventListener("storage", handleStorage);
    return () => {
      window.removeEventListener("auth-changed", handleAuthChanged);
      window.removeEventListener("storage", handleStorage);
    };
  }, [refreshSubscription]);

  const upgradeToPro = async () => {
    try {
      await upgradeApi();
      setPlan("pro");
      setTokens(10000);
      window.dispatchEvent(new Event("auth-changed"));
    } catch (e) {
      console.error("Failed to upgrade:", e);
    }
  };

  return (
    <SubscriptionContext.Provider
      value={{ plan, tokens, upgradeToPro, refreshSubscription }}
    >
      {children}
    </SubscriptionContext.Provider>
  );
};

export const useSubscription = () => useContext(SubscriptionContext);
