import { useEffect, useState } from "react";
import { getJDs, studentApply, selfCheck } from "../api";
import ResultCard from "../components/ResultCard";
import Toast from "../components/Toast";
import Spinner from "../components/Spinner";

export default function Student() {
  const [jds, setJDs] = useState([]);
  const [jobId, setJobId] = useState("");
  const [resume, setResume] = useState(null);
  const [jdFile, setJdFile] = useState(null);
  const [mode, setMode] = useState("apply");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [toast, setToast] = useState("");
  const [showRaw, setShowRaw] = useState(false);

  useEffect(() => {
    const loadJDs = async () => {
      try {
        const data = await getJDs();
        setJDs(data);
      } catch (e) {
        setToast("Failed to load JDs");
      }
    };
    loadJDs();
  }, []);

  const apply = async () => {
    if (!jobId || !resume) return setToast("Please select a JD and upload resume.");
    setLoading(true);
    try {
      const res = await studentApply(jobId, resume);
      setResult(res);
      setToast("Application result received");
    } catch (e) {
      setToast("Error: " + (e.message || "Request failed"));
    } finally {
      setLoading(false);
      setTimeout(() => setToast(""), 3000);
    }
  };

  const runSelfCheck = async () => {
    if (!jdFile || !resume) return setToast("Please upload both JD and resume.");
    setLoading(true);
    try {
      const res = await selfCheck(jdFile, resume);
      setResult(res);
      setToast("Self-check complete");
    } catch (e) {
      setToast("Error: " + (e.message || "Request failed"));
    } finally {
      setLoading(false);
      setTimeout(() => setToast(""), 3000);
    }
  };

  const score = (result && (result.score ?? result.final_score)) || 0;
  const scoreBand = result?.score_band || result?.feedback?.match_level || (score ? "Match" : "No score");
  const renderBadges = (items) =>
    (items || []).map((item) => (
      <span key={item} className="badge">
        {item}
      </span>
    ));
  const renderPartialMatches = (items) =>
    (items || []).map((item) => (
      <span key={item.skill} className="badge">
        {item.skill}: covered via {item.evidence.join(", ")} ({(item.credit * 100).toFixed(0)}%)
      </span>
    ));

  return (
    <div>
      <div className="container">
        <h2 className="title">Student Dashboard</h2>

        <div className="row">
          <button
            onClick={() => setMode("apply")}
            className={mode === "apply" ? "active" : ""}
          >
            Apply to Job
          </button>
          <button
            onClick={() => setMode("self")}
            className={mode === "self" ? "active" : ""}
          >
            Self Check
          </button>
        </div>

        <div className="card">
          {mode === "apply" && (
            <>
              <p>Select Job Description</p>
              <select onChange={(e) => setJobId(e.target.value)} value={jobId}>
                <option value="">Select a JD</option>
                {jds.map((j) => (
                  <option key={j.job_id} value={j.job_id}>
                    {j.title}
                  </option>
                ))}
              </select>
            </>
          )}

          {mode === "self" && (
            <>
              <p>Upload Job Description</p>
              <input
                type="file"
                accept=".pdf"
                onChange={(e) => setJdFile(e.target.files[0])}
              />
            </>
          )}

          <p style={{ marginTop: "1rem" }}>Upload Resume</p>
          <input
            type="file"
            accept=".pdf"
            onChange={(e) => setResume(e.target.files[0])}
          />

          <br />
          <br />

          {mode === "apply" && (
            <button onClick={apply} disabled={loading}>
              {loading ? (
                <>
                  <span>Applying</span>
                  <Spinner />
                </>
              ) : (
                "Apply"
              )}
            </button>
          )}
          {mode === "self" && (
            <button onClick={runSelfCheck} disabled={loading}>
              {loading ? (
                <>
                  <span>Checking</span>
                  <Spinner />
                </>
              ) : (
                "Check"
              )}
            </button>
          )}
        </div>

        {result && (
          <div className="card">
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
              }}
            >
              <h3>Final Match Score</h3>
              <div>
                <button
                  onClick={() => setShowRaw((r) => !r)}
                  style={{ marginRight: 8 }}
                >
                  {showRaw ? "Hide" : "Show"} Raw
                </button>
              </div>
            </div>

            <div style={{ display: "flex", gap: 24, alignItems: "center" }}>
              <ResultCard
                score={score}
                label={scoreBand}
              />

              <div style={{ flex: 1 }}>
                <h4>Match Summary</h4>
                <div>
                  <span className="badge">{scoreBand}</span>
                </div>

                <h4>Model Scores</h4>
                <div>
                  {result.model_scores &&
                    Object.entries(result.model_scores).map(([k, v]) => (
                      <span key={k} className="badge">
                        {k}: {(v * 100).toFixed(1)}%
                      </span>
                    ))}
                </div>

                <h4 style={{ marginTop: 12 }}>Similarity</h4>
                <div>
                  {result.similarity &&
                    Object.entries(result.similarity).map(([k, v]) => (
                      <span key={k} className="badge">
                        {k}: {(v * 100).toFixed(1)}%
                      </span>
                    ))}
                </div>

                <h4 style={{ marginTop: 12 }}>Score Breakdown</h4>
                <div>
                  <span className="badge">
                    final: {(score * 100).toFixed(1)}%
                  </span>
                  {result?.debug?.scoring?.raw_ml_ensemble !== undefined && (
                    <span className="badge">
                      raw ml: {(result.debug.scoring.raw_ml_ensemble * 100).toFixed(1)}%
                    </span>
                  )}
                  {result?.similarity?.semantic !== undefined && (
                    <span className="badge">
                      semantic: {(result.similarity.semantic * 100).toFixed(1)}%
                    </span>
                  )}
                  {result?.similarity?.skill_overlap !== undefined && (
                    <span className="badge">
                      skill overlap: {(result.similarity.skill_overlap * 100).toFixed(1)}%
                    </span>
                  )}
                  {result?.similarity?.required_coverage !== undefined && (
                    <span className="badge">
                      required: {(result.similarity.required_coverage * 100).toFixed(1)}%
                    </span>
                  )}
                  {result?.similarity?.preferred_coverage !== undefined && (
                    <span className="badge">
                      preferred: {(result.similarity.preferred_coverage * 100).toFixed(1)}%
                    </span>
                  )}
                </div>

                <h4 style={{ marginTop: 12 }}>Exactly Matched Skills</h4>
                <div>
                  {renderBadges(result.matched_skills)}
                </div>

                <h4 style={{ marginTop: 12 }}>Partially Covered Skills</h4>
                <div>
                  {renderPartialMatches(result.partially_matched_skills)}
                </div>

                <h4 style={{ marginTop: 12 }}>Missing Required Skills</h4>
                <div>
                  {renderBadges(result.missing_required_skills)}
                </div>

                <h4 style={{ marginTop: 12 }}>Partially Covered Required Skills</h4>
                <div>
                  {renderPartialMatches(result.partially_matched_required_skills)}
                </div>

                <h4 style={{ marginTop: 12 }}>Missing Preferred Skills</h4>
                <div>
                  {renderBadges(result.missing_preferred_skills)}
                </div>

                <h4 style={{ marginTop: 12 }}>Partially Covered Preferred Skills</h4>
                <div>
                  {renderPartialMatches(result.partially_matched_preferred_skills)}
                </div>

                <h4 style={{ marginTop: 12 }}>Suggested Improvements</h4>
                <div style={{ display: "grid", gap: 10 }}>
                  {(result.suggestions || []).map((item, index) => (
                    <div key={`${item.skill}-${index}`} className="badge" style={{ display: "block", borderRadius: 16 }}>
                      <strong>{item.skill}</strong> {" - "} {item.reason} {" "}
                      <em>({item.priority})</em>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {showRaw && (
              <div style={{ marginTop: 12 }}>
                <h4>Raw Server Response</h4>
                <pre
                  style={{
                    whiteSpace: "pre-wrap",
                    maxHeight: 260,
                    overflow: "auto",
                  }}
                >
                  {JSON.stringify(result, null, 2)}
                </pre>
              </div>
            )}
          </div>
        )}
      </div>

      <Toast message={toast} />
    </div>
  );
}
