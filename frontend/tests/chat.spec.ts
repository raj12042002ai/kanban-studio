import { expect, test } from "@playwright/test";
import { testBoard } from "../src/test/board";

test.beforeEach(async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Username").fill("user");
  await page.getByLabel("Password").fill("password");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.locator('[data-testid^="column-"]')).toHaveCount(5);
  await page.request.put("/api/board", { data: testBoard });
  await page.reload();
  await expect(page.locator('[data-testid^="column-"]')).toHaveCount(5);
});

test("chat reply updates the board (mocked AI)", async ({ page }) => {
  const board = structuredClone(testBoard);
  board.columns[0].cardIds = ["card-2"];
  board.columns[3].cardIds.push("card-1");
  await page.route("/api/chat", (route) =>
    route.fulfill({ json: { reply: "Moved it to Review.", board } })
  );
  await page.getByLabel("Chat message").fill("Move Align roadmap themes to Review");
  await page.getByRole("button", { name: "Send" }).click();
  await expect(page.getByText("Moved it to Review.")).toBeVisible();
  await expect(page.getByTestId("column-col-review").getByTestId("card-card-1")).toBeVisible();
});

test("live AI creates a card", async ({ page }) => {
  test.skip(!process.env.LIVE_AI, "set LIVE_AI=1 to run against the real AI");
  await page.getByLabel("Chat message").fill("Add a card titled 'Live e2e card' to the Backlog column.");
  await page.getByRole("button", { name: "Send" }).click();
  await expect(page.getByTestId("chat-assistant")).toBeVisible({ timeout: 30_000 });
  await expect(page.getByTestId("column-col-backlog").getByText("Live e2e card")).toBeVisible();
  await page.reload();
  await expect(page.getByTestId("column-col-backlog").getByText("Live e2e card")).toBeVisible();
});
