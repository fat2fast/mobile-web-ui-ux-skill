// Scenario C2. The original pair is read-only input, never an output directory.
const assert = require("node:assert/strict");
const { createHash } = require("node:crypto");
const fs = require("node:fs");
const { tmpdir } = require("node:os");
const path = require("node:path");

const menu = path.resolve(__dirname, "../../fixtures/navigation");
const direct = path.resolve(__dirname, "../../implementations/task-first/navigation");
const tools = path.resolve(__dirname, "../../../tests/task-ux");
const arms = ["menu", "direct"];
// LF bytes reviewed at 4e2570733d4023a3156ccf4e8f572d6ad2587943.
// One shared corrected editor, one registry and one entry page.
const shared = {
  "index.html": "d9ab554bde523f397bce9cf553184ae377dd24f81bd65d7b56f4543df8ce3f92",
  "src/main.jsx": "755516eb89b67caf6151c89c6cbcf24cf78b7e44e66db79798df6adea54d740d",
  "src/navigation-data.js": "c7b0f7eae4ef78216f6ec72cb863b3776d61985bc008fd2412474e8382d7581c",
};
const variations = {
  menu: {
    "src/navigation.jsx": "5dfba25e26e39529d4e99d67f3ac190082b098be57fa9596d430dd915908b7c0",
    "src/style.css": "f3e1f9c85657f5decb57e64cfd03e3ce863f157d9dadcf1d856cf4ed8533e8d1",
  },
  direct: {
    "src/navigation.jsx": "ed63d310d4c719f86b1f09618b064215b96d8f7c0fb499fc67004098b253dc98",
    "src/style.css": "11a4b119ab89a745d2c89d7a23f4bfe3aeae0249e3653e7d1999cda5e5a9cee0",
  },
};

function verifyDigest(file, digest) {
  assert.ok(fs.lstatSync(file).isFile(), file);
  assert.equal(createHash("sha256").update(fs.readFileSync(file)).digest("hex"), digest, file);
}

// Check staged files, not just the input manifest. Reject extra files and
// identical-but-wrong editors as well as differences between arms.
function verifyPair(root) {
  for (const arm of arms) {
    const dir = path.join(root, arm);
    assert.deepEqual(fs.readdirSync(dir).sort(), ["index.html", "src"]);
    assert.deepEqual(fs.readdirSync(path.join(dir, "src")).sort(),
      ["main.jsx", "navigation-data.js", "navigation.jsx", "style.css"]);
    for (const [file, digest] of Object.entries({ ...shared, ...variations[arm] })) {
      verifyDigest(path.join(dir, file), digest);
    }
  }
  for (const file of Object.keys(shared)) {
    assert.deepEqual(fs.readFileSync(path.join(root, "menu", file)),
      fs.readFileSync(path.join(root, "direct", file)), file);
  }
}

async function withPair(run) {
  verifyDigest(path.join(menu, "package-lock.json"),
    "c73c404a34962aa16f9907e3a641668623d227adf1fbbc074b0aa0d026d9298b");
  verifyDigest(path.join(tools, "package-lock.json"),
    "c1afce6df8d18cc30799b84d8cac3e2605de1c9179ef2b2be87fb9244a40d165");
  const root = fs.mkdtempSync(path.join(tmpdir(), "navigation-c2-"));
  try {
    for (const arm of arms) {
      const dir = path.join(root, arm);
      fs.mkdirSync(path.join(dir, "src"), { recursive: true });
      for (const file of Object.keys(shared)) {
        fs.copyFileSync(path.join(direct, file), path.join(dir, file));
      }
      for (const file of Object.keys(variations[arm])) {
        fs.copyFileSync(path.join(arm === "menu" ? menu : direct, file), path.join(dir, file));
      }
    }
    verifyPair(root);
    return await run(root);
  } finally {
    fs.rmSync(root, { recursive: true, force: true });
  }
}

module.exports = { arms, menu, tools, withPair, verifyPair };
