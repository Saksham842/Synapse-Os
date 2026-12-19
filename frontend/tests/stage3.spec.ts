import { expect, test } from "@playwright/test";

for (const vp of [
  { name: "desktop-1440", width: 1440, height: 900 },
  { name: "mobile-390", width: 390, height: 844 },
]) {
  test(`Stage 3 Operator Console (${vp.name})`, async ({ page }) => {
    await page.setViewportSize({ width: vp.width, height: vp.height });
    await page.goto("/");
    await expect(page.getByText("YOU · APPROVER")).toBeVisible();
    await expect(page.getByText("PLANNED / ILLUSTRATIVE NUMBERS").first()).toBeVisible();
    await expect(page.getByText(/AWAITING APPROVAL:/)).toBeVisible();

    await page.getByRole("button", { name: "Back Office Console" }).click();
    await expect(page.getByText("1. Pipeline (Admin Controller)")).toBeVisible();
    await expect(page.getByText("3. Live Per-Person Inspector Drawer")).toBeVisible();
    await expect(page.getByText(/HANDS OFF TO:/)).toBeVisible();
    await expect(page.getByText(/TOOLS IN USE:/)).toBeVisible();
    await expect(page.getByText("STEP USD COST: $0.00 (deterministic toolbox/)")).toBeVisible();

    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
    expect(overflow).toBe(false);
  });
}

test("Stage 3 Approval Queue Approve and Reject actions", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("/");
  await page.getByRole("button", { name: "Back Office Console" }).click();

  const approveBtn = page.getByRole("button", { name: "Decide > Approve" }).first();
  await expect(approveBtn).toBeVisible();
  await approveBtn.click();
  await expect(page.getByText(/Item #\d+ approved/)).toBeVisible();

  const rejectBtn = page.getByRole("button", { name: "Reject" }).first();
  await expect(rejectBtn).toBeVisible();
  await rejectBtn.click();
  await expect(page.getByText(/Item #\d+ rejected/)).toBeVisible();
});

for (const vp of [
  { name: "desktop-1440", width: 1440, height: 900 },
  { name: "mobile-390", width: 390, height: 844 },
]) {
  test(`Stage 3 Benchmarks & Proof renders live evidence (${vp.name})`, async ({ page }) => {
    await page.setViewportSize({ width: vp.width, height: vp.height });
    await page.goto("/");
    await page.getByRole("button", { name: "Benchmarks & Proof" }).click();

    await expect(page.getByText("Compression: +4.2% (kept OFF)")).toBeVisible();
    await expect(page.getByText("All toolbox errors: 0 confident-wrong")).toBeVisible();
    await expect(page.getByText("$0.029149")).toBeVisible();
    await expect(page.getByText("$0.008183")).toBeVisible();
    await expect(page.getByText("100% vs FCFS")).toBeVisible();
    await expect(page.getByText("83% vs Proportional")).toBeVisible();
    await expect(page.getByText("18.7% vs Equal")).toBeVisible();
    await expect(page.getByText(/K=8\.0: FAIL \(spread=0\.1033\)/)).toBeVisible();
    await expect(page.getByText(/K=8\.0: PASS \(spread=0\.0357\)/)).toBeVisible();

    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
    expect(overflow).toBe(false);
  });
}

for (const vp of [
  { name: "desktop-1440", width: 1440, height: 900 },
  { name: "mobile-390", width: 390, height: 844 },
]) {
  test(`Phase-C 3-Queen Console switching (${vp.name})`, async ({ page }) => {
    await page.setViewportSize({ width: vp.width, height: vp.height });
    await page.goto("/");

    await page.getByRole("button", { name: /Open Sales Ops Queen/ }).click();
    await expect(page.getByText("1. Pipeline (Sales Ops Queen)")).toBeVisible();
    await expect(page.getByText(/ALLOCATOR:/)).toBeVisible();

    await page.getByRole("button", { name: "Marketing Swarm" }).click();
    await expect(page.getByText("1. Pipeline (Marketing Swarm Queen)")).toBeVisible();

    await page.getByRole("button", { name: "Back Office", exact: true }).click();
    await expect(page.getByText("1. Pipeline (Admin Controller)")).toBeVisible();

    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
    expect(overflow).toBe(false);
  });
}

for (const vp of [
  { name: "desktop-1440", width: 1440, height: 900 },
  { name: "mobile-390", width: 390, height: 844 },
]) {
  test(`Phase-D 3D Multi-Room Office HUD & Room-Jump (${vp.name})`, async ({ page }) => {
    const errors: string[] = [];
    page.on("pageerror", (err) => errors.push(err.message));

    await page.setViewportSize({ width: vp.width, height: vp.height });
    await page.goto("/");
    await page.getByRole("button", { name: "3D Office" }).click();

    await expect(page.getByText(/LIVE QUEENS:/)).toBeVisible();
    await expect(page.getByText(/TOOLBOX: \$0\.00/)).toBeVisible();
    await expect(page.getByRole("button", { name: "Back Office", exact: true })).toBeVisible();
    await expect(page.getByRole("button", { name: "Sales Floor", exact: true })).toBeVisible();
    await expect(page.getByRole("button", { name: "Marketing Studio", exact: true })).toBeVisible();
    await expect(page.getByRole("button", { name: "Manager & Brain" })).toBeVisible();
    await expect(page.getByRole("button", { name: "Work Floor" })).toBeVisible();
    await expect(page.getByRole("button", { name: "Parsed Vault" })).toBeVisible();
    await expect(page.getByRole("button", { name: "Planned Wing" })).toBeVisible();
    await expect(page.getByText("PLANNED · NO LIVE TELEMETRY").first()).toBeVisible();
    await expect(page.getByText("ACTIVITY, LAST 30 MINUTES")).toBeVisible();

    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
    expect(overflow).toBe(false);
    expect(errors).toEqual([]);
  });
}
