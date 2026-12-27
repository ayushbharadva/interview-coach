import { ASPECTS, type Grades } from "@/lib/api";
import { Score } from "./Score";

/** The three graders work at the same time. Each one appears as soon as it is done. */
export function Grading({ grades }: { grades: Grades }) {
  const all = ASPECTS.every((aspect) => grades[aspect]);
  return (
    <section className="grading" aria-live="polite">
      <h2>{all ? "Deciding what comes next" : "Grading your answer"}</h2>
      <ul>
        {ASPECTS.map((aspect) => {
          const grade = grades[aspect];
          return (
            <li key={aspect}>
              <span className="aspect">{aspect}</span>
              {grade ? <Score value={grade.score} /> : <span className="dim now">working</span>}
            </li>
          );
        })}
      </ul>
    </section>
  );
}
