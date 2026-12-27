import type { Interview } from "@/lib/api";

type Props = {
  interview: Interview;
  draft: string;
  setDraft: (text: string) => void;
  busy: boolean;
  onSend: () => void;
};

export function Question({ interview, draft, setDraft, busy, onSend }: Props) {
  const canSend = !busy && interview.status === "waiting" && draft.trim() !== "";
  return (
    <form className="question" onSubmit={(event) => { event.preventDefault(); if (canSend) onSend(); }}>
      {interview.follow_ups > 0 && <p className="tag">Follow-up {interview.follow_ups} of 2</p>}
      <h1 id="question" aria-live="polite">{interview.question}</h1>
      {interview.status !== "stopped" && (
        <>
          <textarea
            aria-labelledby="question"
            placeholder="Answer as you would say it, in one or two minutes"
            rows={7}
            maxLength={5000}
            value={draft}
            readOnly={busy}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && (event.metaKey || event.ctrlKey) && canSend) onSend();
            }}
          />
          {!busy && <button disabled={!canSend}>Send answer</button>}
        </>
      )}
    </form>
  );
}
