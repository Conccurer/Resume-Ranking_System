import React from "react";

export default function ResultCard({ score = 0, label = "Score" }) {
  const pct = Math.max(0, Math.min(100, Math.round(score * 100)));
  const radius = 40;
  const circumference = 2 * Math.PI * radius;
  const dash = (pct / 100) * circumference;

  return (
    <div className="result-card">
      <svg className="progress" width="100" height="100" viewBox="0 0 100 100">
        <g transform="translate(50,50)">
          <circle r={radius} cx="0" cy="0" className="progress-bg" />
          <circle r={radius} cx="0" cy="0" className="progress-fg" strokeDasharray={`${dash} ${circumference - dash}`} />
        </g>
      </svg>
      <div className="result-info">
        <div className="result-value">{(score * 100).toFixed(1)}%</div>
        <div className="result-label">{label}</div>
      </div>
    </div>
  );
}
