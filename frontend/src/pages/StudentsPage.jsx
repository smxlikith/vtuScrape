import { useMemo, useState } from "react";
import { api } from "../api/client";
import { StatusBanner } from "../components/StatusBanner";
import { useApp } from "../context/AppContext";

export function StudentsPage() {
  const {
    token,
    isAuthed,
    batches,
    branches,
    selectedBatch,
    selectedBranch,
    setSelectedBatch,
    setSelectedBranch,
    subjectSchemeYear,
  } = useApp();

  const [students, setStudents] = useState([]);
  const [studentsMeta, setStudentsMeta] = useState(null);
  const [studentsLoading, setStudentsLoading] = useState(false);
  const [studentsError, setStudentsError] = useState("");
  const [studentSearch, setStudentSearch] = useState("");

  const loadStudents = async () => {
    if (!token || !selectedBatch || !selectedBranch) return;
    setStudentsLoading(true);
    setStudentsError("");
    try {
      const data = await api.studentsByBranch(
        token,
        selectedBatch,
        selectedBranch,
      );
      setStudents(data.students || []);
      setStudentsMeta({
        total: data.total,
        pages: data.pages,
        currentPage: data.current_page,
      });
    } catch (err) {
      setStudentsError(err.message || "Unable to load students");
      setStudents([]);
    } finally {
      setStudentsLoading(false);
    }
  };

  const filteredStudents = useMemo(() => {
    if (!studentSearch) return students;
    const query = studentSearch.toLowerCase();
    return students.filter(
      (student) =>
        student.usn.toLowerCase().includes(query) ||
        student.name.toLowerCase().includes(query),
    );
  }, [students, studentSearch]);

  return (
    <section className="animate-fadeIn">
      <div className="page-header">
        <div className="text-[10px] tracking-[0.2em] text-accent uppercase mb-2">
          Data
        </div>
        <h2 className="font-display text-[28px] font-extrabold text-text leading-tight">
          Students
        </h2>
        <p className="text-[12px] text-muted mt-2 leading-relaxed">
          Browse and search student records across all batches.
        </p>
      </div>

      <div className="card mb-5">
        <div className="form-row">
          <div className="form-group m-0">
            <label className="form-label">Batch Year</label>
            <select
              className="form-input"
              value={selectedBatch}
              onChange={(event) => setSelectedBatch(event.target.value)}
            >
              <option value="">Select batch</option>
              {batches.map((batch) => (
                <option key={batch.id} value={batch.batch_year}>
                  {batch.batch_year}
                </option>
              ))}
            </select>
          </div>
          <div className="form-group m-0">
            <label className="form-label">Branch</label>
            <select
              className="form-input"
              value={selectedBranch}
              onChange={(event) => setSelectedBranch(event.target.value)}
            >
              <option value="">Select branch</option>
              {branches.map((branch) => (
                <option key={branch} value={branch}>
                  {branch}
                </option>
              ))}
            </select>
          </div>
          <div className="form-group m-0 flex items-end">
            <button
              className="btn btn-primary w-full"
              onClick={loadStudents}
              disabled={!isAuthed || studentsLoading}
            >
              {studentsLoading ? "Loading..." : "Search"}
            </button>
          </div>
        </div>
      </div>

      {studentsError && (
        <StatusBanner type="error">{studentsError}</StatusBanner>
      )}
      {studentsMeta && (
        <div className="status-banner">
          <span>
            {studentsMeta.total} students · page {studentsMeta.currentPage} of{" "}
            {studentsMeta.pages}
          </span>
          <span className="text-muted">
            Filtered by {selectedBatch || "—"} / {selectedBranch || "—"}
          </span>
        </div>
      )}

      <div className="search-bar">
        <span className="search-icon">
          <svg
            width="14"
            height="14"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
          >
            <circle cx="11" cy="11" r="8" />
            <path d="m21 21-4.35-4.35" />
          </svg>
        </span>
        <input
          type="text"
          placeholder="Search by USN or name..."
          value={studentSearch}
          onChange={(event) => setStudentSearch(event.target.value)}
        />
      </div>

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>USN</th>
              <th>Name</th>
              <th>Branch</th>
              <th>Batch</th>
              <th>Scheme</th>
            </tr>
          </thead>
          <tbody>
            {filteredStudents.length ? (
              filteredStudents.map((student) => (
                <tr key={student.usn}>
                  <td className="text-accent">{student.usn}</td>
                  <td>{student.name}</td>
                  <td>{student.branch}</td>
                  <td>{selectedBatch || "—"}</td>
                  <td>{subjectSchemeYear || "—"}</td>
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan="5" className="text-muted">
                  {isAuthed
                    ? "No students found for the selected filters."
                    : "Sign in to view students."}
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}
