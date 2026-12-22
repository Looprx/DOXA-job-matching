import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: Object.fromEntries(
      ["/api", "/health", "/docs", "/openapi.json"].map((path) => [
        path,
        "http://127.0.0.1:8765",
      ]),
    ),
  },
  test: { environment: "jsdom", include: ["tests/**/*.test.tsx"] },
});
