"use client";

import { useEffect, useState } from "react";
import { getTopics } from "@/lib/api";

type Props = { busy: boolean; onStart: (topics: string[]) => void; onError: (text: string) => void };

export function Start({ busy, onStart, onError }: Props) {
  const [topics, setTopics] = useState<string[]>([]);
  const [chosen, setChosen] = useState<string[]>([]);

  useEffect(() => {
    getTopics().then(setTopics).catch((problem) => onError(problem.message));
  }, [onError]);

  const toggle = (topic: string) =>
    setChosen((before) => (before.includes(topic) ? before.filter((one) => one !== topic) : [...before, topic]));

  return (
    <form className="start" onSubmit={(event) => { event.preventDefault(); onStart(chosen); }}>
      <h1>What do you want to practise?</h1>
      <p className="dim">
        One question for each topic. A weak answer gets up to two follow-up questions. You can stop and continue later.
      </p>
      <fieldset>
        <legend className="hidden">Topics</legend>
        {topics.map((topic) => (
          <label key={topic}>
            <input type="checkbox" checked={chosen.includes(topic)} onChange={() => toggle(topic)} />
            {topic}
          </label>
        ))}
      </fieldset>
      <button disabled={busy || !chosen.length}>Start the interview</button>
    </form>
  );
}
