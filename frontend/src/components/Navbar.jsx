import React from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  const handleDashboard = () => {
    if (user?.user_type === "student") {
      navigate("/student/dashboard");
    } else if (user?.user_type === "recruiter") {
      navigate("/recruiter/dashboard");
    }
  };

  return (
    <header className="nav">
      <div className="nav-left">
        <h1 className="nav-title" onClick={() => navigate("/")} style={{ cursor: "pointer" }}>
          AI Resume Ranking
        </h1>
        <p className="nav-sub">Smart candidate matching</p>
      </div>

      <nav className="nav-actions">
        {user ? (
          <>
            <span className="nav-user">
              {user.name} ({user.user_type})
            </span>
            <button className="nav-btn" onClick={handleDashboard}>
              Dashboard
            </button>
            <button className="nav-btn logout-btn" onClick={handleLogout}>
              Logout
            </button>
          </>
        ) : (
          <>
            <button className="nav-btn" onClick={() => navigate("/auth/student")}>
              Student
            </button>
            <button className="nav-btn" onClick={() => navigate("/auth/recruiter")}>
              Recruiter
            </button>
          </>
        )}
      </nav>
    </header>
  );
}
