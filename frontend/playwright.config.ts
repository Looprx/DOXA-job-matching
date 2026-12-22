import { defineConfig } from "@playwright/test";

const baseURL = "http://127.0.0.1:8795";
export default defineConfig({
  testDir: "tests",
  testMatch: "**/*.spec.ts",
  workers: 1,
  timeout: 90000,
  expect: { timeout: 15000 },
  use: {
    baseURL,
    launchOptions: { executablePath: process.env.CHROMIUM_PATH },
  },
  webServer: {
    command:
      "python -m uvicorn app.main:app --host 127.0.0.1 --port 8795 --no-access-log",
    url: baseURL + "/health",
    cwd: "..",
    reuseExistingServer: false,
  },
  projects: [
    { name: "desktop", use: { viewport: { width: 1366, height: 850 } } },
    {
      name: "mobile",
      use: {
        viewport: { width: 375, height: 812 },
        hasTouch: true,
        isMobile: true,
      },
    },
  ],
});
