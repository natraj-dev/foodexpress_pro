import { createContext, useContext, useEffect, useState, useCallback } from "react";
import { authApi } from "../api/endpoints";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const raw = localStorage.getItem("fx_user");
    return raw ? JSON.parse(raw) : null;
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("fx_access_token");
    if (!token) {
      setLoading(false);
      return;
    }
    authApi
      .me()
      .then(({ data }) => {
        setUser(data);
        localStorage.setItem("fx_user", JSON.stringify(data));
      })
      .catch(() => {
        localStorage.removeItem("fx_access_token");
        localStorage.removeItem("fx_refresh_token");
        localStorage.removeItem("fx_user");
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const persistSession = useCallback((data) => {
    localStorage.setItem("fx_access_token", data.access_token);
    localStorage.setItem("fx_refresh_token", data.refresh_token);
    localStorage.setItem("fx_user", JSON.stringify(data.user));
    setUser(data.user);
  }, []);

  const login = useCallback(
    async (email, password) => {
      const { data } = await authApi.login({ email, password });
      persistSession(data);
      return data.user;
    },
    [persistSession]
  );

  const register = useCallback(
    async (payload) => {
      const { data } = await authApi.register(payload);
      persistSession(data);
      return data.user;
    },
    [persistSession]
  );

  const logout = useCallback(() => {
    localStorage.removeItem("fx_access_token");
    localStorage.removeItem("fx_refresh_token");
    localStorage.removeItem("fx_user");
    setUser(null);
  }, []);

  const refreshMe = useCallback(async () => {
    const { data } = await authApi.me();
    setUser(data);
    localStorage.setItem("fx_user", JSON.stringify(data));
    return data;
  }, []);

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, refreshMe }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
