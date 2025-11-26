import { useState } from "react";
import { api } from "../api/client";
import { StatusBanner } from "../components/StatusBanner";
import { useApp } from "../context/AppContext";

export function SubjectsPage() {
  const { token, isAuthed, batches, subjectSchemeYear, setSubjectSchemeYear } =
    useApp();
  const [subjectSemester, setSubjectSemester] = useState("");
  const [uncreditedSubjects, setUncreditedSubjects] = useState([]);
  const [subjectCredits, setSubjectCredits] = useState({});
  const [subjectsLoading, setSubjectsLoading] = useState(false);
  const [subjectsMessage, setSubjectsMessage] = useState(null);

  const loadUncredited = async () => {
    if (!token || !subjectSemester || !subjectSchemeYear) return;
    setSubjectsLoading(true);
    setSubjectsMessage(null);
    try {
      const data = await api.uncreditedSubjects(token, {
        semester: subjectSemester,
        scheme_year: subjectSchemeYear,
      });
      setUncreditedSubjects(data.subjects || []);
      setSubjectCredits({});
    } catch (err) {
      setUncreditedSubjects([]);
      setSubjectsMessage({ type: "error", message: err.message });
    } finally {
      setSubjectsLoading(false);
    }
  };

  const handleSaveCredits = async () => {
    if (!token) return;
    const creditsPayload = Object.entries(subjectCredits)
      .filter(([, value]) => value !== "")
      .map(([id, value]) => ({ id: Number(id), credits: Number(value) }));
    if (!creditsPayload.length) {
      setSubjectsMessage({
        type: "error",
        message: "Add credits before saving.",
      });
      return;
    }
    try {
      await api.updateSubjectCredits(token, { credits: creditsPayload });
      setSubjectsMessage({
        type: "success",
        message: "Credits updated successfully.",
      });
      await loadUncredited();
    } catch (err) {
      setSubjectsMessage({ type: "error", message: err.message });
    }
  };

  return (
    <section className="animate-fadeIn">
      <div className="page-header">
        <div className="text-[10px] tracking-[0.2em] text-accent uppercase mb-2">
          Data
        </div>
        <h2 className="font-display text-[28px] font-extrabold text-text leading-tight">
          Subjects
        </h2>
        <p className="text-[12px] text-muted mt-2 leading-relaxed">
          Manage subject credits. Uncredited subjects must be updated before
          SGPA can be calculated.
        </p>
      </div>

      {subjectsMessage && (
        <StatusBanner type={subjectsMessage.type}>
          {subjectsMessage.message}
        </StatusBanner>
      )}

      <div className="card">
        <div className="card-title">
          Uncredited Subjects{" "}
          <span className="badge">{uncreditedSubjects.length} pending</span>
        </div>
        <div className="form-row mb-4">
          <div className="form-group m-0">
            <label className="form-label">Semester</label>
            <select
              className="form-input"
              value={subjectSemester}
              onChange={(event) => setSubjectSemester(event.target.value)}
            >
              <option value="">Select semester</option>
              {Array.from({ length: 8 }).map((_, idx) => (
                <option key={idx + 1}>{idx + 1}</option>
              ))}
            </select>
          </div>
          <div className="form-group m-0">
            <label className="form-label">Scheme Year</label>
            <select
              className="form-input"
              value={subjectSchemeYear}
              onChange={(event) => setSubjectSchemeYear(event.target.value)}
            >
              <option value="">Select scheme</option>
              {batches.map((batch) => (
                <option key={batch.id} value={batch.scheme_year}>
                  {batch.scheme_year}
                </option>
              ))}
            </select>
          </div>
          <div className="form-group m-0 flex items-end">
            <button
              className="btn btn-primary w-full"
              onClick={loadUncredited}
              disabled={!isAuthed || subjectsLoading}
            >
              {subjectsLoading ? "Loading..." : "Load Subjects"}
            </button>
          </div>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Code</th>
                <th>Name</th>
                <th>Semester</th>
                <th>Scheme</th>
                <th>Credits</th>
              </tr>
            </thead>
            <tbody>
              {uncreditedSubjects.length ? (
                uncreditedSubjects.map((subject) => (
                  <tr key={subject.id}>
                    <td className="text-accent2">{subject.subject_code}</td>
                    <td>{subject.subject_name}</td>
                    <td>{subject.semester}</td>
                    <td>{subjectSchemeYear || "—"}</td>
                    <td>
                      <input
                        className="form-input w-20 px-2.5 py-1"
                        type="number"
                        placeholder="—"
                        value={subjectCredits[subject.id] || ""}
                        onChange={(event) =>
                          setSubjectCredits((prev) => ({
                            ...prev,
                            [subject.id]: event.target.value,
                          }))
                        }
                      />
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="5" className="text-muted">
                    {isAuthed
                      ? "Load a semester and scheme to see uncredited subjects."
                      : "Sign in to manage subject credits."}
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
        <div className="mt-4">
          <button
            className="btn btn-primary"
            onClick={handleSaveCredits}
            disabled={!isAuthed}
          >
            Save Credits
          </button>
        </div>
      </div>
    </section>
  );
}
