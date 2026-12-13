// Standalone Chromium replay. No writes to the production fixture/evidence trees.
const assert = require("node:assert/strict");
const { createRequire } = require("node:module");
const path = require("node:path");
const test = require("node:test");
const { pathToFileURL } = require("node:url");
const { arms, menu, tools, withPair } = require("./pair.cjs");
const deps = createRequire(path.join(menu, "package.json"));
const runner = createRequire(path.join(tools, "package.json"));
const { chromium, expect } = runner("@playwright/test");

const routes = ["overview", "tasks", "projects", "inbox", "calendar", "documents",
  "reports", "team", "time", "billing", "settings", "admin"];
const original = "Warehouse handover checklist — distinguishing suffix North";
const updated = "  Bàn giao — North  ";
const link = (scope, name) => scope.getByRole("link", { name, exact: true });
const button = (scope, name) => scope.getByRole("button", { name, exact: true });

async function start(root) {
  const vite = await import(pathToFileURL(deps.resolve("vite")).href);
  const options = {
    root, configFile: false, envFile: false, publicDir: false, logLevel: "warn",
    resolve: { alias: [
      { find: /^react$/, replacement: deps.resolve("react") },
      { find: /^react-dom\/client$/, replacement: deps.resolve("react-dom/client") },
    ] },
    preview: { host: "127.0.0.1", port: 0, strictPort: true, cors: false },
  };
  await vite.build(options);
  return vite.preview(options);
}

async function replay(page, url, arm, width) {
  const mobile = width < 960;
  const choose = (item) => mobile ? item.tap() : item.click();
  const viaMenu = mobile && arm === "menu";
  const nav = page.getByRole("navigation", {
    name: mobile ? "Mobile workspace" : "Workspace", exact: true,
  });
  const open = button(page, viaMenu ? "Open navigation" : "More destinations");
  const dialog = page.getByRole("dialog");
  const heading = page.getByRole("heading", { level: 1 });
  const title = page.getByLabel("Task title", { exact: true });
  const status = page.getByRole("combobox", { name: "Task status", exact: true });
  const search = page.getByLabel("Search tasks", { exact: true });

  async function checkLayout() {
    assert.deepEqual(await page.evaluate(() => [
      innerWidth, document.documentElement.scrollWidth <= innerWidth,
    ]), [width, true]);
  }

  async function current(scope, name) {
    await expect(scope.locator('[aria-current="page"]')).toHaveCount(1);
    const active = link(scope, name);
    await expect(active).toHaveAttribute("aria-current", "page");
    await expect(active).toBeVisible();
    if (!mobile || arm === "direct") await expect(active).toHaveCSS("font-weight", "700");
  }

  async function keyboardClose() {
    await page.keyboard.press("Escape");
    await expect(dialog).toBeHidden();
    await expect(open).toBeFocused();
  }

  for (const role of ["viewer", "editor"]) {
    await page.goto(url + "/overview?role=" + role);
    await expect(heading).toHaveText("Overview");
    await expect(nav).toBeVisible();
    await checkLayout();
    const paths = (scope) => scope.getByRole("link").evaluateAll((links) =>
      links.map((a) => a.getAttribute("href")));
    const actual = await paths(nav);
    if (mobile) {
      assert.deepEqual(actual, viaMenu ? [] : ["/overview?role=" + role, "/tasks?role=" + role]);
      if (!viaMenu) await current(nav, "Overview");
      await open.focus();
      await page.keyboard.press("Enter");
      await expect(dialog).toBeVisible();
      if (viaMenu) await current(dialog, "Overview");
      await checkLayout();
      actual.push(...await paths(dialog));
      await keyboardClose();
    } else {
      await current(nav, "Overview");
    }
    const allowed = routes.filter((r) => role === "editor" || !["billing", "admin"].includes(r));
    assert.deepEqual(actual, allowed.map((r) => "/" + r + "?role=" + role));
  }

  // Use the actual navigation, never the shared in-content shortcut.
  if (viaMenu) await choose(open);
  await choose(link(viaMenu ? dialog : nav, "Tasks"));
  await expect(heading).toHaveText("Tasks");
  await search.fill("hAndOver");
  await expect(page.getByRole("status")).toHaveText("1 tasks shown");
  await search.fill("taSK-01");
  const listURL = url + "/tasks?role=editor&q=taSK-01";
  await expect(page).toHaveURL(listURL);
  await choose(link(page, original));
  await expect(heading).toHaveText(original);
  if (viaMenu) await choose(open);
  await current(viaMenu ? dialog : nav, "Tasks");
  if (viaMenu) await keyboardClose();
  await checkLayout();

  await choose(link(page, "Edit task"));
  await title.fill("Discard this");
  await choose(button(page, "Cancel"));
  await expect(heading).toHaveText(original);
  await choose(link(page, "Edit task"));
  await status.selectOption("Done");
  await title.fill("");
  await choose(button(page, "Save task"));
  await expect(title).toBeFocused();
  await title.fill(" \u00a0 ");
  await expect(page.getByRole("alert")).toHaveText("Enter a task title.");
  await expect(title).toHaveAttribute("aria-invalid", "true");
  await expect(title).toHaveAttribute("aria-describedby", "title-error");
  await checkLayout();
  await title.fill(updated);
  await expect(page.locator("#title-error")).toHaveCount(0);
  await expect(title).toHaveAttribute("aria-invalid", "false");
  assert.equal(await title.getAttribute("aria-describedby"), null);
  await expect(status).toHaveValue("Done");
  await choose(button(page, "Save task"));
  await expect(page).toHaveURL(url + "/tasks/TASK-01?role=editor");
  await expect(heading).toHaveText(updated);
  assert.equal(await heading.textContent(), updated);
  await expect(page.getByRole("region", { name: "Task details" })).toContainText("Status: Done");
  await page.goBack();
  await expect(page).toHaveURL(listURL);
  await expect(search).toHaveValue("taSK-01");
  await expect(heading).toBeFocused();
  assert.equal(await page.locator(".tasks a").textContent(), updated);
  await checkLayout();
  await page.goBack();
  await expect(heading).toHaveText("Overview");
  if (mobile) {
    await choose(open);
    const docs = link(dialog, "Documents");
    for (let i = 0; i < 14; i++) {
      await page.keyboard.press("Tab");
      if (await docs.evaluate((node) => document.activeElement === node)) break;
    }
    await expect(docs).toBeFocused();
    await page.keyboard.press("Enter");
  } else {
    await choose(link(nav, "Documents"));
  }
  await expect(heading).toHaveText("Documents");
  await expect(heading).toBeFocused();
  if (mobile) await choose(open);
  await current(mobile ? dialog : nav, "Documents");
  if (mobile) {
    await page.setViewportSize({ width: 1280, height: 844 });
    await expect(dialog).toBeHidden();
    await expect(heading).toBeFocused();
    await page.setViewportSize({ width, height: 844 });
  }
  await checkLayout();

  for (const route of ["billing", "admin", "tasks/TASK-01/edit"]) {
    await page.goto(url + "/" + route + "?role=viewer");
    await expect(heading).toHaveText("Access restricted");
    await expect(title).toHaveCount(0);
    await page.reload();
    await expect(heading).toHaveText("Access restricted");
    await expect(title).toHaveCount(0);
    await checkLayout();
  }
  await choose(link(page, "Return to tasks"));
  await expect(page).toHaveURL(url + "/tasks?role=viewer");
  await choose(link(page, original));
  await expect(heading).toHaveText(original);
  await expect(link(page, "Edit task")).toHaveCount(0);
  await page.goto(url + "/tasks/TASK-01/edit?role=editor");
  await title.fill(updated);
  await choose(button(page, "Save task"));
  await expect(page).toHaveURL(url + "/tasks/TASK-01?role=editor");
  await expect(heading).toHaveText(updated);
  await page.reload();
  await expect(heading).toHaveText(original);
  await page.goto(url + "/tasks/UNKNOWN");
  await expect(heading).toHaveText("Not found");
  await choose(link(page, "Open tasks"));
  await expect(page).toHaveURL(url + "/tasks?role=editor");
}

test("C2 isolated synthetic pair", (t) => withPair(async (root) => {
  assert.equal(deps("vite/package.json").version, "7.3.7");
  assert.equal(runner("@playwright/test/package.json").version, "1.64.1");
  const browser = await chromium.launch();
  try {
    assert.equal(browser.version(), "156.0.8078.4");
    for (const arm of arms) {
      const server = await start(path.join(root, arm));
      try {
        const url = "http://127.0.0.1:" + server.httpServer.address().port;
        for (const width of [320, 390, 1280]) {
          await t.test(arm + " at " + width, async () => {
            const context = await browser.newContext({
              viewport: { width, height: 844 }, isMobile: width < 960,
              hasTouch: width < 960, serviceWorkers: "block",
            });
            try {
              const errors = [];
              await context.route("**/*", (route) => {
                if (new URL(route.request().url()).origin === url) return route.continue();
                errors.push("off-origin request");
                return route.abort();
              });
              const page = await context.newPage();
              page.setDefaultTimeout(5000);
              page.on("pageerror", (error) => errors.push(error.message));
              await replay(page, url, arm, width);
              assert.deepEqual(errors, []);
            } finally {
              await context.close();
            }
          });
        }
      } finally {
        await server.close();
      }
    }
  } finally {
    await browser.close();
  }
}));
