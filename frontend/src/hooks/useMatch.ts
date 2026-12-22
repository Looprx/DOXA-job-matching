import { useState, useRef, useEffect } from "react";
import { compare, extract } from "../api/matches";
import type { Texts, Skills, Report } from "../types/match";

const empty = { resume_text: "", job_text: "" };
const sample = {
  resume_text: "Python, FastAPI, SQL",
  job_text: "Required: Python, SQL, Docker, Git",
};
type Changes = Partial<Skills>;
type Attempt =
  | { mode: "compare" | "update"; changes: Changes }
  | { mode: "upload"; file: File }
  | { mode: "paste" };
export function useMatch() {
  const [texts, setTexts] = useState<Texts>(empty);
  const [overrides, setOverrides] = useState<Changes>({});
  const [report, setReport] = useState<Report | null>(null);
  const [busy, setBusy] = useState<Attempt["mode"] | null>(null);
  const [error, setError] = useState("");
  const [retry, setRetry] = useState<Attempt | null>(null);
  const [invalid, setInvalid] = useState<(keyof Texts)[]>([]);
  const [sampleActive, setSample] = useState(false);
  const [focusResult, setFocusResult] = useState(false);
  const active = useRef<AbortController | null>(null);
  useEffect(() => () => active.current?.abort(), []);
  function cancel() {
    active.current?.abort();
    setBusy(null);
    setError("");
    setRetry(null);
    setInvalid([]);
  }
  function fill(data: Texts, isSample = false) {
    cancel();
    setTexts(data);
    setSample(isSample);
    setReport(null);
    setOverrides({});
    setFocusResult(false);
  }
  async function run(action: Attempt) {
    cancel();
    if (action.mode === "compare") {
      const bad = (Object.keys(texts) as (keyof Texts)[]).filter(
        (k) => !texts[k].trim() || texts[k].length > 20000,
      );
      if (bad.length) {
        setInvalid(bad);
        setError(
          bad.some((k) => texts[k].length > 20000)
            ? "Shorten each input to 20,000 characters or fewer."
            : "Add both your résumé and the job description, or try the sample.",
        );
        document.getElementById(bad[0])?.focus();
        return;
      }
    }
    const request = new AbortController();
    active.current = request;
    setBusy(action.mode);
    try {
      if (action.mode === "upload") {
        const resume_text = await extract(action.file, request.signal);
        if (!request.signal.aborted) fill({ ...texts, resume_text });
      } else if (action.mode === "paste") {
        const job_text = await navigator.clipboard.readText();
        if (!request.signal.aborted) {
          if (!job_text.trim()) throw Error("Empty clipboard");
          fill({ ...texts, job_text });
        }
      } else {
        const result = await compare(
          { ...texts, ...action.changes },
          request.signal,
        );
        if (request.signal.aborted) return;
        setReport(result);
        setOverrides(action.changes);
        setFocusResult(action.mode === "compare");
      }
    } catch (e) {
      if (request.signal.aborted) return;
      if (action.mode === "paste") {
        setError(
          "Clipboard unavailable or empty. Paste into the job description field with Ctrl+V or ⌘V.",
        );
        document.getElementById("job_text")?.focus();
      } else {
        setError((e as Error).message);
        setRetry(action);
      }
    } finally {
      if (!request.signal.aborted) setBusy(null);
    }
  }
  return {
    texts,
    report,
    error,
    invalid,
    busy,
    sampleActive,
    focusResult,
    retry: retry ? () => run(retry) : null,
    clear: () => fill(empty),
    sample: () => fill(sample, true),
    edit: (key: keyof Texts, value: string) => fill({ ...texts, [key]: value }),
    compare: () => run({ mode: "compare", changes: overrides }),
    upload: (file: File) => run({ mode: "upload", file }),
    paste: () => run({ mode: "paste" }),
    update: (changes: Changes) =>
      run({ mode: "update", changes: { ...overrides, ...changes } }),
    reset: () => run({ mode: "update", changes: {} }),
    hasEdits: Object.keys(overrides).length > 0,
    focusDone: () => setFocusResult(false),
  };
}
export type MatchState = ReturnType<typeof useMatch>;
