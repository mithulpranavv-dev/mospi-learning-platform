import React, { useState } from "react";
import { createQuiz } from "./api.js";

export default function Quiz() {
  const [file, setFile] = useState(null);
  const [text, setText] = useState("");
  const [count, setCount] = useState(5);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [quiz, setQuiz] = useState(null);
  const [picked, setPicked] = useState({});
  const [done, setDone] = useState(false);

  const build = async () => {
    setBusy(true);
    setError("");
    setQuiz(null);
    setPicked({});
    setDone(false);
    try {
      setQuiz(await createQuiz({ file, text, count }));
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  };

  const score = quiz ? quiz.questions.filter((q, i) => picked[i] === q.answer).length : 0;

  return (
    <section className="card">
      <h2>Quiz from your study material</h2>
      <label className="field">
        <span>Upload a PDF or text file</span>
        <input type="file" accept=".pdf,.txt,.md" onChange={(e) => setFile(e.target.files[0] || null)} />
      </label>
      <label className="field">
        <span>Or paste text</span>
        <textarea rows="6" value={text} onChange={(e) => setText(e.target.value)} />
      </label>
      <label className="field inline">
        <span>Questions</span>
        <input type="number" min="1" max="15" value={count} onChange={(e) => setCount(Number(e.target.value))} />
      </label>
      {error && <p className="error">{error}</p>}
      <button className="primary" onClick={build} disabled={busy || (!file && !text.trim())}>
        {busy ? "Generating" : "Generate quiz"}
      </button>

      {quiz && (
        <div className="quiz">
          <p className="muted">
            {quiz.source === "llm" ? "Written by the language model" : "Built with the offline fallback"}
          </p>
          {quiz.questions.map((q, i) => (
            <fieldset key={i} className="question">
              <legend>
                {i + 1}. {q.question}
              </legend>
              {q.options.map((opt, j) => {
                const chosen = picked[i] === j;
                let state = "";
                if (done && j === q.answer) state = "right";
                else if (done && chosen) state = "wrong";
                return (
                  <label key={j} className={`option ${state}`}>
                    <input
                      type="radio"
                      name={`q${i}`}
                      disabled={done}
                      checked={chosen}
                      onChange={() => setPicked({ ...picked, [i]: j })}
                    />
                    {opt}
                  </label>
                );
              })}
              {done && q.explanation && <small className="muted">{q.explanation}</small>}
            </fieldset>
          ))}
          {!done ? (
            <button className="primary" onClick={() => setDone(true)}>
              Check answers
            </button>
          ) : (
            <p className="score">
              You scored {score} out of {quiz.questions.length}
            </p>
          )}
        </div>
      )}
    </section>
  );
}
