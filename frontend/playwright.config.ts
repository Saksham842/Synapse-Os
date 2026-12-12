import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests",
  timeout: 30000,
  use: {
    baseURL: "http://127.0.0.1:3000",
    headless: true,
  },
  webServer: [
    {
      command: "python -m uvicorn src.api.server:app --port 8000",
      cwd: "..",
      port: 8000,
      reuseExistingServer: true,
    },
    {
      command: "npm run start",
      port: 3000,
      reuseExistingServer: true,
    },
  ],
});
