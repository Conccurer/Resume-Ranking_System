const API = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export function getApiBaseUrl() {
  return API;
}

// Get token from localStorage
function getToken() {
  return localStorage.getItem("token");
}

// Get auth header
function getAuthHeader() {
  const token = getToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

// ==================== Auth Endpoints ====================

export async function studentRegister(name, enrollmentNo, collegeName, email, password) {
  const res = await fetch(`${API}/auth/student/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, enrollment_no: enrollmentNo, college_name: collegeName, email, password })
  });
  return res.json();
}

export async function studentLogin(email, password) {
  const res = await fetch(`${API}/auth/student/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password })
  });
  return res.json();
}

export async function recruiterRegister(name, companyName, email, password) {
  const res = await fetch(`${API}/auth/recruiter/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, company_name: companyName, email, password })
  });
  return res.json();
}

export async function recruiterLogin(email, password) {
  const res = await fetch(`${API}/auth/recruiter/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password })
  });
  return res.json();
}

export async function getCurrentUser() {
  const res = await fetch(`${API}/auth/me`, {
    headers: getAuthHeader()
  });
  if (!res.ok) return null;
  return res.json();
}

// ==================== Job & Application Endpoints ====================

export async function getJDs() {
  const res = await fetch(`${API}/jds`, {
    headers: getAuthHeader()
  });
  return res.json();
}

export async function studentApply(jobId, file) {
  const form = new FormData();
  form.append("file", file);

  const res = await fetch(`${API}/student/apply/${jobId}`, {
    method: "POST",
    headers: getAuthHeader(),
    body: form
  });

  return res.json();
}

export async function selfCheck(jdFile, resumeFile) {
  const form = new FormData();
  form.append("jd", jdFile);
  form.append("resume", resumeFile);

  const res = await fetch(`${API}/student/self-check`, {
    method: "POST",
    headers: getAuthHeader(),
    body: form
  });

  return res.json();
}

export async function getRankings(jobId) {
  const res = await fetch(`${API}/recruiter/jd/${jobId}/rankings`, {
    headers: getAuthHeader()
  });
  return res.json();
}

export async function getRecruiterJDs() {
  const res = await fetch(`${API}/recruiter/jds`, {
    headers: getAuthHeader()
  });
  return res.json();
}

export async function uploadJD(file) {
  const form = new FormData();
  form.append("file", file);

  const res = await fetch(`${API}/recruiter/upload-jd`, {
    method: "POST",
    headers: getAuthHeader(),
    body: form
  });

  return res.json();
}

export async function uploadResume(jobId, file) {
  const form = new FormData();
  form.append("file", file);

  const res = await fetch(`${API}/recruiter/upload-resume/${jobId}`, {
    method: "POST",
    headers: getAuthHeader(),
    body: form
  });

  return res.json();
}
