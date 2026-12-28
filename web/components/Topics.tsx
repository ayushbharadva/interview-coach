import type { Interview } from "@/lib/api";

/** Where you are in the interview: done, now and next. */
export function Topics({ interview }: { interview: Interview }) {
  const done = new Set(interview.history.map((turn) => turn.topic).filter((topic) => topic !== interview.topic));
  return (
    <ol className="topics" aria-label="Topics">
      {[...done].map((topic) => <li key={topic} data-done="true">{topic}<span className="hidden"> (done)</span></li>)}
      <li aria-current="step">{interview.topic}</li>
      {interview.topics_left.map((topic) => <li key={topic}>{topic}</li>)}
    </ol>
  );
}
