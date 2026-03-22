import React from "react";

export default function Spinner() {
  return (
    <div className="spinner" style={{display: 'inline-block', marginLeft: 8}}>
      <svg width="18" height="18" viewBox="0 0 50 50">
        <circle cx="25" cy="25" r="20" stroke="#2563eb" strokeWidth="4" fill="none" strokeOpacity="0.2"/>
        <path d="M45 25a20 20 0 0 0-5-13" stroke="#60a5fa" strokeWidth="4" fill="none" strokeLinecap="round"/>
      </svg>
    </div>
  );
}
