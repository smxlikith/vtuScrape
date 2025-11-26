import { useMemo, useState } from "react";
import { api } from "../api/client";
import { StatusBanner } from "../components/StatusBanner";
import { useApp } from "../context/AppContext";

const statusStyles = {
  pass: "bg-accent2/10 text-accent2 border border-accent2/20",
  fail: "bg-danger/10 text-danger border border-danger/20",
  absent: "bg-orange-400/10 text-orange-400 border border-orange-400/20",
};

export function ResultsPage() {
  const { token, isAuthed } = useApp();
  const [resultView, setResultView] = useState("student");
  const [resultUsn, setResultUsn] = useState("");
  const [resultStudent, setResultStudent] = useState(null);
  const [resultSemester, setResultSemester] = useState("");
  const [resultData, setResultData] = useState({});
  const [resultsLoading, setResultsLoading] = useState(false);
  const [resultsError, setResultsError] = useState("");

  const handleResultSearch = async () => {
    if (!token || !resultUsn) return;
    setResultsLoading(true);
    setResultsError("");
    try {
      const [resultsPayload, studentPayload] = await Promise.all([
        api.resultsByUsn(token, resultUsn),
        api.studentByUsn(token, resultUsn),
      ]);
      setResultData(resultsPayload.results || {});
      const semesters = Object.keys(resultsPayload.results || {});
      setResultSemester(semesters[0] || "");
      setResultStudent(studentPayload);
    } catch (err) {
      setResultsError(err.message || "Unable to load results");
      setResultData({});
      setResultStudent(null);
    } finally {
      setResultsLoading(false);
    }
  };

  const currentResults = useMemo(
    () => (resultSemester ? resultData[resultSemester] || [] : []),
    [resultData, resultSemester],
  );

  return (
    <section className="animate-fadeIn">
      <div className="page-header">
        <div className="text-[10px] tracking-[0.2em] text-accent uppercase mb-2">
          Data
        </div>
        <h2 className="font-display text-[28px] font-extrabold text-text leading-tight">
          Results
        </h2>
        <p className="text-[12px] text-muted mt-2 leading-relaxed">
          View detailed results by student, batch, or subject.
        </p>
      </div>

      <div className="toggle-group">
        {["student", "batch", "subject"].map((view) => (
          <button
            key={view}
            className={`toggle-btn ${resultView === view ? "active" : ""}`}
            onClick={() => setResultView(view)}
          >
            {view === "student"
              ? "By Student"
              : view === "batch"
                ? "By Batch"
                : "By Subject"}
          </button>
        ))}
      </div>

      {resultView === "student" && (
        <>
          <div className="card mb-4">
            <div className="form-row">
              <div className="form-group m-0">
                <label className="form-label">USN</label>
                <input
                  className="form-input"
                  type="text"
                  placeholder="1MV22IS001"
                  value={resultUsn}
                  onChange={(event) => setResultUsn(event.target.value)}
                />
              </div>
              <div className="form-group m-0 flex items-end">
                <button
                  className="btn btn-primary w-full"
                  onClick={handleResultSearch}
                  disabled={!isAuthed || resultsLoading}
                >
                  {resultsLoading ? "Searching..." : "Search"}
                </button>
              </div>
            </div>
          </div>

          {resultsError && (
            <StatusBanner type="error">{resultsError}</StatusBanner>
          )}

          <div className="card">
            <div className="card-title">
              {resultStudent?.usn || resultUsn || "Student Results"}
              {resultStudent?.name ? ` — ${resultStudent.name}` : ""}
              {resultSemester && (
                <span className="badge">Sem {resultSemester}</span>
              )}
            </div>
            {Object.keys(resultData).length > 0 && (
              <div className="form-row mb-4">
                <div className="form-group m-0">
                  <label className="form-label">Semester</label>
                  <select
                    className="form-input"
                    value={resultSemester}
                    onChange={(event) => setResultSemester(event.target.value)}
                  >
                    {Object.keys(resultData).map((semester) => (
                      <option key={semester} value={semester}>
                        {semester}
                      </option>
                    ))}
                  </select>
                </div>
              </div>
            )}
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Subject Code</th>
                    <th>Subject Name</th>
                    <th>Internal</th>
                    <th>External</th>
                    <th>Total</th>
                    <th>Status</th>
                    <th>Date</th>
                  </tr>
                </thead>
                <tbody>
                  {currentResults.length ? (
                    currentResults.map((row) => (
                      <tr key={`${row.subject_code}-${row.result_date}`}>
                        <td className="text-accent2">{row.subject_code}</td>
                        <td>{row.subject_name}</td>
                        <td>{row.internal_marks}</td>
                        <td>{row.external_marks}</td>
                        <td>{row.total_marks}</td>
                        <td>
                          <span
                            className={`badge-status ${
                              statusStyles[row.result_status?.toLowerCase()] ||
                              "border border-border"
                            }`}
                          >
                            {row.result_status}
                          </span>
                        </td>
                        <td>{row.result_date}</td>
                      </tr>
                    ))
                  ) : (
                    <tr>
                      <td colSpan="7" className="text-muted">
                        {isAuthed
                          ? "Search for a student to view results."
                          : "Sign in to view results."}
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}

      {resultView === "batch" && (
        <div className="empty-state">
          <div className="empty-icon">📊</div>
          <p>Select a batch and semester to view results.</p>
        </div>
      )}

      {resultView === "subject" && (
        <div className="empty-state">
          <div className="empty-icon">📚</div>
          <p>Select a subject to view performance across all students.</p>
        </div>
      )}
    </section>
  );
}
