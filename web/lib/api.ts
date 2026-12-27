// Every call to our Python API, and the shapes it sends back (see app/api.py).

export const ASPECTS = ["correctness", "clarity", "depth"] as const;
export type Aspect = (typeof ASPECTS)[number];
export type Grade = { score: number; reason: string; tip: string };
export type Grades = Partial<Record<Aspect, Grade>>;

export type Turn = {
  topic: string;
  question: string;
  answer: string;
  score: number;
  tip: string;
  grades: Record<Aspect, Grade>;
};
export type Report = { scores: Record<string, number>; weak_topics: string[] };

export type Interview = {
  id: string;
  // waiting = for your answer. stopped = something failed, it can continue
  status: "waiting" | "working" | "stopped" | "done";
  topic: string;
  topics_left: string[];
  question: string;
  follow_ups: number;
  history: Turn[];
  report: Report | null;
  material: { topic: string; title: string; url: string; why: string }[] | null;
  good_score: number;
  problem?: string | null;
};

// What the graph sends while it works. We use only the parts that the page shows
export type Live =
  | { type: "step"; node: string; changes: { grades?: Grades; history?: Turn[]; report?: Report } }
  | { type: "search"; query: string };

const OFFLINE = "The server did not answer. Is the Python API running?";

async function send(path: string, body?: object) {
  const response = await fetch(`/api${path}`, {
    method: body ? "POST" : "GET",
    headers: { "Content-Type": "application/json" },
    body: body && JSON.stringify(body),
  }).catch(() => null);
  if (response?.ok) return response;
  const detail = (await response?.json().catch(() => null))?.detail;
  throw Object.assign(new Error(typeof detail === "string" ? detail : OFFLINE), { status: response?.status });
}

/** Run a part of the interview. Calls onLive for every step, and returns the interview at the end. */
async function run(path: string, body: object, onLive: (live: Live) => void): Promise<Interview> {
  const response = await send(path, body);
  const reader = response.body!.pipeThrough(new TextDecoderStream()).getReader();
  let rest = ""; // a piece can stop in the middle of a line, so we keep the unfinished part
  while (true) {
    const { done, value } = await reader.read();
    if (done) throw new Error("The connection stopped. Your interview is saved: reload the page.");
    const lines = (rest + value).split("\n");
    rest = lines.pop() ?? "";
    for (const line of lines) {
      const data = JSON.parse(line);
      if (data.type === "interview") return data;
      onLive(data);
    }
  }
}

export const getTopics = async (): Promise<string[]> => (await send("/topics")).json();
export const getInterview = async (id: string): Promise<Interview> => (await send(`/interviews/${id}`)).json();
export const startInterview = (topics: string[], onLive: (live: Live) => void) => run("/interviews", { topics }, onLive);
export const sendAnswer = (id: string, answer: string, onLive: (live: Live) => void) =>
  run(`/interviews/${id}/answer`, { answer }, onLive);
export const continueInterview = (id: string, onLive: (live: Live) => void) =>
  run(`/interviews/${id}/continue`, {}, onLive);
