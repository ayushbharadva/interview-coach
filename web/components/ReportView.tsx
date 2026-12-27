import type { Interview, Report } from "@/lib/api";
import { Score } from "./Score";

type Props = {
  report: Report;
  good: number;
  material: Interview["material"];
  searches: string[]; // what the agent searches for now
  working: boolean;
};

export function ReportView({ report, good, material, searches, working }: Props) {
  const weak = report.weak_topics;
  return (
    <section className="report">
      <h1>{weak.length ? `Practise more: ${weak.join(", ")}` : "Every topic was strong"}</h1>
      <ul className="topics">
        {Object.entries(report.scores).map(([topic, score]) => (
          <li key={topic}><span>{topic}</span><Score value={score} good={good} /></li>
        ))}
      </ul>
      <p className="dim">The average of all your answers. From {good} on, a topic is strong.</p>

      {weak.length > 0 && (working || material) && (
        <section aria-live="polite">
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
                <p className="dim">{page.topic}, {new URL(page.url).hostname}</p>
              </li>
            ))}
          </ul>
        </section>
      )}
    </section>
  );
}
