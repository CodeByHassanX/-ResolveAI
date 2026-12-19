const { defineConfig } = require("@playwright/test");
const { randomUUID } = require("node:crypto");

const baseURL = "http://127.0.0.1:8190";
const api = "http://127.0.0.1:8191";
process.env.TEST_ACCESS ||= randomUUID();

module.exports = defineConfig({
  testDir: "./e2e",
  use: { baseURL, channel: process.env.BROWSER_CHANNEL || undefined },
  webServer: [
    {
      cwd: "../backend",
      command: "python tests/browser_server.py",
      env: {
        PYTHONPATH: ".",
        RESOLVEAI_DEMO_STAFF_KEY: process.env.TEST_ACCESS,
        RESOLVEAI_FRONTEND_PORT: "8190",
      },
      url: api + "/health",
    },
    {
      command: "next dev --webpack -H 127.0.0.1 -p 8190",
      env: { API_ORIGIN: api, NEXT_TELEMETRY_DISABLED: "1" },
      url: baseURL,
      timeout: 120000,
    },
  ],
});
