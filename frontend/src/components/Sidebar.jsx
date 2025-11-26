import { NavLink } from "react-router-dom";
import { Icon } from "./Icon";

export function Sidebar({ scrapeOpen, onToggleScrape }) {
  const navClass = ({ isActive }) =>
    `nav-item w-full text-left ${
      isActive
        ? "text-accent bg-accent/10 border border-accent/20"
        : "text-muted border border-transparent hover:text-text hover:bg-surface2"
    }`;

  return (
    <aside className="w-[240px] h-screen bg-surface border-r border-border flex flex-col shrink-0 relative z-10">
      <div className="px-6 pt-7 pb-6 border-b border-border">
        <div className="font-display text-[10px] font-bold tracking-[0.2em] text-accent uppercase mb-1.5">
          vtuScrape
        </div>
        <h1 className="font-display text-lg font-extrabold leading-tight text-text">
          Results
          <br />
          Dashboard
        </h1>
      </div>

      <nav className="flex-1 py-4 overflow-y-auto scrollbar-thin">
        <div className="px-3 mb-2">
          <div className="text-[9px] tracking-[0.2em] text-muted uppercase px-3 pb-1.5">
            Overview
          </div>
          <NavLink to="/" className={navClass} end>
            <span className="icon">
              <Icon name="overview" />
            </span>
            Overview
          </NavLink>
        </div>

        <div className="px-3 mb-2">
          <div className="text-[9px] tracking-[0.2em] text-muted uppercase px-3 pb-1.5">
            Scrape
          </div>
          <button
            type="button"
            onClick={onToggleScrape}
            className={navClass({ isActive: scrapeOpen })}
          >
            <span className="icon">
              <Icon name="scrape" />
            </span>
            Scrape Results
          </button>

          <div
            className={`ml-6 pl-3 mt-1 border-l border-border ${scrapeOpen ? "block" : "hidden"}`}
          >
            <NavLink
              to="/scrape?mode=single"
              className="nav-item w-full text-left text-[11px] text-muted hover:text-text hover:bg-surface2"
            >
              — Single Student
            </NavLink>
            <NavLink
              to="/scrape?mode=batch"
              className="nav-item w-full text-left text-[11px] text-muted hover:text-text hover:bg-surface2"
            >
              — Batch Scrape
            </NavLink>
          </div>
        </div>

        <div className="px-3">
          <div className="text-[9px] tracking-[0.2em] text-muted uppercase px-3 pb-1.5">
            Data
          </div>
          <NavLink to="/students" className={navClass}>
            <span className="icon">
              <Icon name="students" />
            </span>
            Students
          </NavLink>
          <NavLink to="/results" className={navClass}>
            <span className="icon">
              <Icon name="results" />
            </span>
            Results
          </NavLink>
          <NavLink to="/subjects" className={navClass}>
            <span className="icon">
              <Icon name="subjects" />
            </span>
            Subjects
          </NavLink>
        </div>
      </nav>

      <div className="p-4 border-t border-border">
        <div className="flex items-center gap-2 text-[11px] text-muted">
          <span className="w-1.5 h-1.5 rounded-full bg-accent2 animate-pulseSoft" />
          <span>System online</span>
        </div>
      </div>
    </aside>
  );
}
