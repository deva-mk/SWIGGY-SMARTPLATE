import React from "react";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { vi, test, expect } from "vitest";
import App from "./App";

vi.mock("./services/api", () => ({
  getJson: vi.fn(async (path) => {
    if (path.startsWith("/api/dashboard")) {
      return {
        kpis: { total: 597, avg_rating: 3.85, avg_cost: 467, cuisine_count: 14, top_locality: "Whitefield", best_value: "Green Leaf Bowl" },
        localities: [{ name: "Whitefield", count: 64 }],
        cuisines: [{ name: "Biryani", count: 80 }],
        rating_distribution: [{ range: "(3.5, 4.0]", count: 200 }],
        price_categories: [{ name: "Budget", count: 250 }],
        scatter: [],
      };
    }
    return { items: [], method: "test", caveat: "test caveat" };
  }),
  postJson: vi.fn(async () => ({ items: [] })),
  downloadUrl: (path) => `http://127.0.0.1:8000${path}`,
}));

test("renders executive dashboard and navigation", async () => {
  render(<App />);
  expect(await screen.findByRole("heading", { name: "Executive Dashboard" })).toBeInTheDocument();
  expect(screen.getByText("597")).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "Smart Restaurant Finder" }));
  expect(await screen.findByRole("heading", { name: "Smart Restaurant Finder" })).toBeInTheDocument();
});

test("dashboard filter controls and reset are interactive", async () => {
  render(<App />);
  await screen.findByRole("heading", { name: "Executive Dashboard" });
  const location = screen.getByPlaceholderText("Location");
  fireEvent.change(location, { target: { value: "Indiranagar" } });
  expect(location).toHaveValue("Indiranagar");
  fireEvent.click(screen.getByRole("button", { name: "Reset" }));
  await waitFor(() => expect(screen.getByPlaceholderText("Location")).toHaveValue(""));
});
