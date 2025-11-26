import { useEffect, useState } from "react";
import { Outlet, useLocation } from "react-router-dom";
import { Sidebar } from "../components/Sidebar";
import { Topbar } from "../components/Topbar";
import { AuthModal } from "../components/AuthModal";

export function DashboardLayout() {
  const [scrapeOpen, setScrapeOpen] = useState(false);
  const [authOpen, setAuthOpen] = useState(false);
  const location = useLocation();

  useEffect(() => {
    if (location.pathname === "/scrape") {
      setScrapeOpen(true);
    }
  }, [location.pathname]);

  return (
    <div className="flex w-full">
      <Sidebar
        scrapeOpen={scrapeOpen}
        onToggleScrape={() => setScrapeOpen((prev) => !prev)}
      />
      <main className="flex-1 h-screen overflow-y-auto flex flex-col">
        <Topbar onOpenAuth={() => setAuthOpen(true)} />
        <div className="flex-1 p-8">
          <Outlet />
        </div>
      </main>
      <AuthModal open={authOpen} onClose={() => setAuthOpen(false)} />
    </div>
  );
}
