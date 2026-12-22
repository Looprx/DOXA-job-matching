import {
  act,
  cleanup,
  fireEvent,
  render,
  screen,
} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import App from "../src/App";
import type { Report } from "../src/types/match";

// Exercise the entire React flow. Replace only the HTTP transport and jsdom's
// missing scrolling methods. Playwright covers the sample against the real API.
const fetchMock = vi.fn<typeof fetch>();
const texts = { resume_text: "SQL", job_text: "Required: Git. Preferred: SQL" };
const detected = {
  candidate_skills: ["sql"],
  required_skills: ["git"],
  preferred_skills: ["sql"],
};
const report: Report = {
  ...detected,
  detected,
  matched: [],
  missing: ["git"],
  coverage_percent: 0,
  display_names: { sql: "SQL", git: "Git" },
  evidence: {
    resume: { sql: texts.resume_text },
    job: { git: texts.job_text },
  },
  draft: false,
  warnings: [],
  recommendations: [
    {
      id: "git-review",
      title: "Prepare a feature branch for review",
      skills: ["git"],
      why: "Practise reviewing a small change.",
      difficulty: "Beginner",
      hours: 2,
      prerequisites: ["A local repository"],
      steps: ["Inspect a staged change."],
      check: "Verify only the intended file changed.",
      question: "What is staged?",
      evidence: ["Sample diff"],
      kind: "project",
    },
  ],
};

beforeEach(() => {
  vi.stubGlobal("fetch", fetchMock);
  vi.stubGlobal("scrollTo", vi.fn());
  Object.defineProperty(HTMLElement.prototype, "scrollIntoView", {
    configurable: true,
    value: vi.fn(),
  });
});
afterEach(() => {
  cleanup();
  fetchMock.mockReset();
  vi.unstubAllGlobals();
  Reflect.deleteProperty(HTMLElement.prototype, "scrollIntoView");
});

function openMatcher() {
  const user = userEvent.setup();
  render(
    <MemoryRouter>
      <App />
    </MemoryRouter>,
  );
  const resume = screen.getByRole<HTMLTextAreaElement>("textbox", {
    name: "Your résumé",
  });
  const job = screen.getByRole<HTMLTextAreaElement>("textbox", {
    name: "Job description",
  });
  const compare = screen.getByRole("button", { name: "Compare skills" });
  return { user, resume, job, compare };
}

async function submit() {
  const form = openMatcher();
  fireEvent.change(form.resume, { target: { value: texts.resume_text } });
  fireEvent.change(form.job, { target: { value: texts.job_text } });
  await form.user.click(form.compare);
  return form;
}

it("identifies blank inputs, announces the error and focuses the first invalid field", async () => {
  const { user, resume, job, compare } = openMatcher();
  await user.type(resume, "  ");
  await user.click(compare);
  const alert = screen.getByRole("alert");
  expect(alert.textContent).toMatch(/résumé and the job description/i);
  expect(document.activeElement).toBe(resume);
  for (const field of [resume, job]) {
    expect(field.getAttribute("aria-invalid")).toBe("true");
    expect(field.getAttribute("aria-describedby")?.split(" ")).toContain(
      alert.id,
    );
  }
  await user.type(resume, "SQL");
  await user.click(compare);
  expect(document.activeElement).toBe(job);
  expect(fetchMock).not.toHaveBeenCalled();
});

it("retries a network failure using the same inputs and clears the report on success when requested", async () => {
  fetchMock
    .mockRejectedValueOnce(new TypeError("Network failure"))
    .mockResolvedValueOnce(Response.json(report));
  const { user, resume, job } = await submit();
  expect((await screen.findByRole("alert")).textContent).toMatch(
    /could not reach the local API/i,
  );
  expect(resume.value).toBe(texts.resume_text);
  expect(job.value).toBe(texts.job_text);
  await user.click(screen.getByRole("button", { name: "Retry" }));
  expect(await screen.findByRole("heading", { name: "Match report" })).toBe(
    document.activeElement,
  );
  expect(screen.queryByRole("alert")).toBeNull();
  expect(fetchMock).toHaveBeenCalledTimes(2);
  for (const [url, init] of fetchMock.mock.calls) {
    expect(url).toBe("/api/v1/matches");
    expect(init).toMatchObject({ method: "POST", cache: "no-store" });
    expect(JSON.parse(String(init?.body))).toEqual(texts);
  }
  await user.click(screen.getByRole("button", { name: "Clear" }));
  expect(resume.value).toBe("");
  expect(job.value).toBe("");
  expect(screen.queryByRole("region", { name: "Match report" })).toBeNull();
});

it("keeps a late comparison from replacing a newer result, even when the transport ignores cancellation", async () => {
  let finish!: (reply: Response) => void;
  const late = new Promise<Response>((resolve) => {
    finish = resolve;
  });
  fetchMock
    .mockReturnValueOnce(late)
    .mockResolvedValueOnce(Response.json(report));
  const { user, resume, compare } = await submit();
  expect(compare.hasAttribute("disabled")).toBe(true);
  await user.type(resume, " developer");
  expect(fetchMock.mock.calls[0][1]?.signal?.aborted).toBe(true);
  await user.click(compare);
  await screen.findByText("0%");
  await act(async () => {
    finish(Response.json({ ...report, warnings: ["Stale result"] }));
    await late;
  });
  expect(screen.queryByText("Stale result")).toBeNull();
  expect(screen.getByRole("button", { name: "Confirm Git" })).toBeTruthy();
  expect(resume.value).toBe("SQL developer");
});

it("sends an explicit empty list when removing the last requirement and omits it on reset", async () => {
  fetchMock
    .mockResolvedValueOnce(Response.json(report))
    .mockResolvedValueOnce(
      Response.json({
        ...report,
        required_skills: [],
        coverage_percent: null,
        missing: [],
        recommendations: [],
      }),
    )
    .mockResolvedValueOnce(Response.json(report));
  const { user, job } = await submit();
  await user.click(await screen.findByText("Edit skills"));
  await user.click(
    screen.getByRole("button", { name: "Remove Git from Required skills" }),
  );
  await screen.findByText("No requirements to compare");
  expect(screen.queryByText("0%")).toBeNull();
  expect(screen.queryByRole("region", { name: "Project plan" })).toBeNull();
  expect(JSON.parse(String(fetchMock.mock.calls[1][1]?.body))).toEqual({
    ...texts,
    required_skills: [],
  });
  expect(job.value).toBe(texts.job_text);
  await user.click(
    screen.getByRole("button", { name: "Reset to detected skills" }),
  );
  await screen.findByText("0%");
  expect(JSON.parse(String(fetchMock.mock.calls[2][1]?.body))).toEqual(texts);
  expect(screen.getByText(/0 of 1 required skill/)).toBeTruthy();
  expect(screen.getByText("Preferred skills outside coverage")).toBeTruthy();
  expect(screen.getByText(report.recommendations[0].title)).toBeTruthy();
});

it("preserves a manual correction for retry and shows the API validation message", async () => {
  const detail = "Please check the skill list.";
  fetchMock
    .mockResolvedValueOnce(Response.json(report))
    .mockResolvedValueOnce(Response.json({ detail }, { status: 422 }))
    .mockResolvedValueOnce(
      Response.json({
        ...report,
        candidate_skills: ["git", "sql"],
        coverage_percent: 100,
        matched: ["git"],
        missing: [],
        recommendations: [],
      }),
    );
  const { user } = await submit();
  await user.click(await screen.findByRole("button", { name: "Confirm Git" }));
  expect((await screen.findByRole("alert")).textContent).toContain(detail);
  expect(screen.getByText("0%")).toBeTruthy();
  await user.click(screen.getByRole("button", { name: "Retry" }));
  await screen.findByText("100%");
  expect(screen.queryByRole("button", { name: "Confirm Git" })).toBeNull();
  expect(fetchMock.mock.calls[2][1]?.body).toBe(
    fetchMock.mock.calls[1][1]?.body,
  );
  expect(JSON.parse(String(fetchMock.mock.calls[2][1]?.body))).toEqual({
    ...texts,
    candidate_skills: ["sql", "git"],
  });
});

it("rejects an oversized résumé before sending any data and keeps paste mode available", async () => {
  const { user, resume } = openMatcher();
  const file = new File([new Uint8Array(2 * 1024 * 1024 + 1)], "large.txt", {
    type: "text/plain",
  });
  await user.upload(screen.getByLabelText("Choose résumé file"), file);
  expect((await screen.findByRole("alert")).textContent).toContain("2 MB");
  expect(fetchMock).not.toHaveBeenCalled();
  await user.type(resume, "SQL");
  expect(screen.queryByRole("alert")).toBeNull();
  expect(resume.value).toBe("SQL");
});

it("recovers from a non-JSON library response without sharing the résumé or losing the form", async () => {
  fetchMock
    .mockResolvedValueOnce(
      new Response("<html>Unavailable</html>", { status: 503 }),
    )
    .mockResolvedValueOnce(
      Response.json({
        projects: report.recommendations,
        display_names: report.display_names,
      }),
    );
  const { user, resume } = openMatcher();
  await user.type(resume, "SQL");
  await user.click(screen.getByRole("link", { name: "Project library" }));
  expect((await screen.findByRole("alert")).textContent).toMatch(/local API/i);
  await user.click(screen.getByRole("button", { name: "Retry" }));
  const title = report.recommendations[0].title;
  await screen.findByText(title);
  const filter = screen.getByRole("textbox", { name: "Search projects" });
  await user.type(filter, "SQL");
  expect(screen.queryByText(title)).toBeNull();
  expect(screen.getByRole("status").textContent).toMatch(/no projects/i);
  await user.click(screen.getByRole("button", { name: "Clear search" }));
  await user.type(filter, "GIT");
  expect(screen.getByText(title)).toBeTruthy();
  for (const [url, init] of fetchMock.mock.calls) {
    expect(url).toBe("/api/v1/projects");
    expect(init?.method).toBe("GET");
    expect(init?.body).toBeUndefined();
  }
  await user.click(screen.getByRole("link", { name: "Skill matcher" }));
  expect(
    screen.getByRole<HTMLTextAreaElement>("textbox", { name: "Your résumé" })
      .value,
  ).toBe("SQL");
});
