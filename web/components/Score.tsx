/** A score from 1 to 5, as a bar and as a number. */
export function Score({ value, good = 3.5 }: { value: number; good?: number }) {
  return (
    <span className="score" data-good={value >= good}>
      <span className="bar" aria-hidden="true"><span style={{ width: `${(value / 5) * 100}%` }} /></span>
      {value}/5
    </span>
  );
}
