type Props = { score?: number; good: number; size?: "large" | "small" };

/** A card like the judges hold up in a competition. Without a score, it still shows its back. */
export function ScoreCard({ score, good, size = "large" }: Props) {
  const known = score !== undefined;
  return (
    <span className={`card ${size}`} data-up={known} data-good={known && score >= good} data-decimal={known && score % 1 !== 0}>
      {score ?? ""}
      <span className="hidden">{score === undefined ? "No score yet: " : " of 5: "}</span>
    </span>
  );
}
