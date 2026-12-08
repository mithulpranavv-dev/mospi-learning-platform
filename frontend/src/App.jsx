import React, { useState } from "react";
import Assess from "./Assess.jsx";
import Results from "./Results.jsx";
import Quiz from "./Quiz.jsx";

const TABS = [
  { id: "assess", label: "Assess" },
  { id: "results", label: "Results" },
  { id: "quiz", label: "Quiz" }
];

export default function App() {
  const [tab, setTab] = useState("assess");
  const [result, setResult] = useState(null);

  const handleResult = (data) => {
    setResult(data);
    setTab("results");
  };

  return (
    <div className="app">
      <header>
        <h1>MoSPI Learning Platform</h1>
        <p className="muted">Find your competency gaps, get matched courses and practise with generated quizzes.</p>
        <nav>
          {TABS.map((t) => (
            <button key={t.id} className={tab === t.id ? "tab active" : "tab"} onClick={() => setTab(t.id)}>
              {t.label}
            </button>
          ))}
        </nav>
      </header>
      <main>
        {tab === "assess" && <Assess onResult={handleResult} />}
        {tab === "results" && <Results result={result} />}
        {tab === "quiz" && <Quiz />}
      </main>
    </div>
  );
}
