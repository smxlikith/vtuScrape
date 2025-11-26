import { StatusBanner } from "../components/StatusBanner";
import { useApp } from "../context/AppContext";

export function OverviewPage() {
  const { isAuthed, batches, branches, user, selectedBatch, selectedBranch } =
    useApp();
  const cards = [
    { label: "Batches Tracked", value: batches.length, sub: "loaded from API" },
    { label: "Branches", value: branches.length, sub: "current batch" },
    {
      label: "Signed In",
      value: isAuthed ? "Yes" : "No",
      sub: user?.email || "authentication",
    },
    {
      label: "Active Batch",
      value: selectedBatch || "—",
      sub: selectedBranch || "branch",
    },
  ];

  return (
    <section className="animate-fadeIn">
      <div className="page-header">
        <div className="text-[10px] tracking-[0.2em] text-accent uppercase mb-2">
          Dashboard
        </div>
        <h2 className="font-display text-[28px] font-extrabold text-text leading-tight">
          Overview
        </h2>
        <p className="text-[12px] text-muted mt-2 leading-relaxed">
          Academic performance summary across all batches and branches.
        </p>
      </div>

      {!isAuthed && (
        <StatusBanner>
          <span>Connect your account to unlock scraping and data views.</span>
        </StatusBanner>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4 mb-6">
        {cards.map((stat) => (
          <div key={stat.label} className="stat-card">
            <div className="text-[10px] tracking-[0.15em] text-muted uppercase mb-2">
              {stat.label}
            </div>
            <div className="font-display text-[32px] font-extrabold text-text leading-none mb-1.5">
              {stat.value}
            </div>
            <div className="text-[11px] text-muted">{stat.sub}</div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-4">
        <div className="card">
          <div className="card-title">
            Pass Rate by Branch
            <span className="badge">Awaiting data</span>
          </div>
          <div className="empty-state">
            <div className="empty-icon">📈</div>
            <p>Analytics data will appear once results are synced.</p>
          </div>
        </div>

        <div className="card">
          <div className="card-title">Recent Scrape Jobs</div>
          <div className="empty-state">
            <div className="empty-icon">🧭</div>
            <p>Start a scrape to see real-time progress here.</p>
          </div>
        </div>
      </div>
    </section>
  );
}
