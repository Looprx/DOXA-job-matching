import { test, expect, type Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

async function accessible(page: Page) {
  const { violations } = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
    .analyze();
  expect(
    violations.map((v) => [
      v.id,
      v.nodes.map((node) => [node.target, node.failureSummary]),
    ]),
  ).toEqual([]);
}

test.beforeEach(async ({ page }) => {
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Skill gap analyzer" }),
  ).toBeVisible();
});
test("sample, evidence, two projects, correction and clear", async ({
  page,
}) => {
  await page.getByRole("button", { name: "Try sample" }).click();
  const resume = page.getByRole("textbox", { name: "Your résumé" });
  const job = page.getByRole("textbox", { name: "Job description" });
  await expect(resume).toHaveValue("Python, FastAPI, SQL");
  await expect(job).toHaveValue("Required: Python, SQL, Docker, Git");
  await page.getByRole("button", { name: "Compare skills" }).click();
  const report = page.getByRole("region", { name: "Match report" });
  await expect(report.getByText("50%", { exact: true })).toBeVisible();
  await expect(report.getByText("2 of 4 required skills")).toBeVisible();
  const hits = report
    .locator("section")
    .filter({
      has: page.getByText("Skills found in your résumé", { exact: true }),
    })
    .last();
  await expect(hits.getByText("Python", { exact: true })).toBeVisible();
  await expect(hits.getByText("SQL", { exact: true })).toBeVisible();
  await expect(
    report.getByRole("button", { name: "Confirm Docker" }),
  ).toBeVisible();
  const plan = page.getByRole("region", { name: "Project plan" });
  const projects = plan.locator("details");
  await expect(projects).toHaveCount(2);
  for (const project of await projects.all()) {
    await project.locator("summary").click();
    await expect(
      project.getByText("Completion check", { exact: true }),
    ).toBeVisible();
    expect(await project.locator("ol li").count()).toBeGreaterThanOrEqual(2);
    await project.locator("summary").click();
  }
  await report.getByText("View evidence").click();
  await expect(
    report.locator("q").filter({ hasText: "Python, FastAPI, SQL" }).first(),
  ).toBeVisible();
  await report.getByRole("button", { name: "Confirm Git" }).click();
  await expect(report.getByText("75%", { exact: true })).toBeVisible();
  await expect(report.getByText("3 of 4 required skills")).toBeVisible();
  await expect(projects).toHaveCount(1);
  await expect(projects.first().locator("summary")).toContainText("Docker");
  await expect(resume).toHaveValue("Python, FastAPI, SQL");
  await page.getByRole("button", { name: "Clear", exact: true }).click();
  await expect(report).toHaveCount(0);
  await expect(resume).toHaveValue("");
  await expect(job).toHaveValue("");
});

test("import text, edit draft, remove the denominator, add custom skill, and reset", async ({
  page,
}) => {
  await page.getByLabel("Choose résumé file").setInputFiles({
    name: "test.txt",
    mimeType: "text/plain",
    buffer: Buffer.from("I use JS."),
  });
  await expect(page.getByRole("textbox", { name: "Your résumé" })).toHaveValue(
    "I use JS.",
  );
  await page
    .getByRole("textbox", { name: "Job description" })
    .fill("JavaScript");
  await page.getByRole("button", { name: "Compare skills" }).click();
  await page.getByRole("button", { name: "Confirm list" }).click();
  await expect(page.getByText("Draft requirements")).toHaveCount(0);
  await expect(page.getByText("100%")).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Stretch task" }),
  ).toBeVisible();
  await page.getByText("Edit skills", { exact: true }).click();
  await page
    .getByRole("button", { name: "Remove JavaScript from Required skills" })
    .click();
  await expect(page.getByText("No requirements to compare")).toBeVisible();
  const input = page.getByLabel("Add to Required skills");
  await input.fill("SyntheticSkill");
  await input.press("Enter");
  await expect(page.getByText("No catalog project yet")).toBeVisible();
  await expect(page.getByText("0%", { exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Reset to detected skills" }).click();
  await expect(page.getByText("100%")).toBeVisible();
  await expect(page.getByText("Draft requirements")).toBeVisible();
});

test("library search and keyboard help preserve input, layouts fit", async ({
  page,
}) => {
  await page.getByRole("button", { name: "How it works" }).click();
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("dialog")).toBeHidden();
  await page.getByRole("button", { name: "Try sample" }).click();
  await page.getByRole("link", { name: "Project library" }).click();
  await page.getByRole("textbox", { name: "Search projects" }).fill("Docker");
  await expect(page.locator("details")).toHaveCount(1);
  await page.locator("summary").click();
  await expect(page.getByText("Interview question")).toBeVisible();
  await page.getByRole("link", { name: "Skill matcher" }).click();
  await page.getByRole("button", { name: "Compare skills" }).click();
  await expect(page.getByText("50%", { exact: true })).toBeVisible();
  await page.getByText("Edit skills", { exact: true }).click();
  for (const width of [320, 390, 540, 768, 960, 1280, 1440]) {
    await page.setViewportSize({ width, height: 850 });
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
      String(width),
    ).toBeLessThanOrEqual(width);
  }
});
test("automated accessibility checks on the form and report", async ({
  page,
}) => {
  await accessible(page);
  await page.getByRole("button", { name: "Try sample" }).click();
  await page.getByRole("button", { name: "Compare skills" }).click();
  await expect(page.getByText("50%", { exact: true })).toBeVisible();
  await page.getByText("Edit skills", { exact: true }).click();
  await accessible(page);
  await page.getByRole("button", { name: "Use dark mode" }).click();
  await accessible(page);
});
