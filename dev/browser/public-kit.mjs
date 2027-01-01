// Copyright 2027 Ego Hygiene
// SPDX-License-Identifier: MIT
// Run in the same network-isolated image as the pinned visual comparison.
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import fs from "node:fs";
import http from "node:http";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";

import { verifyKit } from "../../renderer/lib/kit-bundle.mjs";
import { buildKit, rendererRoot, unpackKitFixtures } from "../../renderer/tests/kit-fixtures.js";

const require = createRequire(path.join(rendererRoot, "package.json"));
const { chromium } = require("@playwright/test");
const read = (file) => JSON.parse(fs.readFileSync(file, "utf8"));
const sha = (data) => createHash("sha256").update(data).digest("hex");
const root = path.resolve(rendererRoot, "..");
const native = path.join(root, "assets/identity");
const manifest = read(path.join(native, ".identity-manifest.json"));
const model = read(path.join(native, "packages/renderer/brand-kit.view-model.json"));
const profile = read(path.join(root, "dev/browser/profile.json"));
const route = "/brand-kit/";
const types = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css",
  ".png": "image/png", ".svg": "image/svg+xml", ".json": "application/json" };

async function serve(site, operation) {
  const server = http.createServer((req, res) => {
    const url = new URL(req.url, "http://127.0.0.1");
    const file = path.resolve(site, url.pathname.slice(route.length) || "index.html");
    if (!url.pathname.startsWith(route) || !file.startsWith(site + path.sep) || !fs.statSync(file, { throwIfNoEntry: false })?.isFile()) {
      res.writeHead(404).end();
      return;
    }
    res.writeHead(200, { "Content-Type": types[path.extname(file)] ?? "application/octet-stream" });
    res.end(fs.readFileSync(file));
  });
  await new Promise((resolve, reject) => server.once("error", reject).listen(0, "127.0.0.1", resolve));
  try {
    await operation("http://127.0.0.1:" + server.address().port + route);
  } finally {
    server.closeAllConnections();
    await new Promise((resolve) => server.close(resolve));
  }
}

async function auditDownloads(page, base) {
  const targets = new Map(manifest.outputs.map((row) => [row.path, row]));
  const masters = new Map([["mark", "emblem.svg"], ["horizontal-lockup", "lockup-horizontal.svg"]]);
  const rows = [];
  for (const item of model.downloads) {
    const url = new URL(item.path, base).href;
    const target = targets.get("assets/identity/" + item.path);
    const source = fs.readFileSync(path.join(root, ".identity/sources", masters.get(item.sourceAssetId)));
    assert.equal(sha(source), item.sourceSha256);
    if (item.mediaType === "image/svg+xml") assert.equal(target.sha256, item.sourceSha256);
    assert.equal(target.targetId, item.id);
    assert.equal(target.mediaType, item.mediaType);
    const asset = model.assets.find((a) => a.downloadPath === item.path);
    const label = asset ? "Download " + asset.label : item.label;
    const link = page.getByRole("link", { name: label, exact: true });
    assert.equal(await link.count(), 1, label);
    assert.equal(await link.evaluate((el) => el.hasAttribute("download") && el.href), url);
    await link.focus();
    const [download] = await Promise.all([page.waitForEvent("download"), page.keyboard.press("Enter")]);
    assert.equal(download.suggestedFilename(), path.basename(item.path));
    assert.equal(download.url(), url);
    const response = await page.request.get(url, { maxRedirects: 0 });
    assert.equal(response.status(), 200);
    assert.equal(response.headers()["content-type"], item.mediaType);
    const bytes = await response.body();
    assert.equal(sha(bytes), target.sha256);
    assert.deepEqual(fs.readFileSync(await download.path()), bytes);
    const size = item.mediaType === "image/png"
      ? [bytes.readUInt32BE(16), bytes.readUInt32BE(20)]
      : bytes.toString().match(/viewBox=["']0 0 (\d+) (\d+)["']/u)?.slice(1).map(Number);
    assert.ok(size && item.dimensions.startsWith(size.join(" × ") + " "));
    rows.push({ path: item.path, size, mediaType: item.mediaType, sha256: target.sha256, source: item.sourceSha256 });
  }
  assert.equal(new Set(rows.map((row) => row.path)).size, 8);
  assert.equal(rows.length, 8);
  return rows;
}

async function auditPage(browser, name, url, viewport, evidence) {
  const page = await browser.newPage({ ...profile.settings, viewport, reducedMotion: "reduce" });
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("response", (response) => { if (response.status() >= 400) errors.push(response.url()); });
  try {
    await page.goto(url);
    await page.locator("[data-public-only='true']").first().waitFor({ state: "attached" });
    assert.equal(await page.locator("[data-studio], #studio, a[href='#studio'], input[type=file]").count(), 0);
    assert.equal(await page.getByRole("heading", { level: 1 }).count(), 1);
    assert.ok((await page.getByRole("heading").allTextContents()).every((text) => text.trim()));
    assert.ok(await page.evaluate(() => matchMedia("(prefers-reduced-motion: reduce)").matches &&
      getComputedStyle(document.documentElement).scrollBehavior === "auto" &&
      document.documentElement.scrollWidth - document.documentElement.clientWidth <= 1));
    const kit = read(path.join(evidence.site, "brand-kit.view-model.json"));
    for (const [key, label] of [["motion", "Motion"], ["imagery", "Imagery"], ["mascot", "Mascot"]]) {
      const section = page.locator("#creative-direction").getByRole("heading", { name: label, exact: true });
      assert.equal(await section.count(), Number(kit.support[key].status === "declared"));
    }
    for (const id of ["designSystem", "pressKit"]) {
      if (!kit[id]) assert.equal(await page.locator(id === "pressKit" ? "#press-kit" : "#design-system").count(), 0);
    }
    for (const asset of kit.assets.filter((a) => a.mediaType.startsWith("image/"))) {
      assert.ok(asset.altText?.trim());
      const preview = page.locator(".asset-preview").getByRole("img", { name: asset.altText, exact: true });
      assert.ok(await preview.evaluate(async (image) => {
        await image.decode();
        return image.naturalWidth > 0 && image.naturalHeight > 0;
      }));
    }
    // Follow the native tab sequence rather than programmatically focusing each control.
    const wanted = name === "identity" ? model.downloads.map((item) => new URL(item.path, url).href) : [];
    const seen = new Set();
    const count = await page.locator("a[href],button,input,summary,[tabindex]").count();
    let prior = -1;
    for (let index = 0; index < count + 2; index++) {
      await page.keyboard.press("Tab");
      const focus = await page.evaluate(() => {
        const el = document.activeElement;
        if (el === document.body) return null;
        const style = getComputedStyle(el);
        return { position: [...document.querySelectorAll("*")].indexOf(el), href: el.href,
          visible: el.matches(":focus-visible") && parseFloat(style.outlineWidth) > 0 &&
            style.outlineStyle !== "none" && el.getClientRects().length > 0 };
      });
      if (!focus) break;
      assert.ok(focus.visible && focus.position > prior, JSON.stringify(focus));
      prior = focus.position;
      if (wanted.includes(focus.href)) seen.add(focus.href);
    }
    assert.ok(prior >= 0);
    assert.deepEqual(seen, new Set(wanted));
    await page.addScriptTag({ path: require.resolve("axe-core/axe.min.js") });
    const issues = await page.evaluate(async () => (await window.axe.run(document)).violations
      .map(({ id, nodes }) => [id, nodes.map((node) => node.target)]));
    assert.deepEqual(issues, []);
    if (name === "identity") {
      await page.evaluate(() => { document.activeElement.blur(); window.scrollTo(0, 0); });
      await page.screenshot({ path: path.join(evidence.directory, name + "-" + viewport.width + ".png"), fullPage: true });
      const downloads = await auditDownloads(page, url);
      if (evidence.downloads) assert.deepEqual(downloads, evidence.downloads);
      evidence.downloads = downloads;
    }
    assert.deepEqual(errors, []);
    console.log("Verified public kit", name, viewport.width, "keyboard, reduced motion, previews, axe and audience");
  } finally {
    await page.close();
  }
}

async function audit(browser, work, directory) {
  const fixtures = path.join(work, "inputs");
  unpackKitFixtures(fixtures);
  const results = { sourceDigest: manifest.sourceDigest, route, cases: [] };
  for (const name of ["identity", "minimal", "expanded", "mantle"]) {
    const site = path.join(work, name);
    if (name === "identity") {
      execFileSync(process.execPath, ["scripts/build-kit.mjs", "--artifact-root", native, "--output-directory", site],
        { cwd: rendererRoot, stdio: "inherit" });
    } else {
      buildKit(path.join(fixtures, name), site);
    }
    const receipt = await verifyKit(site);
    const evidence = { site, directory };
    await serve(site, async (url) => {
      for (const viewport of [profile.settings.viewport, { width: 390, height: 844 }]) {
        await auditPage(browser, name, url, viewport, evidence);
      }
    });
    results.cases.push({ name, files: Object.keys(receipt.files).length, inventorySha256: sha(JSON.stringify(receipt.files)) });
    if (name === "identity") {
      results.downloads = evidence.downloads;
      const victim = path.join(site, "web/favicon-32.png");
      const original = fs.readFileSync(victim);
      fs.unlinkSync(victim);
      await assert.rejects(verifyKit(site), /inventory/u);
      fs.writeFileSync(victim, Buffer.concat([original, Buffer.from("edited")]));
      await assert.rejects(verifyKit(site), /inventory/u);
      fs.writeFileSync(victim, original);
      await verifyKit(site);
      const archive = path.join(directory, "identity-review-only.zip");
      execFileSync("python3", ["-I", path.join(root, "dev/browser/archive_preview.py"), site, archive]);
      results.reviewArchiveSha256 = sha(fs.readFileSync(archive));
    }
  }
  fs.writeFileSync(path.join(directory, "public-kit.json"), JSON.stringify(results, null, 2) + "\n", { flag: "wx" });
  console.log("Public kit evidence " + JSON.stringify(results));
}

const work = fs.mkdtempSync(path.join(os.tmpdir(), "identity-public-check-"));
const browser = await chromium.launch();
try {
  await audit(browser, work, process.argv[2]);
} finally {
  await browser.close();
  fs.rmSync(work, { recursive: true, force: true });
}
