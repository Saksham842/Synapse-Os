import { expect, test } from "@playwright/test";

test("Stage 3 Operator Console 2-level zoom and controls", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("YOU · APPROVER")).toBeVisible();
  await expect(page.getByText("PLANNED / ILLUSTRATIVE NUMBERS").first()).toBeVisible();

  await page.getByRole("button", { name: "3-PANE SWARM CONSOLE" }).click();
  await expect(page.getByText("1. Pipeline (Immutable IDs)")).toBeVisible();
  await expect(page.getByText("3. Live Per-Person Inspector Drawer")).toBeVisible();
  await expect(page.getByText("Nightly Match Table (Sample)")).toBeVisible();
  await expect(page.getByText("Context-Specific Asks (Approval Queue)")).toBeVisible();
});
