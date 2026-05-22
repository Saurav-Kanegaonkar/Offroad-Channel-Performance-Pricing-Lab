import { createRequire } from "node:module";
import { mkdir } from "node:fs/promises";

const require = createRequire(
  "/Users/sauravkanegaonkar/Desktop/Pet Projects/Make AI Part of your Life/Project Polish/Customer-Value-ROI-Workbench/package.json"
);
const { chromium } = require("playwright");

const baseUrl = "http://127.0.0.1:4183";
const outputDir =
  "/Users/sauravkanegaonkar/Desktop/Pet Projects/Make AI Part of your Life/Project Polish/Offroad-Channel-Performance-Pricing-Lab/docs/images";

await mkdir(outputDir, { recursive: true });

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 1365, height: 900 }, deviceScaleFactor: 1 });
await page.goto(baseUrl, { waitUntil: "networkidle" });
await page.screenshot({ path: `${outputDir}/cockpit.png`, fullPage: false });

await page.getByRole("button", { name: "Pricing Lab" }).click();
await page.screenshot({ path: `${outputDir}/pricing-lab.png`, fullPage: false });

await page.getByRole("button", { name: "Execution" }).click();
await page.screenshot({ path: `${outputDir}/execution.png`, fullPage: false });

await browser.close();
console.log("Captured portfolio artifact screenshots.");
