import { createRequire } from "node:module";

const require = createRequire(
  "/Users/sauravkanegaonkar/Desktop/Pet Projects/Make AI Part of your Life/Project Polish/Customer-Value-ROI-Workbench/package.json"
);
const { chromium } = require("playwright");

const browser = await chromium.launch({ headless: true });
const viewports = [
  { name: "desktop", width: 1365, height: 900 },
  { name: "mobile", width: 390, height: 844 },
];
const surfaces = ["Cockpit", "Pricing Lab", "Execution"];
const failures = [];

for (const viewport of viewports) {
  const page = await browser.newPage({ viewport, deviceScaleFactor: 1 });
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(message.text());
  });
  await page.goto("http://127.0.0.1:4183", { waitUntil: "networkidle" });
  for (const surface of surfaces) {
    await page.getByRole("button", { name: surface }).click();
    const metrics = await page.evaluate(() => ({
      bodyScrollWidth: document.body.scrollWidth,
      viewportWidth: window.innerWidth,
      visiblePanelCount: document.querySelectorAll(".surface.active .panel").length,
    }));
    if (metrics.bodyScrollWidth > metrics.viewportWidth + 2) {
      failures.push(`${viewport.name} ${surface}: horizontal page overflow`);
    }
    if (metrics.visiblePanelCount < 2) {
      failures.push(`${viewport.name} ${surface}: missing active panels`);
    }
  }
  if (errors.length) {
    failures.push(`${viewport.name}: ${errors.join(" | ")}`);
  }
  await page.close();
}

await browser.close();

if (failures.length) {
  console.error(failures.join("\n"));
  process.exit(1);
}

console.log("Layout verification passed for desktop and mobile surfaces.");
