import {
  BriefcaseBusiness,
  Clipboard,
  FileText,
  LoaderCircle,
  Upload,
} from "lucide-react";
import type { MatchState } from "../hooks/useMatch";
import { useRef } from "react";

export default function Editor({
  kind,
  model,
}: {
  kind: "resume_text" | "job_text";
  model: MatchState;
}) {
  const resume = kind === "resume_text";
  const file = useRef<HTMLInputElement>(null);
  const invalid = model.invalid.includes(kind);
  const value = model.texts[kind];
  const busy = model.busy === (resume ? "upload" : "paste");
  return (
    <section
      className={
        "editor " + (resume ? "cv" : "job") + (invalid ? " invalid" : "")
      }
    >
      <div className="editor-head">
        <label htmlFor={kind}>
          <span className="label-icon">
            {resume ? <FileText /> : <BriefcaseBusiness />}
          </span>
          {resume ? "Your résumé" : "Job description"}
        </label>
        {resume && (
          <input
            type="file"
            hidden
            ref={file}
            accept=".txt,.pdf,.docx"
            aria-label="Choose résumé file"
            onChange={(e) => {
              const selected = e.target.files?.[0];
              if (selected) void model.upload(selected);
              e.target.value = "";
            }}
          />
        )}
        <button
          type="button"
          className="small"
          disabled={!!model.busy}
          onClick={() => (resume ? file.current?.click() : model.paste())}
          title={
            resume
              ? "PDF, DOCX or TXT · Up to 2 MB"
              : "Paste from your clipboard"
          }
        >
          {busy ? (
            <LoaderCircle className="spin" />
          ) : resume ? (
            <Upload />
          ) : (
            <Clipboard />
          )}
          {busy ? "Reading…" : resume ? "Upload file" : "Paste"}
        </button>
      </div>
      <div className="input-area">
        <textarea
          id={kind}
          spellCheck="false"
          autoComplete="off"
          aria-invalid={invalid}
          aria-describedby={kind + "-count" + (invalid ? " form-error" : "")}
          value={value}
          onChange={(e) => model.edit(kind, e.target.value)}
          placeholder={
            resume
              ? "Paste your résumé text here…"
              : "Paste the job description here…"
          }
        />
        <div className="editor-foot">
          <span>{resume && !value ? "PDF, DOCX or TXT · Max 2 MB" : ""}</span>
          <span
            id={kind + "-count"}
            className={value.length > 20000 ? "excess" : ""}
          >
            {value.length.toLocaleString("en-US")} / 20,000
          </span>
        </div>
      </div>
    </section>
  );
}
