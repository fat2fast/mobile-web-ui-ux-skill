// Diagnostic only: leave the default *.spec.cjs discovery and CI evidence alone.
const path = require("node:path");
const { defineConfig } = require("@playwright/test");
const suite = require("./playwright.config.cjs");

const webServer = suite.webServer.filter((s) => /:418[56]$/.test(s.url));
if (webServer.length !== 2 || webServer.some((s) => s.reuseExistingServer)) {
  throw new Error("Both isolated navigation servers are required");
}
module.exports = defineConfig({
  testDir: __dirname,
  testMatch: /navigation-parity\.check\.cjs$/,
  outputDir: path.join(__dirname, "test-results", "navigation-parity"),
  forbidOnly: true,
  retries: 0,
  workers: 1,
  reporter: "list",
  use: { browserName: "chromium", headless: true },
  webServer,
});
