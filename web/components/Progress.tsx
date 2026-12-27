import type { Interview } from "@/lib/api";

export function Progress({ interview }: { interview: Interview }) {
  const finished = new Set(interview.history.map((turn) => turn.topic).filter((topic) => topic !== interview.topic)).size;
  const all = finished + 1 + interview.topics_left.length;
  return (
    <div className="progress">
      <label htmlFor="progress">Topic {finished + 1} of {all}: <strong>{interview.topic}</strong></label>
      <progress id="progress" value={finished} max={all} />
    </div>
  );
}
