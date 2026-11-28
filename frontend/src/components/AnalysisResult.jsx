import { ArrowRight, ShieldCheck, Download, Activity, Info, Gauge, GitFork, Users, CalendarClock } from "lucide-react";
import MetricCard from "./MetricCard";
import { formatDays, formatHhi, formatNumber, percent } from "../utils/formatters";

const componentMeta = {
  contributor_breadth: { label: "Contributor breadth", max: 30, note: "Observed contributor endpoint records" },
  contributor_distribution: { label: "Contributor distribution", max: 35, note: "Lower sampled top-author concentration scores higher" },
  release_volume: { label: "Release volume", max: 20, note: "Observed releases, capped by the method" },
  release_recency: { label: "Release recency", max: 15, note: "Age of the latest observed release" },
};

function ScoreGauge({ score }) {
  const value = Number.isFinite(Number(score)) ? Math.min(100, Math.max(0, Number(score))) : null;
  return <div className="score-hero">
    <div className="score-gauge" style={{ "--score-angle": `${(value ?? 0) * 3.6}deg` }} role="img" aria-label={value == null ? "Score unavailable" : `Sustainability indicator ${value} out of 100`}>
      <div className="score-gauge-inner"><strong>{value == null ? "—" : Math.round(value)}</strong><span>/ 100</span></div>
    </div>
    <div className="score-summary">
      <div className="eyebrow">PROVISIONAL REFERENCE INDICATOR</div>
      <h3>{value == null ? "Score unavailable" : `${Math.round(value)}% normalized score`}</h3>
      <p>This provisional reference indicator summarizes observed contributor and release signals. The normalized percentage is not a probability of continued maintenance; stars and forks are excluded from the score.</p>
      <div className="score-status"><Gauge size={15}/>{resultBand(value)}</div>
      <small>Not a probability, safety rating, or independently validated prediction.</small>
    </div>
  </div>;
}

function resultBand(score) {
  if (score == null) return "Insufficient score data";
  return "Provisional indicator — not validated";
}

export default function AnalysisResult({ result }) {
  if (!result) return null;

  async function downloadExcel() {
    try {
      const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";
      const token = sessionStorage.getItem("cloud225_token");
      const response = await fetch(`${API}/repositories/${result.id}/export`, { headers: token ? { Authorization: `Bearer ${token}` } : {} });
      if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        throw new Error(data.detail || "Could not export this analysis.");
      }
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${(result.repo_full_name || "repository").replace("/", "_")}_infrascope.xlsx`;
      document.body.appendChild(a); a.click(); a.remove(); URL.revokeObjectURL(url);
    } catch (e) { window.alert(e.message || "Excel export failed."); }
  }

  const metrics = [
    { label: "Stars", value: formatNumber(result.stars), description: "Popularity context only", icon: Activity },
    { label: "Forks", value: formatNumber(result.forks), description: "Popularity context only", icon: GitFork },
    { label: "Contributors observed", value: formatNumber(result.contributors_count), description: "Contributor endpoint count", icon: Users },
    { label: "Sampled commit authors", value: formatNumber(result.active_commit_authors), description: `${formatNumber(result.commit_sample_size)} recent commits sampled`, icon: Users },
    { label: "Top contributor share", value: percent(result.top1_share), description: "Share of sampled commits", icon: Activity },
    { label: "HHI concentration", value: formatHhi(result.hhi), description: "Sampled author concentration", icon: Activity },
    { label: "Releases observed", value: formatNumber(result.releases_count), description: "Up to 200 recent releases", icon: CalendarClock },
    { label: "Average release gap", value: formatDays(result.average_release_gap), description: "Average gap between observed releases", icon: CalendarClock },
  ];

  return <section className="results-section">
    <div className="result-title"><div><div className="eyebrow">REPOSITORY ASSESSMENT COMPLETE</div><h2><a href={result.repo_url} target="_blank" rel="noreferrer">{result.repo_full_name}<ArrowRight size={16}/></a></h2><p>{result.description || "No repository description provided."}</p></div><div className="result-actions"><span className="status-pill"><span/>Analysis saved</span><button type="button" className="secondary-button" onClick={downloadExcel} disabled={!result.id}><Download size={16}/>Export full report</button></div></div>
    <ScoreGauge score={result.sustainability_score} />
    <div className="section-heading"><div><h2>Evidence behind the score</h2><p>Each component has a defined maximum; together they total 100 points.</p></div></div>
    <div className="score-breakdown score-breakdown-prominent"><div className="score-breakdown-heading"><Activity size={18}/><div><strong>Score component breakdown</strong><p>{result.score_method}</p></div></div><div className="score-component-grid">{Object.entries(componentMeta).map(([key, meta]) => { const value = Number(result.score_components?.[key] ?? 0); return <div key={key} className="score-component"><div className="component-label"><span>{meta.label}</span><strong>{value.toFixed(1)}<small> / {meta.max}</small></strong></div><div className="score-track"><span style={{ width: `${Math.min(100, Math.max(0, value / meta.max * 100))}%` }}/></div><p>{meta.note}</p></div>; })}</div></div>
    <div className="section-heading"><div><h2>Repository evidence metrics</h2><p>Observed GitHub data shown separately from the composite score.</p></div></div>
    <div className="metric-grid">{metrics.map(m => <MetricCard key={m.label} {...m}/>)}</div>
    <div className="notice-strip"><ShieldCheck size={18}/><div><strong>How to interpret this result</strong><p>{Array.isArray(result.limitations) ? result.limitations.join(" ") : "These indicators summarize collected repository data and do not independently establish future maintenance continuity."}</p><p><strong>Research status:</strong> {result.prediction_status === "exploratory_heuristic_not_validated" ? "This continuity band is an exploratory heuristic, not a trained or independently validated prediction." : "Interpret results as descriptive evidence."}</p></div></div>
  </section>;
}
