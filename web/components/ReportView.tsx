import type { Interview, Report } from "@/lib/api";
import { ScoreCard } from "./ScoreCard";

type Props = {
  report: Report;
  good: number;
  material: Interview["material"];
  searches: string[]; // what the agent searches for now
  working: boolean;
};

export const headline = (weak: string[]) => (weak.length ? `Practise more: ${weak.join(", ")}` : "Every topic was strong");

export function ReportView({ report, good, material, searches, working }: Props) {
  return (
    <section className="report">
      <h2>Your result</h2>
      <ul className="results">
        {Object.entries(report.scores).map(([topic, score]) => (
          <li key={topic}>
            <ScoreCard score={score} good={good} />
            <span>{topic}</span>
          </li>
        ))}
      </ul>
      <p className="dim">The average of all your answers, out of 5. From {good} on, a topic is strong.</p>

      {report.weak_topics.length > 0 && (working || material) && (
        <section className="reading" aria-live="polite">
          <h2>What to read</h2>
          {!material && (
            <ul className="searches">
              {searches.map((query, index) => <li key={index}>Searched for “{query}”</li>)}
              <li className="now">Looking for good pages</li>
            </ul>
          )}
          {material?.length === 0 && <p>No good pages found.</p>}
          <ul className="material">
            {material?.map((page, index) => (
              <li key={index}>
                <a href={page.url} target="_blank" rel="noreferrer">{page.title}</a>
                <p>{page.why}</p>
                <p className="dim">For {page.topic}, from {new URL(page.url).hostname.replace(/^www\./, "")}</p>
              </li>
            ))}
          </ul>
        </section>
      )}
    </section>
  );
}
