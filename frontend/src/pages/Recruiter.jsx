import { useEffect, useState } from "react";
import { getApiBaseUrl, getRecruiterJDs, getRankings, uploadJD, uploadResume } from "../api";
import Toast from "../components/Toast";
import Spinner from "../components/Spinner";

function medalForRank(rank) {
  if (rank === 1) return "1st";
  if (rank === 2) return "2nd";
  if (rank === 3) return "3rd";
  return `${rank}th`;
}

function BadgeList({ items }) {
  if (!items?.length) return <p className="recruiter-empty-copy">None</p>;
  return (
    <div className="recruiter-badge-row">
      {items.map((item) => (
        <span key={item} className="badge">
          {item}
        </span>
      ))}
    </div>
  );
}

function PartialList({ items }) {
  if (!items?.length) return <p className="recruiter-empty-copy">None</p>;
  return (
    <div className="recruiter-badge-row">
      {items.map((item) => (
        <span key={item.skill} className="badge">
          {item.skill}: via {item.evidence.join(", ")} ({(item.credit * 100).toFixed(0)}%)
        </span>
      ))}
    </div>
  );
}

export default function Recruiter() {
  const apiBaseUrl = getApiBaseUrl();
  const [jds, setJDs] = useState([]);
  const [jobId, setJobId] = useState("");
  const [rankings, setRankings] = useState([]);
  const [jdFile, setJdFile] = useState(null);
  const [resumeFile, setResumeFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [toast, setToast] = useState("");
  const [expandedRank, setExpandedRank] = useState(null);

  const loadJDs = async () => {
    try {
      const data = await getRecruiterJDs();
      setJDs(data);
    } catch (e) {
      setToast("Failed to load JDs");
    }
  };

  useEffect(() => {
    loadJDs();
  }, []);

  const handleUploadJD = async () => {
    if (!jdFile) return setToast("Select a JD file to upload");
    setLoading(true);
    try {
      const res = await uploadJD(jdFile);
      if (res.job_id) {
        setToast("JD uploaded successfully");
        await loadJDs();
        setJdFile(null);
      } else {
        setToast(res.detail || "Upload failed");
      }
    } catch (e) {
      setToast("Upload failed: " + (e.message || ""));
    } finally {
      setLoading(false);
      setTimeout(() => setToast(""), 3000);
    }
  };

  const loadRankings = async (id) => {
    setJobId(id);
    setExpandedRank(null);
    if (!id) return setRankings([]);
    setLoading(true);
    try {
      const data = await getRankings(id);
      setRankings(data || []);
      if (data?.length) setExpandedRank(data[0].resume_id);
    } catch (e) {
      setToast("Failed to load rankings");
    } finally {
      setLoading(false);
      setTimeout(() => setToast(""), 3000);
    }
  };

  const handleUploadResume = async () => {
    if (!jobId) return setToast("Please select a JD first");
    if (!resumeFile) return setToast("Select a resume file to upload");

    setLoading(true);
    try {
      const res = await uploadResume(jobId, resumeFile);
      if (res.score !== undefined) {
        setToast("Resume uploaded and ranked");
        await loadRankings(jobId);
        setResumeFile(null);
      } else {
        setToast(res.detail || "Upload failed");
      }
    } catch (e) {
      setToast("Upload failed: " + (e.message || ""));
    } finally {
      setLoading(false);
      setTimeout(() => setToast(""), 3000);
    }
  };

  return (
    <div className="container recruiter-dashboard">
      <h2 className="title">Recruiter Dashboard</h2>

      <div className="card">
        <h3>Upload New Job Description</h3>
        <input
          type="file"
          accept=".pdf"
          onChange={(e) => setJdFile(e.target.files[0])}
        />
        <br />
        <br />
        <button onClick={handleUploadJD} disabled={loading}>
          {loading ? (
            <>
              <span>Uploading</span>
              <Spinner />
            </>
          ) : (
            "Upload JD"
          )}
        </button>
      </div>

      <div className="card">
        <h3>Select Job Description</h3>
        <select onChange={(e) => loadRankings(e.target.value)} value={jobId}>
          <option value="">Select a JD</option>
          {jds.map((j) => (
            <option key={j.job_id} value={j.job_id}>
              {j.title}
            </option>
          ))}
        </select>
      </div>

      {jobId && (
        <div className="card">
          <h3>Upload Resume to Rank</h3>
          <input
            type="file"
            accept=".pdf"
            onChange={(e) => setResumeFile(e.target.files[0])}
          />
          <br />
          <br />
          <button onClick={handleUploadResume} disabled={loading}>
            {loading ? (
              <>
                <span>Uploading</span>
                <Spinner />
              </>
            ) : (
              "Upload & Rank Resume"
            )}
          </button>
        </div>
      )}

      {rankings.length > 0 && (
        <div className="card recruiter-rankings-card">
          <div className="recruiter-rankings-header">
            <div>
              <h3>Ranked Candidates</h3>
              <p>Open a candidate to inspect exact matches, partial coverage, and true skill gaps.</p>
            </div>
          </div>

          <div className="recruiter-ranking-list">
            {rankings.map((candidate) => {
              const explanation = candidate.explanation || {};
              const isOpen = expandedRank === candidate.resume_id;
              const finalScore = explanation.final_score ?? candidate.score ?? 0;
              const similarity = explanation.similarity || {};
              const scoreBand = explanation.score_band || explanation.feedback?.match_level || "Match";

              return (
                <article key={candidate.resume_id} className={`recruiter-ranking-item ${isOpen ? "open" : ""}`}>
                  <button
                    type="button"
                    className="recruiter-ranking-summary"
                    onClick={() =>
                      setExpandedRank((current) =>
                        current === candidate.resume_id ? null : candidate.resume_id
                      )
                    }
                  >
                    <div className="recruiter-rank-pill">{medalForRank(candidate.rank)}</div>
                    <div className="recruiter-rank-meta">
                      <strong>{candidate.candidate_name}</strong>
                      <span>{candidate.candidate_email || candidate.resume_name}</span>
                    </div>
                    <div className="recruiter-rank-stats">
                      <span className="badge">{scoreBand}</span>
                      <span className="badge">Score: {(finalScore * 100).toFixed(1)}%</span>
                      <span className="badge">Required: {((similarity.required_coverage || 0) * 100).toFixed(1)}%</span>
                      <span className="badge">Preferred: {((similarity.preferred_coverage || 0) * 100).toFixed(1)}%</span>
                    </div>
                  </button>

                  {isOpen && (
                    <div className="recruiter-ranking-body">
                      <div className="recruiter-ranking-actions">
                        <a
                          href={`${apiBaseUrl}${candidate.resume}`}
                          target="_blank"
                          rel="noreferrer"
                        >
                          View Resume
                        </a>
                        <span className="recruiter-empty-copy">
                          {candidate.job_title}
                        </span>
                      </div>

                      <div className="recruiter-score-grid">
                        <div className="recruiter-score-card">
                          <h4>Overall Evaluation</h4>
                          <div className="recruiter-badge-row">
                            <span className="badge">Final: {(finalScore * 100).toFixed(1)}%</span>
                            <span className="badge">Semantic: {((similarity.semantic || 0) * 100).toFixed(1)}%</span>
                            <span className="badge">Skill overlap: {((similarity.skill_overlap || 0) * 100).toFixed(1)}%</span>
                          </div>
                        </div>

                        <div className="recruiter-score-card">
                          <h4>Exact Matches</h4>
                          <BadgeList items={explanation.matched_skills} />
                        </div>

                        <div className="recruiter-score-card">
                          <h4>Partial Coverage</h4>
                          <PartialList items={explanation.partially_matched_skills} />
                        </div>

                        <div className="recruiter-score-card">
                          <h4>Missing Required Skills</h4>
                          <BadgeList items={explanation.missing_required_skills} />
                        </div>

                        <div className="recruiter-score-card">
                          <h4>Missing Preferred Skills</h4>
                          <BadgeList items={explanation.missing_preferred_skills} />
                        </div>

                        <div className="recruiter-score-card">
                          <h4>Recommended Resume Improvements</h4>
                          <div className="recruiter-suggestion-list">
                            {(explanation.suggestions || []).length ? (
                              explanation.suggestions.map((item, index) => (
                                <div key={`${item.skill}-${index}`} className="badge recruiter-suggestion-chip">
                                  <strong>{item.skill}</strong> - {item.reason}
                                </div>
                              ))
                            ) : (
                              <p className="recruiter-empty-copy">No suggestions generated.</p>
                            )}
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                </article>
              );
            })}
          </div>
        </div>
      )}

      <Toast message={toast} />
    </div>
  );
}
