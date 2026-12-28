import { ASPECTS, type Grades } from "@/lib/api";
import { ScoreCard } from "./ScoreCard";

/** One card for each of the three graders. */
export function Judges({ grades, good }: { grades: Grades; good: number }) {
  return (
    <ul className="judges">
      {ASPECTS.map((aspect) => (
        <li key={aspect}>
          <ScoreCard score={grades[aspect]?.score} good={good} />
          <span className="aspect">{aspect}</span>
        </li>
      ))}
    </ul>
  );
}

/** The graders work at the same time. Each card turns over as soon as its grader is done. */
export function Grading({ grades, good }: { grades: Grades; good: number }) {
  const all = ASPECTS.every((aspect) => grades[aspect]);
  return (
    <section className="grading" aria-live="polite">
      <h2>{all ? "Deciding what comes next" : "Three judges are reading your answer"}</h2>
      <Judges grades={grades} good={good} />
    </section>
  );
}
