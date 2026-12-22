import { useState } from "react";
import { Plus, X } from "lucide-react";
import type { MatchState } from "../hooks/useMatch";
import type { Skills, Report } from "../types/match";

const groups: Record<keyof Skills, string> = {
  candidate_skills: "Your skills",
  required_skills: "Required skills",
  preferred_skills: "Preferred skills",
};
function EditGroup({
  field,
  report,
  model,
}: {
  field: keyof Skills;
  report: Report;
  model: MatchState;
}) {
  const [input, setInput] = useState("");
  const values = report[field];
  const label = groups[field];
  function add() {
    const skill = input.trim();
    if (!skill) return;
    const changes: Partial<Skills> = { [field]: [...values, skill] };
    if (field !== "candidate_skills") {
      const other =
        field === "required_skills" ? "preferred_skills" : "required_skills";
      if (report[other].includes(skill.toLowerCase()))
        changes[other] = report[other].filter((s) => s !== skill.toLowerCase());
    }
    void model.update(changes);
    setInput("");
  }
  return (
    <section className="edit-row">
      <h4>{label}</h4>
      <div className="chips">
        {values.map((id) => (
          <button
            key={id}
            className="chip"
            aria-label={"Remove " + report.display_names[id] + " from " + label}
            onClick={() =>
              model.update({ [field]: values.filter((s) => s !== id) })
            }
          >
            {report.display_names[id]}
            <X />
          </button>
        ))}
        {!values.length && <span className="muted">None listed</span>}
      </div>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          add();
        }}
      >
        <input
          aria-label={"Add to " + label}
          list="skills"
          maxLength={80}
          placeholder="Add a skill"
          value={input}
          onChange={(e) => setInput(e.target.value)}
        />
        <button className="small" disabled={!input.trim()}>
          <Plus />
          Add
        </button>
      </form>
    </section>
  );
}

export default function SkillEditor({
  model,
  report,
}: {
  model: MatchState;
  report: Report;
}) {
  return (
    <fieldset disabled={!!model.busy}>
      <legend className="sr-only">Skill corrections</legend>
      <p>
        Remove a chip or type a new skill. Changes recalculate the report
        immediately. Preferred skills are excluded from coverage.
      </p>
      <datalist id="skills">
        {Object.values(report.display_names).map((name) => (
          <option value={name} key={name} />
        ))}
      </datalist>
      {(Object.keys(groups) as (keyof Skills)[]).map((k) => (
        <EditGroup key={k} field={k} report={report} model={model} />
      ))}
      {model.hasEdits && (
        <button className="small" onClick={() => model.reset()}>
          Reset to detected skills
        </button>
      )}
    </fieldset>
  );
}
