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
  ReactNode,
} from "react";
import { useRouter } from "next/navigation";

interface AuthContextType {
  user: string | null;
  role: string | null;
  token: string | null;
  isLoading: boolean;
  login: (token: string, name: string, role: string) => void;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType>({} as AuthContextType);

function isJwtExpired(token: string): boolean {
  try {
    const parts = token.split(".");
    if (parts.length !== 3) return false;
    const payload = JSON.parse(atob(parts[1].replace(/-/g, "+").replace(/_/g, "/")));
    if (!payload.exp) return false;
    return payload.exp * 1000 < Date.now();
  } catch {
    return false;
  }
}

export function getStoredAuthToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("token") || sessionStorage.getItem("token");
}

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [user, setUser] = useState<string | null>(null);
  const [role, setRole] = useState<string | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    const storedToken = localStorage.getItem("token") || sessionStorage.getItem("token");
    const storedUser = localStorage.getItem("userName") || sessionStorage.getItem("userName");
    const storedRole = localStorage.getItem("userRole") || sessionStorage.getItem("userRole");

    if (storedToken && storedUser && !isJwtExpired(storedToken)) {
      localStorage.setItem("token", storedToken);
      localStorage.setItem("userName", storedUser);
      localStorage.setItem("userRole", storedRole || "user");
      // Keep sessionStorage mirrored for any legacy components reading it
      sessionStorage.setItem("token", storedToken);
      sessionStorage.setItem("userName", storedUser);
      sessionStorage.setItem("userRole", storedRole || "user");

      setToken(storedToken);
      setUser(storedUser);
      setRole(storedRole || "user");
    } else if (storedToken && isJwtExpired(storedToken)) {
      localStorage.removeItem("token");
      localStorage.removeItem("userName");
      localStorage.removeItem("userRole");
      sessionStorage.removeItem("token");
      sessionStorage.removeItem("userName");
      sessionStorage.removeItem("userRole");
    }

    setIsLoading(false);
  }, []);

  const login = (newToken: string, newName: string, newRole: string) => {
    localStorage.setItem("token", newToken);
    localStorage.setItem("userName", newName);
    localStorage.setItem("userRole", newRole);
    sessionStorage.setItem("token", newToken);
    sessionStorage.setItem("userName", newName);
    sessionStorage.setItem("userRole", newRole);

    setToken(newToken);
    setUser(newName);
    setRole(newRole);
    window.dispatchEvent(new Event("auth-changed"));
    if (newRole === "admin") {
      router.push("/admin");
    } else {
      router.push("/interview");
    }
  };

  const logout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("userName");
    localStorage.removeItem("userRole");
    localStorage.removeItem("userProfile");
    localStorage.removeItem("guest_msg_count");
    sessionStorage.removeItem("token");
    sessionStorage.removeItem("userName");
    sessionStorage.removeItem("userRole");
    sessionStorage.removeItem("interview_context");

    setUser(null);
    setRole(null);
    setToken(null);
    window.dispatchEvent(new Event("auth-changed"));
    router.push("/login");
  };

  return (
    <AuthContext.Provider value={{ user, role, token, isLoading, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
