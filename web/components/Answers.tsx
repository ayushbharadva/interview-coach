import { ASPECTS, type Turn } from "@/lib/api";
import { ScoreCard } from "./ScoreCard";

/** Your answers so far, the newest first and open. */
export function Answers({ history, good }: { history: Turn[]; good: number }) {
  if (!history.length) return null;
  return (
    <aside>
      <h2>Your answers</h2>
      {history.map((turn, index) => (
        <details key={index} open={index === history.length - 1}>
          <summary>
            <ScoreCard score={turn.score} good={good} size="small" />
            <span>{turn.question}</span>
          </summary>
          <p className="answer">{turn.answer}</p>
          <p className="tip"><strong>Next time:</strong> {turn.tip}</p>
          <dl>
            {ASPECTS.map((aspect) => (
              <div key={aspect}>
                <dt><span className="aspect">{aspect}</span> {turn.grades[aspect].score}</dt>
                <dd>{turn.grades[aspect].reason}</dd>
              </div>
            ))}
          </dl>
        </details>
      )).reverse()}
    </aside>
  );
}
