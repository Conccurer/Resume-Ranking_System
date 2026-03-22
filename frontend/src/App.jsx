import { Routes, Route, Navigate, useLocation } from "react-router-dom";
import { useAuth } from "./context/AuthContext";
import "./App.css";
import Navbar from "./components/Navbar";
import Landing from "./pages/Landing";
import StudentAuth from "./pages/StudentAuth";
import RecruiterAuth from "./pages/RecruiterAuth";
import Student from "./pages/Student";
import Recruiter from "./pages/Recruiter";

// Protected route that requires authentication
function ProtectedRoute({ children, userType }) {
  const { user, loading } = useAuth();

  if (loading) {
    return <div className="container"><p>Loading...</p></div>;
  }

  if (!user) {
    return <Navigate to="/" replace />;
  }

  if (userType && user.user_type !== userType) {
    return <Navigate to="/" replace />;
  }

  return children;
}

export default function App() {
  const { user, loading } = useAuth();
  const location = useLocation();
  const isLandingPage = location.pathname === "/";
  const isAuthPage = location.pathname.startsWith("/auth/");
  const useFullWidthShell = isLandingPage || isAuthPage;

  if (loading) {
    return <div className="container"><p>Loading...</p></div>;
  }

  return (
    <>
      {!useFullWidthShell && <Navbar />}
      <main className={useFullWidthShell ? "full-page-shell" : "container"}>
        <Routes>
          {/* Landing page */}
          <Route path="/" element={<Landing />} />

          {/* Auth pages */}
          <Route path="/auth/student" element={<StudentAuth />} />
          <Route path="/auth/recruiter" element={<RecruiterAuth />} />

          {/* Protected routes */}
          <Route
            path="/student/dashboard"
            element={
              <ProtectedRoute userType="student">
                <Student />
              </ProtectedRoute>
            }
          />

          <Route
            path="/recruiter/dashboard"
            element={
              <ProtectedRoute userType="recruiter">
                <Recruiter />
              </ProtectedRoute>
            }
          />

          {/* Redirect unknown routes */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </>
  );
}
