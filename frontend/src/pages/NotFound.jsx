import { Link } from "react-router-dom";

export function NotFound() {
  return (
    <section className="animate-fadeIn">
      <div className="page-header">
        <div className="text-[10px] tracking-[0.2em] text-accent uppercase mb-2">
          Navigation
        </div>
        <h2 className="font-display text-[28px] font-extrabold text-text leading-tight">
          Page not found
        </h2>
        <p className="text-[12px] text-muted mt-2 leading-relaxed">
          The page you're looking for doesn't exist.
        </p>
      </div>
      <Link className="btn btn-primary" to="/">
        Back to Overview
      </Link>
    </section>
  );
}
