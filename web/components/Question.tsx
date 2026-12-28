import type { Interview } from "@/lib/api";

export function Question({ interview }: { interview: Interview }) {
  return (
    <div className="question">
      {interview.follow_ups > 0 && <p className="tag">Follow-up {interview.follow_ups} of 2</p>}
      <h1 id="question" aria-live="polite">{interview.question}</h1>
    </div>
  );
}

type BoxProps = { draft: string; setDraft: (text: string) => void; busy: boolean; onSend: () => void };

export function AnswerBox({ draft, setDraft, busy, onSend }: BoxProps) {
  const canSend = !busy && draft.trim() !== "";
  if (busy && !draft) return null; // you came back while it was grading: there is nothing to show
  return (
    <form className="box" onSubmit={(event) => { event.preventDefault(); if (canSend) onSend(); }}>
      <textarea
        aria-labelledby="question"
        placeholder="Answer as you would say it, in one or two minutes"
        rows={busy ? 3 : 7}
        maxLength={5000}
        value={draft}
        readOnly={busy}
        onChange={(event) => setDraft(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === "Enter" && (event.metaKey || event.ctrlKey) && canSend) onSend();
        }}
      />
      {!busy && <button disabled={!canSend}>Send answer</button>}
    </form>
  );
}
