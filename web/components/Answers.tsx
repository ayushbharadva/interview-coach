import { ASPECTS, type Turn } from "@/lib/api";
import { Score } from "./Score";

/** Your answers so far, the newest first and open. */
export function Answers({ history }: { history: Turn[] }) {
  if (!history.length) return null;
  return (
    <aside>
      <h2>Your answers</h2>
      {history.map((turn, index) => (
        <details key={index} open={index === history.length - 1}>
          <summary>
            <span>{turn.question}</span>
            <Score value={turn.score} />
          </summary>
          <p className="answer">{turn.answer}</p>
          <p className="tip"><strong>Tip:</strong> {turn.tip}</p>
          <dl>
            {ASPECTS.map((aspect) => (
              <div key={aspect}>
                <dt className="aspect">{aspect} {turn.grades[aspect].score}/5</dt>
                <dd>{turn.grades[aspect].reason}</dd>
              </div>
            ))}
          </dl>
        </details>
      )).reverse()}
    </aside>
  );
}
