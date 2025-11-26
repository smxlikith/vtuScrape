import { useLocation } from "react-router-dom";
import { useApp } from "../context/AppContext";

const titleMap = {
  "/": "Overview",
  "/scrape": "Scrape Results",
  "/students": "Students",
  "/results": "Results",
  "/subjects": "Subjects",
};

export function Topbar({ onOpenAuth }) {
  const { user, isAuthed, logout } = useApp();
  const location = useLocation();
  const title = titleMap[location.pathname] || "Dashboard";

  return (
    <div className="h-14 border-b border-border flex items-center px-8 gap-4 shrink-0 bg-bg sticky top-0 z-10">
      <div className="text-[12px] text-muted flex items-center gap-2">
        <span className="text-text">{title}</span>
      </div>
      <div className="ml-auto flex items-center gap-3">
        {isAuthed ? (
          <div className="flex items-center gap-2 text-[11px] text-muted">
            <span className="inline-pill">
              {user?.name || user?.email || "Signed in"}
            </span>
            <button className="btn" onClick={logout}>
              Sign out
            </button>
          </div>
        ) : (
          <button className="btn" onClick={onOpenAuth}>
            Sign in
          </button>
        )}
        <button className="btn">Export</button>
      </div>
    </div>
  );
}
