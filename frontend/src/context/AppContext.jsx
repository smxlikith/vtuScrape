import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";
import { api } from "../api/client";

const AppContext = createContext(null);

export function AppProvider({ children }) {
  const [token, setToken] = useState(
    () => localStorage.getItem("vtu_token") || "",
  );
  const [user, setUser] = useState(() => {
    const stored = localStorage.getItem("vtu_user");
    return stored ? JSON.parse(stored) : null;
  });

  const [authError, setAuthError] = useState("");
  const [authLoading, setAuthLoading] = useState(false);

  const [batches, setBatches] = useState([]);
  const [branches, setBranches] = useState([]);
  const [selectedBatch, setSelectedBatch] = useState("");
  const [selectedBranch, setSelectedBranch] = useState("");
  const [subjectSchemeYear, setSubjectSchemeYear] = useState("");

  const isAuthed = Boolean(token);

  const setAuthState = useCallback((payload) => {
    setToken(payload.token);
    setUser(payload.user);
    localStorage.setItem("vtu_token", payload.token);
    localStorage.setItem("vtu_user", JSON.stringify(payload.user));
  }, []);

  const login = useCallback(
    async (payload) => {
      setAuthError("");
      setAuthLoading(true);
      try {
        const data = await api.login(payload);
        setAuthState(data);
        return data;
      } catch (err) {
        setAuthError(err.message || "Authentication failed");
        throw err;
      } finally {
        setAuthLoading(false);
      }
    },
    [setAuthState],
  );

  const register = useCallback(
    async (payload) => {
      setAuthError("");
      setAuthLoading(true);
      try {
        const data = await api.register(payload);
        setAuthState(data);
        return data;
      } catch (err) {
        setAuthError(err.message || "Authentication failed");
        throw err;
      } finally {
        setAuthLoading(false);
      }
    },
    [setAuthState],
  );

  const logout = useCallback(() => {
    setToken("");
    setUser(null);
    localStorage.removeItem("vtu_token");
    localStorage.removeItem("vtu_user");
  }, []);

  useEffect(() => {
    if (!token || user) return;
    api
      .me(token)
      .then((data) => {
        setUser(data);
        localStorage.setItem("vtu_user", JSON.stringify(data));
      })
      .catch(() => {
        logout();
      });
  }, [token, user, logout]);

  useEffect(() => {
    if (!token) {
      setBatches([]);
      setBranches([]);
      return;
    }
    api
      .batches(token)
      .then((data) => {
        setBatches(data.batches || []);
        if (!selectedBatch && data.batches?.length) {
          const first = data.batches[0];
          setSelectedBatch(String(first.batch_year));
          setSubjectSchemeYear(String(first.scheme_year));
        }
      })
      .catch(() => {
        setBatches([]);
      });
  }, [token, selectedBatch]);

  useEffect(() => {
    if (!token || !selectedBatch) {
      setBranches([]);
      setSelectedBranch("");
      return;
    }
    api
      .branches(token, selectedBatch)
      .then((data) => {
        const branchList = data.branch || [];
        setBranches(branchList);
        if (branchList.length && !branchList.includes(selectedBranch)) {
          setSelectedBranch(branchList[0]);
        }
      })
      .catch(() => {
        setBranches([]);
        setSelectedBranch("");
      });
  }, [token, selectedBatch, selectedBranch]);

  const value = useMemo(
    () => ({
      token,
      user,
      isAuthed,
      authError,
      authLoading,
      login,
      register,
      logout,
      batches,
      branches,
      selectedBatch,
      selectedBranch,
      subjectSchemeYear,
      setSelectedBatch,
      setSelectedBranch,
      setSubjectSchemeYear,
    }),
    [
      token,
      user,
      isAuthed,
      authError,
      authLoading,
      login,
      register,
      logout,
      batches,
      branches,
      selectedBatch,
      selectedBranch,
      subjectSchemeYear,
    ],
  );

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export function useApp() {
  const context = useContext(AppContext);
  if (!context) {
    throw new Error("useApp must be used within AppProvider");
  }
  return context;
}
