const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000';

async function request(path, { method = 'GET', body, token, query } = {}) {
  const url = new URL(`${API_BASE_URL}${path}`);
  if (query) {
    Object.entries(query).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') {
        url.searchParams.set(key, value);
      }
    });
  }

  const res = await fetch(url.toString(), {
    method,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const error = data?.error || data?.errors || data?.message || res.statusText;
    throw new Error(Array.isArray(error) ? error.join(', ') : error);
  }
  return data;
}

export const api = {
  register: (payload) => request('/api/auth/register', { method: 'POST', body: payload }),
  login: (payload) => request('/api/auth/login', { method: 'POST', body: payload }),
  me: (token) => request('/api/auth/me', { token }),
  scrapeStudent: (token, payload) => request('/api/scrape/student', { method: 'POST', token, body: payload }),
  scrapeBatch: (token, payload) => request('/api/scrape/batch', { method: 'POST', token, body: payload }),
  scrapeStatus: (token, taskId) => request(`/api/scrape/status/${taskId}`, { token }),
  resultsByUsn: (token, usn) => request(`/api/results/student/${usn}`, { token }),
  resultsByBatchSemester: (token, batch, semester) =>
    request(`/api/results/batch/${batch}/semester/${semester}`, { token }),
  resultsByBatchSubject: (token, batch, subject) =>
    request(`/api/results/batch/${batch}/subject/${subject}`, { token }),
  studentByUsn: (token, usn) => request(`/api/students/${usn}`, { token }),
  studentsByBranch: (token, batch, branch, query) =>
    request(`/api/students/batch/${batch}/branch/${branch}`, { token, query }),
  batches: (token) => request('/api/batch', { token }),
  branches: (token, batch) => request(`/api/branch/${batch}`, { token }),
  uncreditedSubjects: (token, query) => request('/api/subjects/uncredited', { token, query }),
  updateSubjectCredits: (token, payload) => request('/api/subjects/credits', { method: 'POST', token, body: payload }),
  sgpa: (token, usn, semester) => request(`/api/gpa/sgpa/${usn}/${semester}`, { token }),
  cgpa: (token, usn) => request(`/api/gpa/cgpa/${usn}`, { token }),
};
