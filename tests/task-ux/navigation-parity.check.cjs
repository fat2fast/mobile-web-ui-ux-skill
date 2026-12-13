// Separate diagnostic, not a replacement for navigation.spec.cjs or its evidence.
const { test, expect } = require("@playwright/test");
const { readFileSync } = require("node:fs");
const { createHash } = require("node:crypto");
const { join } = require("node:path");

const baseline = "fixtures";
const candidate = "implementations/task-first";
const read = (arm, file) =>
  readFileSync(join(__dirname, "../../evals", arm, "navigation/src", file));
const digest = (bytes) => createHash("sha256").update(bytes).digest("hex");

test("only the reviewed title handler may differ in the frozen app pair", () => {
  const data = read(baseline, "navigation-data.js");
  expect(digest(data)).toBe("c7b0f7eae4ef78216f6ec72cb863b3776d61985bc008fd2412474e8382d7581c");
  expect(read(candidate, "navigation-data.js").equals(data)).toBe(true);
  const original = read(baseline, "main.jsx");
  expect(digest(original)).toBe("09cb53b4067bd87e0de9c3958992a630d84e90872b64c8e8667cb037bf1f32ee");
  const oldHandler = "onChange={(event) => setTitle(event.target.value)}";
  const newHandler = [
    "onChange={(event) => {",
    "            const nextTitle = event.target.value;",
    "            setTitle(nextTitle);",
    '            if (error && nextTitle.trim()) setError("");',
    "          }}",
  ].join("\n");
  const source = original.toString("utf8");
  expect(source.split(oldHandler)).toHaveLength(2);
  const reviewed = Buffer.from(source.replace(oldHandler, newHandler));
  const actual = read(candidate, "main.jsx");
  expect(actual.equals(original), "The original byte-parity condition is NOT met").toBe(false);
  expect(actual.equals(reviewed), "Unreviewed change outside the title correction").toBe(true);
});

async function checkError(page, title, invalid) {
  await expect(title).toHaveAttribute("aria-invalid", String(invalid));
  if (invalid) {
    await expect(title).toHaveAttribute("aria-describedby", "title-error");
    await expect(page.locator("#title-error[role=alert]")).toHaveText("Enter a task title.");
  } else {
    await expect(page.locator("#title-error")).toHaveCount(0);
    expect(await title.getAttribute("aria-describedby")).toBeNull();
  }
}

for (const width of [320, 390, 1280]) {
  for (const { arm, port, stale } of [
    { arm: "baseline diagnostic", port: 4185, stale: true },
    { arm: "candidate", port: 4186, stale: false },
  ]) {
    test(`${arm} at ${width}px: title validation, redraw and exact save`, async ({ page }) => {
      const detail = `http://127.0.0.1:${port}/tasks/TASK-01`;
      const edit = detail + "/edit?role=editor";
      await page.setViewportSize({ width, height: 844 });
      await page.goto(edit);
      const title = page.getByLabel("Task title", { exact: true });
      const status = page.getByRole("combobox", { name: "Task status", exact: true });
      const save = page.getByRole("button", { name: "Save task", exact: true });
      await title.fill("");
      await save.click();
      await expect(title).toBeFocused();
      await checkError(page, title, true);

      // Whitespace and unrelated renders are not valid corrections.
      await title.fill("  \u00a0  ");
      await status.selectOption("In progress");
      await expect(status).toHaveValue("In progress");
      await checkError(page, title, true);
      await save.click();
      await expect(page).toHaveURL(edit);
      await expect(title).toBeFocused();

      const corrected = "  Kiểm tra bàn giao  ";
      await title.fill(corrected);
      await checkError(page, title, stale);
      await status.selectOption("Done");
      const nextWidth = width < 960 ? 1280 : 320;
      await page.setViewportSize({ width: nextWidth, height: 844 });
      await expect(page.getByRole("navigation", {
        name: nextWidth < 960 ? "Mobile workspace" : "Workspace", exact: true,
      })).toBeVisible();
      await expect(title).toHaveValue(corrected);
      await expect(status).toHaveValue("Done");
      await checkError(page, title, stale);
      await page.setViewportSize({ width, height: 844 });

      // Clearing a stale message must not permanently disable validation.
      await title.fill(" ");
      await save.click();
      await expect(page).toHaveURL(edit);
      await expect(title).toBeFocused();
      await checkError(page, title, true);
      await title.fill(corrected);
      await checkError(page, title, stale);
      await save.click();
      await expect(page).toHaveURL(detail + "?role=editor");
      expect(await page.getByRole("heading", { level: 1 }).textContent()).toBe(corrected);
      await expect(page.getByRole("region", { name: "Task details" })).toContainText("Status: Done");
    });
  }
}
