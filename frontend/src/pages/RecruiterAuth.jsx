import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { recruiterLogin, recruiterRegister } from "../api";
import Toast from "../components/Toast";
import Spinner from "../components/Spinner";

export default function RecruiterAuth() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [mode, setMode] = useState("login"); // "login" or "register"
  const [loading, setLoading] = useState(false);
  const [toast, setToast] = useState("");

  // Login fields
  const [loginEmail, setLoginEmail] = useState("");
  const [loginPassword, setLoginPassword] = useState("");

  // Register fields
  const [name, setName] = useState("");
  const [companyName, setCompanyName] = useState("");
  const [registerEmail, setRegisterEmail] = useState("");
  const [registerPassword, setRegisterPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const handleLogin = async (e) => {
    e.preventDefault();
    if (!loginEmail || !loginPassword) {
      setToast("Please fill all fields");
      return;
    }

    setLoading(true);
    try {
      const res = await recruiterLogin(loginEmail, loginPassword);
      if (res.access_token) {
        login(res.access_token, "recruiter", { email: loginEmail });
        setToast("Login successful!");
        navigate("/recruiter/dashboard");
        setTimeout(() => setToast(""), 2000);
      } else {
        setToast(res.detail || "Login failed");
      }
    } catch (e) {
      setToast("Error: " + (e.message || "Request failed"));
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    if (!name || !companyName || !registerEmail || !registerPassword) {
      setToast("Please fill all fields");
      return;
    }
    if (registerPassword !== confirmPassword) {
      setToast("Passwords do not match");
      return;
    }
    if (registerPassword.length < 6) {
      setToast("Password must be at least 6 characters");
      return;
    }

    setLoading(true);
    try {
      const res = await recruiterRegister(name, companyName, registerEmail, registerPassword);
      if (res.access_token) {
        login(res.access_token, "recruiter", { email: registerEmail, name });
        setToast("Registration successful!");
        navigate("/recruiter/dashboard");
        setTimeout(() => setToast(""), 2000);
      } else {
        setToast(res.detail || "Registration failed");
      }
    } catch (e) {
      setToast("Error: " + (e.message || "Request failed"));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-shell recruiter-auth">
        <section className="auth-spotlight">
          <button type="button" className="auth-back-link" onClick={() => navigate("/")}>
            Back to home
          </button>
          <span className="auth-eyebrow">Recruiter Portal</span>
          <h1>Screen talent faster with a workspace designed for modern hiring teams.</h1>
          <p>
            Access shortlisting tools, AI-assisted ranking, and cleaner candidate review flows built for recruiters.
          </p>

          <div className="auth-highlight-list">
            <div className="auth-highlight-card">
              <strong>Rapid shortlisting</strong>
              <span>Review ranked applicants without sorting through every profile manually.</span>
            </div>
            <div className="auth-highlight-card">
              <strong>Skill-based decisions</strong>
              <span>Prioritize fit, skill coverage, and role relevance over guesswork.</span>
            </div>
            <div className="auth-highlight-card">
              <strong>Cleaner collaboration</strong>
              <span>Keep your recruiting process structured from upload to final review.</span>
            </div>
          </div>
        </section>

        <section className="auth-card auth-card-elevated">
          <div className="auth-card-top">
            <div>
              <span className="auth-chip">Recruiter Access</span>
              <h2>{mode === "login" ? "Welcome back" : "Create your recruiter account"}</h2>
              <p>
                {mode === "login"
                  ? "Sign in to continue managing candidates and hiring workflows."
                  : "Register your recruiter profile to start ranking applicants with AI support."}
              </p>
            </div>

            <div className="auth-toggle">
              <button
                type="button"
                className={mode === "login" ? "active" : ""}
                onClick={() => {
                  setMode("login");
                  setToast("");
                }}
              >
                Login
              </button>
              <button
                type="button"
                className={mode === "register" ? "active" : ""}
                onClick={() => {
                  setMode("register");
                  setToast("");
                }}
              >
                Register
              </button>
            </div>
          </div>

          {mode === "login" ? (
            <form className="auth-form" onSubmit={handleLogin}>
              <label className="auth-field">
                <span>Work Email</span>
                <input
                  type="email"
                  placeholder="Enter your work email"
                  value={loginEmail}
                  onChange={(e) => setLoginEmail(e.target.value)}
                  required
                />
              </label>
              <label className="auth-field">
                <span>Password</span>
                <input
                  type="password"
                  placeholder="Enter your password"
                  value={loginPassword}
                  onChange={(e) => setLoginPassword(e.target.value)}
                  required
                />
              </label>
              <button className="auth-submit-btn recruiter" type="submit" disabled={loading}>
                {loading ? (
                  <>
                    <span>Logging in</span>
                    <Spinner />
                  </>
                ) : (
                  "Login to Recruiter Portal"
                )}
              </button>
            </form>
          ) : (
            <form className="auth-form" onSubmit={handleRegister}>
              <div className="auth-form-grid">
                <label className="auth-field">
                  <span>Full Name</span>
                  <input
                    type="text"
                    placeholder="Enter your full name"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    required
                  />
                </label>
                <label className="auth-field">
                  <span>Company Name</span>
                  <input
                    type="text"
                    placeholder="Enter your company"
                    value={companyName}
                    onChange={(e) => setCompanyName(e.target.value)}
                    required
                  />
                </label>
              </div>
              <label className="auth-field">
                <span>Work Email</span>
                <input
                  type="email"
                  placeholder="Enter your work email"
                  value={registerEmail}
                  onChange={(e) => setRegisterEmail(e.target.value)}
                  required
                />
              </label>
              <div className="auth-form-grid">
                <label className="auth-field">
                  <span>Password</span>
                  <input
                    type="password"
                    placeholder="Minimum 6 characters"
                    value={registerPassword}
                    onChange={(e) => setRegisterPassword(e.target.value)}
                    required
                  />
                </label>
                <label className="auth-field">
                  <span>Confirm Password</span>
                  <input
                    type="password"
                    placeholder="Re-enter your password"
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    required
                  />
                </label>
              </div>
              <button className="auth-submit-btn recruiter" type="submit" disabled={loading}>
                {loading ? (
                  <>
                    <span>Creating account</span>
                    <Spinner />
                  </>
                ) : (
                  "Create Recruiter Account"
                )}
              </button>
            </form>
          )}

          <p className="auth-switch-copy">
            {mode === "login" ? "Need a recruiter account?" : "Already registered?"}{" "}
            <a
              href="#"
              onClick={(e) => {
                e.preventDefault();
                setMode(mode === "login" ? "register" : "login");
                setToast("");
              }}
            >
              {mode === "login" ? "Register here" : "Login here"}
            </a>
          </p>
        </section>
      </div>
      <Toast message={toast} />
    </div>
  );
}
