"use client";

import { useCallback, useEffect, useState } from "react";
import { Answers } from "@/components/Answers";
import { Grading } from "@/components/Grading";
import { AnswerBox, Question } from "@/components/Question";
import { headline, ReportView } from "@/components/ReportView";
import { Start } from "@/components/Start";
import { Topics } from "@/components/Topics";
import {
  continueInterview, getInterview, sendAnswer, startInterview,
  type Grades, type Interview, type Live, type Report,
} from "@/lib/api";

const SAVED = "interview-id"; // the browser remembers only the id. Everything else is in our database

export default function Page() {
  const [interview, setInterview] = useState<Interview | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [draft, setDraft] = useState("");
  // What we already know while the graph works
  const [grades, setGrades] = useState<Grades>({});
  const [report, setReport] = useState<Report | null>(null);
  const [searches, setSearches] = useState<string[]>([]);

  const load = useCallback(async (id: string) => {
    try {
      setInterview(await getInterview(id));
      setError("");
    } catch (problem) {
      // Forget the id only when the interview is really gone, not when the server is off
      if ((problem as { status?: number }).status === 404) localStorage.removeItem(SAVED);
      else setError((problem as Error).message);
    }
    setLoading(false);
  }, []);

  useEffect(() => {
    const id = localStorage.getItem(SAVED);
    if (id) load(id);
    else setLoading(false);
  }, [load]);

  // You closed the page while it was grading, and came back: look again until it is done
  const workingAlone = interview?.status === "working" && !busy;
  useEffect(() => {
    if (!workingAlone) return;
    const timer = setInterval(() => load(interview!.id), 1000);
    return () => clearInterval(timer);
  }, [workingAlone, interview, load]);

  function onLive(live: Live) {
    if (live.type === "search") return setSearches((before) => [...before, live.query]);
    if (live.changes.grades) setGrades((before) => ({ ...before, ...live.changes.grades }));
    const graded = live.changes.history; // only the newest answer
    if (graded) setInterview((before) => before && { ...before, history: [...before.history, ...graded] });
    if (live.changes.report) setReport(live.changes.report);
  }

  async function run(action: () => Promise<Interview>) {
    if (busy) return;
    setBusy(true);
    setError("");
    setGrades({});
    setSearches([]);
    try {
      const next = await action();
      localStorage.setItem(SAVED, next.id);
      setInterview(next);
      setDraft("");
      setError(next.problem ?? "");
    } catch (problem) {
      setError((problem as Error).message); // your text stays in the box
    } finally {
      setBusy(false);
    }
  }

  function startAgain() {
    localStorage.removeItem(SAVED);
    setInterview(null);
    setReport(null);
    setError("");
  }

  const shownReport = interview?.report ?? report;
  const working = busy || interview?.status === "working";

  const serverIsOff = error !== "" && typeof window !== "undefined" && localStorage.getItem(SAVED) !== null;

  return (
    <main>
      {/* The stage: what you look at. Below it is what you do */}
      <div className="stage" data-full={!interview}>
        <header>
          <p>Interview Coach</p>
          {interview && !working && <button className="quiet" onClick={startAgain}>New interview</button>}
        </header>
        {error && <p className="error" role="alert">{error}</p>}

        {!interview && serverIsOff && <button onClick={() => location.reload()}>Try again</button>}
        {!interview && !loading && !serverIsOff && (
          <Start busy={busy} onStart={(topics) => run(() => startInterview(topics, onLive))} onError={setError} />
        )}
        {interview && shownReport && <h1>{headline(shownReport.weak_topics)}</h1>}
        {interview && !shownReport && (
          <>
            <Topics interview={interview} />
            <Question interview={interview} />
          </>
        )}
      </div>

      {interview && (
        <div className="below" data-answers={interview.history.length > 0}>
          <div>
            {shownReport && (
              <ReportView report={shownReport} good={interview.good_score} material={interview.material}
                searches={searches} working={working} />
            )}
            {!shownReport && interview.status !== "stopped" && (
              <AnswerBox draft={draft} setDraft={setDraft} busy={working}
                onSend={() => run(() => sendAnswer(interview.id, draft, onLive))} />
            )}
            {!shownReport && working && <Grading grades={grades} good={interview.good_score} />}
            {interview.status === "stopped" && !busy && (
              <button onClick={() => run(() => continueInterview(interview.id, onLive))}>Continue</button>
            )}
          </div>
          <Answers history={interview.history} good={interview.good_score} />
        </div>
      )}
    </main>
  );
}
