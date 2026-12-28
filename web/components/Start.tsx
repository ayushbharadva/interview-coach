"use client";

import { useEffect, useState } from "react";
import { getTopics } from "@/lib/api";
import { Judges } from "./Grading";

type Props = { busy: boolean; onStart: (topics: string[]) => void; onError: (text: string) => void };

export function Start({ busy, onStart, onError }: Props) {
  const [topics, setTopics] = useState<string[]>([]);
  const [chosen, setChosen] = useState<string[]>([]);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    getTopics().then(setTopics).catch((problem) => {
      setFailed(true);
      onError(problem.message);
    });
  }, [onError]);

  const toggle = (topic: string) =>
    setChosen((before) => (before.includes(topic) ? before.filter((one) => one !== topic) : [...before, topic]));

  if (failed) return <button onClick={() => location.reload()}>Try again</button>;

  return (
    <form className="start" onSubmit={(event) => { event.preventDefault(); onStart(chosen); }}>
      <h1>What do you want to practise?</h1>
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
      <p>
        You get one question for each topic, and three judges score your answer from 1 to 5. After a weak answer they ask
        again, up to two times. You can stop and continue later.
      </p>
      <Judges grades={{}} good={0} />
    </form>
  );
}
