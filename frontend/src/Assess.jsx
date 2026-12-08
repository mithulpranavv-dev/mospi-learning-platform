import React, { useEffect, useState } from "react";
import { assess, getCatalog } from "./api.js";

export default function Assess({ onResult }) {
  const [catalog, setCatalog] = useState(null);
  const [role, setRole] = useState("");
  const [scores, setScores] = useState({});
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    getCatalog()
      .then((data) => {
        setCatalog(data);
        setRole(data.roles[0].id);
      })
      .catch((e) => setError(e.message));
  }, []);

  if (error && !catalog) return <p className="error">{error}</p>;
  if (!catalog) return <p className="muted">Loading</p>;

  const current = catalog.roles.find((r) => r.id === role);
  const compIds = Object.keys(current.targets);

  const submit = async () => {
    setBusy(true);
    setError("");
    try {
      const filled = {};
      compIds.forEach((id) => {
        filled[id] = scores[id] ?? 0;
      });
      const result = await assess(role, filled);
      onResult({ role: current.name, ...result });
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="card">
      <h2>Rate your current skills</h2>
      <label className="field">
        <span>Target role</span>
        <select value={role} onChange={(e) => setRole(e.target.value)}>
          {catalog.roles.map((r) => (
            <option key={r.id} value={r.id}>
              {r.name}
            </option>
          ))}
        </select>
      </label>
      <div className="sliders">
        {compIds.map((id) => {
          const comp = catalog.competencies.find((c) => c.id === id);
          const value = scores[id] ?? 0;
          return (
            <label key={id} className="slider">
              <div className="slider-head">
                <strong>{comp.name}</strong>
                <span>
                  {value} / 5 <em>target {current.targets[id]}</em>
                </span>
              </div>
              <small>{comp.description}</small>
              <input
                type="range"
                min="0"
                max="5"
                step="1"
                value={value}
                onChange={(e) => setScores({ ...scores, [id]: Number(e.target.value) })}
              />
            </label>
          );
        })}
      </div>
      {error && <p className="error">{error}</p>}
      <button className="primary" onClick={submit} disabled={busy}>
        {busy ? "Analysing" : "Find my gaps"}
      </button>
    </section>
  );
}
