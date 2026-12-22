import {
  Check,
  ChevronDown,
  FileSearch,
  Plus,
  SlidersHorizontal,
  CircleCheck,
  CircleDashed,
} from "lucide-react";
import { useEffect, useRef } from "react";
import type { MatchState } from "../hooks/useMatch";
import Projects from "../components/Projects";
import SkillEditor from "../components/SkillEditor";
import type { Report } from "../types/match";

export default function MatchReport({
  model,
  report,
}: {
  model: MatchState;
  report: Report;
}) {
  const heading = useRef<HTMLHeadingElement>(null);
  const {
    matched,
    missing,
    coverage_percent: coverage,
    display_names: names,
    recommendations,
    preferred_skills: preferred,
  } = report;
  const projects = recommendations.filter((p) => p.kind === "project");
  const totalHours = projects.reduce((sum, p) => sum + p.hours, 0);
  useEffect(() => {
    if (model.focusResult) {
      heading.current?.focus({ preventScroll: true });
      heading.current?.scrollIntoView({ block: "start" });
      model.focusDone();
    }
  }, [model]);
  return (
    <section
      className="report"
      aria-busy={!!model.busy}
      aria-label="Match report"
    >
      <div className="row">
        <h2 tabIndex={-1} ref={heading}>
          Match report
        </h2>
        <button
          className="small"
          onClick={() => window.scrollTo({ top: 0, behavior: "instant" })}
        >
          Back to inputs ↑
        </button>
      </div>
      <div className="panel results">
        <div className="overview">
          <div role="status" className="coverage">
            <div
              className="gauge"
              style={{
                background:
                  "conic-gradient(var(--gold) " +
                  (coverage ?? 0) +
                  "%,var(--line) 0)",
              }}
            >
              <strong>{coverage === null ? "—" : coverage + "%"}</strong>
            </div>
            <div>
              <h3>Requirement coverage</h3>
              <p>
                {matched.length} of {report.required_skills.length} required
                skills
              </p>
            </div>
          </div>
          <div className="outcomes">
            <section>
              <h3>
                <CircleCheck />
                Skills found in your résumé
              </h3>
              <div className="chips">
                {matched.map((id) => (
                  <span className="chip yes" key={id}>
                    <Check />
                    {names[id]}
                  </span>
                ))}
                {!matched.length && (
                  <span className="muted">No matches yet</span>
                )}
              </div>
            </section>
            <section>
              <h3>
                <CircleDashed />
                Required skills not found
              </h3>
              <div className="chips">
                {missing.map((id) => (
                  <button
                    key={id}
                    className="chip gap"
                    aria-label={"Confirm " + names[id]}
                    title={"Confirm " + names[id] + " as your skill"}
                    disabled={!!model.busy}
                    onClick={() =>
                      model.update({
                        candidate_skills: [...report.candidate_skills, id],
                      })
                    }
                  >
                    {names[id]}
                    <Plus />
                  </button>
                ))}
                {!missing.length && (
                  <span className="muted">
                    {coverage === null
                      ? "No requirements to compare"
                      : "All listed requirements covered"}
                  </span>
                )}
              </div>
            </section>
            {missing.length > 0 && (
              <p>Already know a skill? Select it to confirm.</p>
            )}
          </div>
        </div>
        <p className="explain">
          Coverage includes your corrections. It measures overlap with listed
          requirements and cannot predict a hiring decision.
        </p>
        {preferred.length > 0 && (
          <p className="explain">
            <strong>Preferred skills outside coverage</strong> ·{" "}
            {preferred.map((s) => names[s]).join(", ")}
          </p>
        )}
        {report.draft && (
          <div className="notice row">
            <p>
              <strong>Draft requirements</strong> · We couldn't identify a
              required section. Review the list and confirm it.
            </p>
            <button
              disabled={!!model.busy}
              className="small"
              onClick={() =>
                model.update({ required_skills: report.required_skills })
              }
            >
              Confirm list
            </button>
          </div>
        )}
        {report.warnings.length > 0 && (
          <ul className="warnings">
            {report.warnings.map((w) => (
              <li key={w}>{w}</li>
            ))}
          </ul>
        )}
        <details className="drawer">
          <summary>
            <SlidersHorizontal />
            Edit skills
            <ChevronDown className="chevron" />
          </summary>
          <SkillEditor model={model} report={report} />
        </details>
        <details className="drawer">
          <summary>
            <FileSearch />
            View evidence
            <ChevronDown className="chevron" />
          </summary>
          <p>
            First mentions from your original texts. Manually added skills have
            no new evidence.
          </p>
          {(["resume", "job"] as const).map((source) => (
            <section className="quotes" key={source}>
              <h4>{source === "resume" ? "Your résumé" : "Job description"}</h4>
              {Object.keys(report.evidence[source]).length === 0 && (
                <p>No mentions found.</p>
              )}
              {Object.entries(report.evidence[source]).map(([skill, quote]) => (
                <p key={skill}>
                  <strong>{names[skill]}</strong> <q>{quote}</q>
                </p>
              ))}
            </section>
          ))}
        </details>
      </div>
      {recommendations.length > 0 && (
        <section aria-label="Project plan">
          <div className="row plan-head">
            <h2>
              {coverage === 100 ? "Stretch task" : "Recommended projects"}
            </h2>
            {projects.length > 0 && (
              <span>
                {projects.length} project{projects.length === 1 ? "" : "s"} ·{" "}
                {totalHours} hours
              </span>
            )}
          </div>
          <Projects items={recommendations} names={names} />
        </section>
      )}
    </section>
  );
}
