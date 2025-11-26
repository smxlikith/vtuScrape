import { useEffect, useMemo, useState } from "react";
import { useLocation } from "react-router-dom";
import { api } from "../api/client";
import { StatusBanner } from "../components/StatusBanner";
import { useApp } from "../context/AppContext";

export function ScrapePage() {
  const { token, isAuthed } = useApp();
  const location = useLocation();
  const mode = useMemo(() => {
    const params = new URLSearchParams(location.search);
    return params.get("mode") || "single";
  }, [location.search]);

  const [activeTab, setActiveTab] = useState(mode);
  const [singleScrape, setSingleScrape] = useState({
    usn: "",
    branch: "",
    batch: "",
    semester: "",
    result_link: "",
    scheme: "",
  });
  const [singleStatus, setSingleStatus] = useState(null);
  const [singleLoading, setSingleLoading] = useState(false);

  const [batchScrape, setBatchScrape] = useState({
    start_usn: "",
    end_usn: "",
    lateral_start_usn: "",
    lateral_end_usn: "",
    scheme: "",
    semester: "",
    branch: "",
    result_link: "",
  });
  const [batchTask, setBatchTask] = useState(null);
  const [batchStatus, setBatchStatus] = useState(null);
  const [batchLoading, setBatchLoading] = useState(false);

  useEffect(() => setActiveTab(mode), [mode]);

  const handleSingleScrape = async () => {
    if (!token) return;
    setSingleLoading(true);
    setSingleStatus(null);
    try {
      const payload = {
        ...singleScrape,
        branch: singleScrape.branch.toUpperCase(),
        batch: Number(singleScrape.batch),
        semester: Number(singleScrape.semester),
        scheme: Number(singleScrape.scheme),
      };
      await api.scrapeStudent(token, payload);
      setSingleStatus({
        type: "success",
        message: "Result scraped successfully.",
      });
    } catch (err) {
      setSingleStatus({ type: "error", message: err.message });
    } finally {
      setSingleLoading(false);
    }
  };

  const handleBatchScrape = async () => {
    if (!token) return;
    setBatchLoading(true);
    setBatchStatus(null);
    try {
      const payload = {
        ...batchScrape,
        branch: batchScrape.branch.toUpperCase(),
        scheme: Number(batchScrape.scheme),
        semester: Number(batchScrape.semester),
      };
      const data = await api.scrapeBatch(token, payload);
      setBatchTask({
        task_id: data.task_id,
        status: "pending",
        progress: 0,
        total: 0,
      });
      setBatchStatus({ type: "success", message: "Batch scrape started." });
    } catch (err) {
      setBatchStatus({ type: "error", message: err.message });
    } finally {
      setBatchLoading(false);
    }
  };

  useEffect(() => {
    if (!token || !batchTask?.task_id) return undefined;
    if (["done", "failed"].includes(batchTask.status)) return undefined;

    const interval = setInterval(async () => {
      try {
        const data = await api.scrapeStatus(token, batchTask.task_id);
        setBatchTask(data);
        if (["done", "failed"].includes(data.status)) {
          clearInterval(interval);
        }
      } catch (err) {
        setBatchStatus({ type: "error", message: err.message });
        clearInterval(interval);
      }
    }, 3000);

    return () => clearInterval(interval);
  }, [token, batchTask?.task_id, batchTask?.status]);

  return (
    <section className="animate-fadeIn">
      <div className="page-header">
        <div className="text-[10px] tracking-[0.2em] text-accent uppercase mb-2">
          Scrape
        </div>
        <h2 className="font-display text-[28px] font-extrabold text-text leading-tight">
          Scrape Results
        </h2>
        <p className="text-[12px] text-muted mt-2 leading-relaxed">
          Fetch results from the VTU results portal for individual students or
          entire batches.
        </p>
      </div>

      {!isAuthed && (
        <StatusBanner type="error">
          Sign in to start scraping results.
        </StatusBanner>
      )}

      <div className="tabs">
        <button
          className={`tab ${activeTab === "single" ? "active" : ""}`}
          onClick={() => setActiveTab("single")}
        >
          Single Student
        </button>
        <button
          className={`tab ${activeTab === "batch" ? "active" : ""}`}
          onClick={() => setActiveTab("batch")}
        >
          Batch Scrape
        </button>
      </div>

      {activeTab === "single" && (
        <div className="card">
          <div className="card-title">Student Details</div>
          {singleStatus && (
            <StatusBanner type={singleStatus.type}>
              {singleStatus.message}
            </StatusBanner>
          )}
          <div className="form-row">
            <div className="form-group">
              <label className="form-label">USN</label>
              <input
                className="form-input"
                type="text"
                placeholder="1MV22IS001"
                value={singleScrape.usn}
                onChange={(event) =>
                  setSingleScrape((prev) => ({
                    ...prev,
                    usn: event.target.value,
                  }))
                }
              />
            </div>
            <div className="form-group">
              <label className="form-label">Branch</label>
              <input
                className="form-input"
                type="text"
                placeholder="IS"
                value={singleScrape.branch}
                onChange={(event) =>
                  setSingleScrape((prev) => ({
                    ...prev,
                    branch: event.target.value,
                  }))
                }
              />
            </div>
          </div>
          <div className="form-row">
            <div className="form-group">
              <label className="form-label">Batch Year</label>
              <input
                className="form-input"
                type="number"
                placeholder="2022"
                value={singleScrape.batch}
                onChange={(event) =>
                  setSingleScrape((prev) => ({
                    ...prev,
                    batch: event.target.value,
                  }))
                }
              />
            </div>
            <div className="form-group">
              <label className="form-label">Semester</label>
              <select
                className="form-input"
                value={singleScrape.semester}
                onChange={(event) =>
                  setSingleScrape((prev) => ({
                    ...prev,
                    semester: event.target.value,
                  }))
                }
              >
                <option value="">Select semester</option>
                {Array.from({ length: 8 }).map((_, idx) => (
                  <option key={idx + 1}>{idx + 1}</option>
                ))}
              </select>
            </div>
          </div>
          <div className="form-row">
            <div className="form-group">
              <label className="form-label">Scheme Year</label>
              <input
                className="form-input"
                type="number"
                placeholder="2022"
                value={singleScrape.scheme}
                onChange={(event) =>
                  setSingleScrape((prev) => ({
                    ...prev,
                    scheme: event.target.value,
                  }))
                }
              />
            </div>
          </div>
          <div className="form-group">
            <label className="form-label">Result Link</label>
            <input
              className="form-input"
              type="text"
              placeholder="https://results.vtu.ac.in/JJEcbcs25/index.php"
              value={singleScrape.result_link}
              onChange={(event) =>
                setSingleScrape((prev) => ({
                  ...prev,
                  result_link: event.target.value,
                }))
              }
            />
          </div>
          <button
            className="btn btn-primary"
            onClick={handleSingleScrape}
            disabled={!isAuthed || singleLoading}
          >
            {singleLoading ? "Fetching..." : "Fetch Result"}
          </button>
        </div>
      )}

      {activeTab === "batch" && (
        <>
          <div className="alert alert-warn">
            <span className="alert-icon">⚠</span>
            <span>
              Batch scraping may take several minutes. You can navigate away and
              check the status later.
            </span>
          </div>
          {batchStatus && (
            <StatusBanner type={batchStatus.type}>
              {batchStatus.message}
            </StatusBanner>
          )}
          <div className="card">
            <div className="card-title">
              Batch Configuration
              <span className="badge">Async</span>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label className="form-label">Start USN</label>
                <input
                  className="form-input"
                  type="text"
                  placeholder="1MV22IS001"
                  value={batchScrape.start_usn}
                  onChange={(event) =>
                    setBatchScrape((prev) => ({
                      ...prev,
                      start_usn: event.target.value,
                    }))
                  }
                />
              </div>
              <div className="form-group">
                <label className="form-label">End USN</label>
                <input
                  className="form-input"
                  type="text"
                  placeholder="1MV22IS060"
                  value={batchScrape.end_usn}
                  onChange={(event) =>
                    setBatchScrape((prev) => ({
                      ...prev,
                      end_usn: event.target.value,
                    }))
                  }
                />
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label className="form-label">Lateral Start USN</label>
                <input
                  className="form-input"
                  type="text"
                  placeholder="1MV22IS401"
                  value={batchScrape.lateral_start_usn}
                  onChange={(event) =>
                    setBatchScrape((prev) => ({
                      ...prev,
                      lateral_start_usn: event.target.value,
                    }))
                  }
                />
              </div>
              <div className="form-group">
                <label className="form-label">Lateral End USN</label>
                <input
                  className="form-input"
                  type="text"
                  placeholder="1MV22IS430"
                  value={batchScrape.lateral_end_usn}
                  onChange={(event) =>
                    setBatchScrape((prev) => ({
                      ...prev,
                      lateral_end_usn: event.target.value,
                    }))
                  }
                />
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label className="form-label">Branch</label>
                <input
                  className="form-input"
                  type="text"
                  placeholder="IS"
                  value={batchScrape.branch}
                  onChange={(event) =>
                    setBatchScrape((prev) => ({
                      ...prev,
                      branch: event.target.value,
                    }))
                  }
                />
              </div>
              <div className="form-group">
                <label className="form-label">Scheme Year</label>
                <input
                  className="form-input"
                  type="number"
                  placeholder="2022"
                  value={batchScrape.scheme}
                  onChange={(event) =>
                    setBatchScrape((prev) => ({
                      ...prev,
                      scheme: event.target.value,
                    }))
                  }
                />
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label className="form-label">Semester</label>
                <select
                  className="form-input"
                  value={batchScrape.semester}
                  onChange={(event) =>
                    setBatchScrape((prev) => ({
                      ...prev,
                      semester: event.target.value,
                    }))
                  }
                >
                  <option value="">Select semester</option>
                  {Array.from({ length: 8 }).map((_, idx) => (
                    <option key={idx + 1}>{idx + 1}</option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label className="form-label">Result Link</label>
                <input
                  className="form-input"
                  type="text"
                  placeholder="https://results.vtu.ac.in/JJEcbcs25/index.php"
                  value={batchScrape.result_link}
                  onChange={(event) =>
                    setBatchScrape((prev) => ({
                      ...prev,
                      result_link: event.target.value,
                    }))
                  }
                />
              </div>
            </div>
            <button
              className="btn btn-primary"
              onClick={handleBatchScrape}
              disabled={!isAuthed || batchLoading}
            >
              {batchLoading ? "Starting..." : "Start Batch Scrape"}
            </button>
          </div>

          {batchTask && (
            <div className="scrape-status">
              <div className="scrape-status-header">
                <div className="scrape-status-title">Scrape Progress</div>
                <div className="running-indicator">
                  {batchTask.status === "running" && (
                    <>
                      <span className="spinner" />
                      <span>Running</span>
                    </>
                  )}
                  {batchTask.status === "done" && (
                    <span className="text-accent2">✓ Complete</span>
                  )}
                  {batchTask.status === "failed" && (
                    <span className="text-danger">Failed</span>
                  )}
                </div>
              </div>
              <div className="text-[11px] text-muted mb-3">
                Task ID: <span className="text-text">{batchTask.task_id}</span>
              </div>
              <div className="progress-wrap">
                <div
                  className="progress-bar"
                  style={{
                    width: `${batchTask.total ? Math.round((batchTask.progress / batchTask.total) * 100) : 0}%`,
                  }}
                />
              </div>
              <div className="progress-info">
                <span>
                  {batchTask.progress || 0} / {batchTask.total || 0} students
                </span>
                <span>
                  {batchTask.total
                    ? Math.round((batchTask.progress / batchTask.total) * 100)
                    : 0}
                  %
                </span>
              </div>
              {batchTask.error && (
                <div className="text-[11px] text-danger mt-3">
                  {batchTask.error}
                </div>
              )}
            </div>
          )}
        </>
      )}
    </section>
  );
}
