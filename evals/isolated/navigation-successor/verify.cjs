// Standalone source guard and negative controls. Mutations affect scratch copies only.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const { arms, menu, withPair, verifyPair } = require("./pair.cjs");

test("both generated projects match the reviewed pair", async () => {
  const dir = await withPair((root) => root);
  assert.equal(fs.existsSync(dir), false, "should remove the scratch project");
});

for (const [name, mutate] of [
  ["single-arm data drift", (root) =>
    fs.appendFileSync(path.join(root, "menu/src/navigation-data.js"), " ")],
  ["same old stale handler in both arms", (root) => {
    for (const arm of arms) {
      fs.copyFileSync(path.join(menu, "src/main.jsx"), path.join(root, arm, "src/main.jsx"));
    }
  }],
  ["both arms using the same navigation", (root) =>
    fs.copyFileSync(path.join(root, "menu/src/navigation.jsx"),
      path.join(root, "direct/src/navigation.jsx"))],
  ["extra module", (root) =>
    fs.writeFileSync(path.join(root, "menu/src/extra.js"), "")],
]) {
  test("reject " + name, () => withPair((root) => {
    mutate(root);
    assert.throws(() => verifyPair(root), assert.AssertionError);
  }));
}
