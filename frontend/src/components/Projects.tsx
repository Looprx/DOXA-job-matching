import {
  ChevronDown,
  Clock3,
  ChartNoAxesColumn,
  ListChecks,
} from "lucide-react";
import type { Project, Labels } from "../types/match";

export default function Projects({
  items,
  names,
}: {
  items: Project[];
  names: Labels;
}) {
  return (
    <ol className="projects">
      {items.map((p, i) => (
        <li key={p.id}>
          <details className="panel">
            <summary>
              <span className="ordinal">{String(i + 1).padStart(2, "0")}</span>
              <span className="project-main">
                <span className="project-title">{p.title}</span>
                <span className="specs">
                  {p.kind === "stretch" && (
                    <span className="tag">Stretch task</span>
                  )}
                  {p.skills.map((s) => (
                    <span key={s} className="tag">
                      {names[s] ?? s}
                    </span>
                  ))}
                  {p.kind !== "unavailable" && (
                    <>
                      <span>
                        <ChartNoAxesColumn />
                        {p.difficulty}
                      </span>
                      <span>
                        <Clock3 />
                        {p.hours} {p.hours === 1 ? "hour" : "hours"}
                      </span>
                    </>
                  )}
                </span>
              </span>
              <ChevronDown className="chevron" />
            </summary>
            <div className="project-content">
              <p>{p.why}</p>
              {p.kind !== "unavailable" && (
                <>
                  <h4>Before you start</h4>
                  <p>{p.prerequisites.join(" · ") || "No prerequisites"}</p>
                  <h4>Steps</h4>
                  <ol>
                    {p.steps.map((s) => (
                      <li key={s}>{s}</li>
                    ))}
                  </ol>
                  <div className="notice">
                    <ListChecks />
                    <span>
                      <strong>Completion check</strong> {p.check}
                    </span>
                  </div>
                  <h4>Interview question</h4>
                  <p>{p.question}</p>
                  <h4>Evidence to publish</h4>
                  <ul>
                    {p.evidence.map((s) => (
                      <li key={s}>{s}</li>
                    ))}
                  </ul>
                </>
              )}
            </div>
          </details>
        </li>
      ))}
    </ol>
  );
}
