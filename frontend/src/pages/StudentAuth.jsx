import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { studentLogin, studentRegister } from "../api";
import Toast from "../components/Toast";
import Spinner from "../components/Spinner";

export default function StudentAuth() {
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
  const [enrollmentNo, setEnrollmentNo] = useState("");
  const [collegeName, setCollegeName] = useState("");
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
      const res = await studentLogin(loginEmail, loginPassword);
      if (res.access_token) {
        login(res.access_token, "student", { email: loginEmail });
        setToast("Login successful!");
        navigate("/student/dashboard");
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
    if (!name || !enrollmentNo || !collegeName || !registerEmail || !registerPassword) {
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
      const res = await studentRegister(name, enrollmentNo, collegeName, registerEmail, registerPassword);
      if (res.access_token) {
        login(res.access_token, "student", { email: registerEmail, name });
        setToast("Registration successful!");
        navigate("/student/dashboard");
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
      <div className="auth-shell student-auth">
        <section className="auth-spotlight">
          <button type="button" className="auth-back-link" onClick={() => navigate("/")}>
            Back to home
          </button>
          <span className="auth-eyebrow">Student Portal</span>
          <h1>Move from resume to shortlist with a cleaner application workflow.</h1>
          <p>
            Sign in to track your profile, improve role alignment, and use AI-powered insights to strengthen every
            submission.
          </p>

          <div className="auth-highlight-list">
            <div className="auth-highlight-card">
              <strong>Resume feedback</strong>
              <span>Understand how your profile aligns with the roles you want.</span>
            </div>
            <div className="auth-highlight-card">
              <strong>Skill visibility</strong>
              <span>Surface strengths, missing keywords, and ranking factors faster.</span>
            </div>
            <div className="auth-highlight-card">
              <strong>Faster applications</strong>
              <span>Stay ready to apply with one place for your account and progress.</span>
            </div>
          </div>
        </section>

        <section className="auth-card auth-card-elevated">
          <div className="auth-card-top">
            <div>
              <span className="auth-chip">Student Access</span>
              <h2>{mode === "login" ? "Welcome back" : "Create your account"}</h2>
              <p>
                {mode === "login"
                  ? "Continue where you left off and access your student dashboard."
                  : "Register to start submitting resumes and receiving AI-driven match feedback."}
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
                <span>Email Address</span>
                <input
                  type="email"
                  placeholder="Enter your email"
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
              <button className="auth-submit-btn" type="submit" disabled={loading}>
                {loading ? (
                  <>
                    <span>Logging in</span>
                    <Spinner />
                  </>
                ) : (
                  "Login to Student Portal"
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
                  <span>Enrollment Number</span>
                  <input
                    type="text"
                    placeholder="Enter your enrollment number"
                    value={enrollmentNo}
                    onChange={(e) => setEnrollmentNo(e.target.value)}
                    required
                  />
                </label>
              </div>
              <label className="auth-field">
                <span>College Name</span>
                <input
                  type="text"
                  placeholder="Enter your college name"
                  value={collegeName}
                  onChange={(e) => setCollegeName(e.target.value)}
                  required
                />
              </label>
              <label className="auth-field">
                <span>Email Address</span>
                <input
                  type="email"
                  placeholder="Enter your email"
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
              <button className="auth-submit-btn" type="submit" disabled={loading}>
                {loading ? (
                  <>
                    <span>Creating account</span>
                    <Spinner />
                  </>
                ) : (
                  "Create Student Account"
                )}
              </button>
            </form>
          )}

          <p className="auth-switch-copy">
            {mode === "login" ? "Need a new account?" : "Already registered?"}{" "}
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
