import { chromium } from "../frontend/node_modules/playwright/index.mjs";
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

const outDir = path.resolve("docs/screenshots");
fs.mkdirSync(outDir, { recursive: true });

async function waitForUrl(url, timeoutMs = 30000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const res = await fetch(url);
      if (res.ok) return;
    } catch {}
    await new Promise((r) => setTimeout(r, 400));
  }
  throw new Error(`Timed out waiting for ${url}`);
}

const backend = spawn("python", ["-m", "uvicorn", "src.api.server:app", "--port", "8000"], { stdio: "ignore", shell: true });
const frontend = spawn("npm", ["--prefix", "frontend", "run", "start"], { stdio: "ignore", shell: true });

try {
  await waitForUrl("http://127.0.0.1:8000/api/overview");
  await waitForUrl("http://127.0.0.1:3000");

  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  await page.goto("http://127.0.0.1:3000", { waitUntil: "networkidle" });

  await page.getByRole("button", { name: "Back Office Console" }).click();
  await page.waitForTimeout(600);
  await page.screenshot({ path: path.join(outDir, "console.png"), fullPage: false });

  await page.getByRole("button", { name: "3D Office" }).click();
  await page.waitForTimeout(1500);
  await page.screenshot({ path: path.join(outDir, "office3d.png"), fullPage: false });

  await page.getByRole("button", { name: "Benchmarks & Proof" }).click();
  await page.waitForTimeout(600);
  await page.screenshot({ path: path.join(outDir, "benchmarks.png"), fullPage: false });

  await browser.close();
  console.log("Captured 3 screenshots in docs/screenshots/");
} finally {
  backend.kill();
  frontend.kill();
}
