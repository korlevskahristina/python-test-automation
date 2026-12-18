import { defineConfig } from "allure";

// Allure 3 report settings. Generate with: npm run report
export default defineConfig({
  name: "Python test automation",
  output: "./allure-report",
  // Keeps a short history of earlier runs, for the trend charts and "flaky" detection.
  historyPath: "./history.jsonl",
  // Details that say nothing about the tests (and the machine name is nobody's business).
  hideLabels: ["host", "thread", "framework", "language", "package", "parentSuite", "suite", "subSuite"],
  plugins: {
    awesome: {
      options: {
        reportName: "Python test automation: Petstore API + Automation Exercise shop",
        reportLanguage: "en",
        groupBy: ["epic", "feature"],
      },
    },
  },
});
