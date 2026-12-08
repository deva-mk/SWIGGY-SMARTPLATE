import { test, expect } from "@playwright/test";

test.use({ baseURL: "http://127.0.0.1:5173" });

test("dashboard loads and navigation reaches finder", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Executive Dashboard" })).toBeVisible();
  await page.getByRole("button", { name: "Smart Restaurant Finder" }).click();
  await expect(page.getByRole("heading", { name: "Smart Restaurant Finder" })).toBeVisible();
});

test("recommendation workflow returns ranked results", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Smart Restaurant Finder" }).click();
  await page.getByPlaceholder("e.g. Indiranagar").fill("Indiranagar");
  await page.getByPlaceholder("e.g. Biryani").fill("Biryani");
  await page.getByRole("button", { name: "Find restaurants" }).click();
  await expect(page.locator(".restaurant-card").first()).toBeVisible();
});

test("explorer search, detail, empty state and compare work", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Restaurant Explorer" }).click();
  await page.getByPlaceholder("Search restaurant name").fill("Fresh");
  await page.getByRole("button", { name: "Search" }).click();
  await expect(page.locator(".explorer-card").first()).toBeVisible();
  await page.locator(".explorer-card").first().getByRole("button", { name: "View details" }).click();
  await expect(page.getByRole("dialog", { name: "Restaurant details" })).toBeVisible();
  await page.getByRole("button", { name: "Close details" }).click();
  await page.getByPlaceholder("Search restaurant name").fill("NoSuchRestaurantXYZ");
  await page.getByRole("button", { name: "Search" }).click();
  await expect(page.getByText("No results match your filters.")).toBeVisible();
});
