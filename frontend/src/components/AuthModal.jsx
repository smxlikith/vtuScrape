import { useState } from "react";
import { useApp } from "../context/AppContext";
import { StatusBanner } from "./StatusBanner";

export function AuthModal({ open, onClose }) {
  const { authError, authLoading, login, register } = useApp();
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ name: "", email: "", password: "" });

  if (!open) return null;

  const handleSubmit = async () => {
    const payload = {
      email: form.email,
      password: form.password,
    };
    if (mode === "register") {
      payload.name = form.name || form.email.split("@")[0];
    }
    try {
      if (mode === "login") {
        await login(payload);
      } else {
        await register(payload);
      }
      setForm({ name: "", email: "", password: "" });
      onClose();
    } catch (err) {
      // errors are surfaced via authError in context
    }
  };

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
      <div className="bg-surface border border-border rounded-lg p-6 w-[360px]">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-display text-lg text-text font-bold">
            {mode === "login" ? "Sign in" : "Create account"}
          </h3>
          <button className="btn" onClick={onClose}>
            Close
          </button>
        </div>
        {authError && <StatusBanner type="error">{authError}</StatusBanner>}
        {mode === "register" && (
          <div className="form-group">
            <label className="form-label">Name</label>
            <input
              className="form-input"
              type="text"
              value={form.name}
              onChange={(event) =>
                setForm((prev) => ({ ...prev, name: event.target.value }))
              }
            />
          </div>
        )}
        <div className="form-group">
          <label className="form-label">Email</label>
          <input
            className="form-input"
            type="email"
            value={form.email}
            onChange={(event) =>
              setForm((prev) => ({ ...prev, email: event.target.value }))
            }
          />
        </div>
        <div className="form-group">
          <label className="form-label">Password</label>
          <input
            className="form-input"
            type="password"
            value={form.password}
            onChange={(event) =>
              setForm((prev) => ({ ...prev, password: event.target.value }))
            }
          />
        </div>
        <button
          className="btn btn-primary w-full"
          onClick={handleSubmit}
          disabled={authLoading}
        >
          {authLoading
            ? "Please wait..."
            : mode === "login"
              ? "Sign in"
              : "Create account"}
        </button>
        <div className="mt-4 text-center text-[11px] text-muted">
          {mode === "login" ? "New here?" : "Already have an account?"}{" "}
          <button
            className="text-accent"
            onClick={() => setMode(mode === "login" ? "register" : "login")}
          >
            {mode === "login" ? "Create one" : "Sign in"}
          </button>
        </div>
      </div>
    </div>
  );
}
