export type Texts = { resume_text: string; job_text: string };
export type Skills = {
  candidate_skills: string[];
  required_skills: string[];
  preferred_skills: string[];
};
export type Input = Texts & Partial<Skills>;
export type Labels = Record<string, string>;
export interface Project {
  id: string;
  title: string;
  skills: string[];
  why: string;
  difficulty: string;
  hours: number;
  prerequisites: string[];
  steps: string[];
  check: string;
  question: string;
  evidence: string[];
  kind: "project" | "stretch" | "unavailable";
}
export interface Report extends Skills {
  detected: Skills;
  evidence: { resume: Labels; job: Labels };
  display_names: Labels;
  matched: string[];
  missing: string[];
  coverage_percent: number | null;
  draft: boolean;
  warnings: string[];
  recommendations: Project[];
}
export type Library = { projects: Project[]; display_names: Labels };
