import React from "react";

export default function Results({ result }) {
  if (!result) {
    return (
      <section className="card">
        <p className="muted">Complete the assessment first to see your gaps and recommended courses.</p>
      </section>
    );
  }

  return (
    <>
      <section className="card">
        <h2>Competency gaps for {result.role}</h2>
        <ul className="gaps">
          {result.gaps.map((g) => (
            <li key={g.id}>
              <div className="gap-head">
                <strong>{g.name}</strong>
                <span className={g.gap > 0 ? "bad" : "good"}>
                  {g.gap > 0 ? `${g.gap} below target` : "on target"}
                </span>
              </div>
              <div className="bar">
                <div className="bar-target" style={{ width: `${(g.target / 5) * 100}%` }} />
                <div className="bar-current" style={{ width: `${(g.current / 5) * 100}%` }} />
              </div>
            </li>
          ))}
        </ul>
      </section>

      <section className="card">
        <h2>Recommended courses</h2>
        <p className="muted">
          Matched by meaning using {result.embeddings} embeddings. {result.plan.courses.length} courses,{" "}
          {result.plan.total_hours} hours in total.
        </p>
        {result.recommendations.length === 0 && <p>No gaps found. You meet every target for this role.</p>}
        {result.plan.courses.map((c) => (
          <article key={c.id} className="course">
            <div className="course-head">
              <h3>{c.title}</h3>
              <span className="pill">{Math.round(c.match * 100)}% match</span>
            </div>
            <p>{c.description}</p>
            <small>
              {c.hours} hours · covers {c.covers.join(", ")}
            </small>
          </article>
        ))}
      </section>
    </>
  );
}
