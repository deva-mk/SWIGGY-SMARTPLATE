import React from "react";
import { Download, Search } from "lucide-react";

export function KpiCard({ label, value, icon: Icon, tone = "orange" }) {
  return (
    <div className={`kpi-card ${tone}`}>
      <div className="kpi-icon">{Icon && <Icon size={20} />}</div>
      <div>
        <span>{label}</span>
        <strong>{value}</strong>
      </div>
    </div>
  );
}

export function PageHeader({ eyebrow, title, description, action }) {
  return (
    <header className="page-header">
      <div>
        <span className="eyebrow">{eyebrow}</span>
        <h1>{title}</h1>
        {description && <p>{description}</p>}
      </div>
      {action}
    </header>
  );
}

export function EmptyState({ text = "No results match your filters." }) {
  return <div className="empty-state"><Search size={22} /><span>{text}</span></div>;
}

export function DownloadButton({ href, label = "Export CSV" }) {
  return <a className="button secondary" href={href} target="_blank" rel="noreferrer"><Download size={17} />{label}</a>;
}
