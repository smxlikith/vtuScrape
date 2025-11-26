export function StatusBanner({ type = "info", children, className = "" }) {
  const classes =
    type === "error"
      ? "status-banner error"
      : type === "success"
        ? "status-banner success"
        : "status-banner";

  return <div className={`${classes} ${className}`}>{children}</div>;
}
