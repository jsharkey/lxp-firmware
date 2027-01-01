// The user of dongle_upgrade_factory_only.py: clicks through lxp-esphome's Update page in a browser, and checks what it says.
// The last step is that the dongle's own firmware entity has the new version. Ends with 0 if all of it was right.
import { createRequire } from "node:module";
import path from "node:path";
const { chromium } = createRequire(import.meta.url)("playwright");

const job = JSON.parse(process.argv[2]), begun = Date.now();
const say = what => console.log(`${((Date.now() - begun) / 1000).toFixed(1).padStart(6)} s  page: ${what}`);
const must = (right, what) => { if (!right) throw Error(what); };
const wait = ms => new Promise(done => setTimeout(done, ms));
const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: 900, height: 1000 } });
page.setDefaultTimeout(60000);
// The dongle's clock is slower than ours when the inverter's simulation is, so the page needs more patience with it.
await page.addInitScript(() => { const timeout = AbortSignal.timeout.bind(AbortSignal); AbortSignal.timeout = ms => timeout(ms * 12); });
const errors = [];
page.on("pageerror", error => errors.push(error.message));

const update = page.locator("#update"), text = async () => (await update.innerText()).replace(/\s+/g, " ");
const shot = name => page.screenshot({ path: path.join(job.folder, name + ".png"), fullPage: true });
const button = () => page.locator("#update >> text=Update…");
const offered = async () => await button().count() > 0 && button().isEnabled();
async function until(right, seconds, what) {
  for (const end = Date.now() + seconds * 5000; ; await wait(1000)) {
    const got = await right().catch(() => null);
    if (got) return got;
    must(Date.now() < end, `${what}. The page: ${await text().catch(() => "gone")}`);
  }
}
const status = async () => (await fetch(job.url + "webui/update/status", { signal: AbortSignal.timeout(30000) })).json();

async function open() {
  await until(() => page.goto(job.url, { timeout: 30000 }), 90, "the dongle's page doesn't open");
  await until(async () => { await page.locator('text="Update"').first().click({ timeout: 30000 }); return update.isVisible(); }, 60, "no Update tab");
  signedIn = false;
}
async function pick(file) {
  await page.setInputFiles("#update input[type=file]", file);
  await until(async () => (await update.locator(".problem").first().innerText()) || (await text()).includes(path.basename(file)), 20, "it says nothing about the file");
}

let signedIn = false;
async function confirm(title) {
  await button().click();
  const dialog = page.locator("#update dialog"), go = dialog.locator('text="Update now"');
  must(await go.isDisabled(), "it can be confirmed without a tick");
  for (const box of await dialog.locator("input[type=checkbox]").all()) await box.check();
  await dialog.locator("input[type=text]").fill(title);
  await go.click();
  if (!signedIn) {
    const field = page.locator("dialog input[type=password]");
    await field.fill(job.password);
    await field.press("Enter");
    await field.waitFor({ state: "hidden" });
    signedIn = true;
  }
}

async function install({ chip, file, version, then }) {
  const title = `${chip.toUpperCase()} ${version}`;
  await pick(file);
  must(await offered(), `it doesn't take ${title}: ${await text()}`);
  await confirm(title);
  say(`confirmed ${title}`);
  let was = "", sent = 0, restarts = 0;
  const late = Date.now() + 600000;
  for (;;) {
    await wait(1000);
    must(was || Date.now() < late, `it doesn't start. The page: ${await text()}`);
    const s = await status().catch(() => null);
    if (!s) continue;
    if (sent && s.phase === "idle") { // it lost power, and forgot
      if (!s.now?.arm) continue;
      say(`the dongle has restarted, after packet ${sent}`);
      must(++restarts <= job.restarts, "the dongle restarted by itself");
      await open();
      await until(async () => (await text()).includes(job.before), 90, "no version after the restart");
      await pick(file);
      await confirm(title);
      sent = 0;
      continue;
    }
    if (!s.count || s.core !== chip) continue; // still about the last update
    if (s.phase === "sending") sent = s.packet;
    const now = `${s.phase}${s.phase === "sending" ? " from " + Math.floor(s.packet / 100) * 100 : s.installed >= 0 ? ` from ${Math.floor(s.installed / 25) * 25} %` : ""}`;
    if (now !== was) say(`${was = now}, packet ${s.packet} of ${s.count}, ${s.repeats} sent again`);
    if (["done", "unconfirmed", "failed", "stopped"].includes(s.phase)) break;
  }
  must(restarts === job.restarts, "the dongle didn't restart");
  await until(async () => (await text()).includes(`Done: the inverter runs ${title}`), 20, "no good end");
  await until(async () => (await text()).includes(then), 20, `it doesn't say ${then}`);
  await shot(title);
  say(`done, and it says ${then}`);
}

const shown = () => page.evaluate(() => { // all texts on the page, also inside its elements
  const find = root => [...root.querySelectorAll("*")].flatMap(e => [...(e.shadowRoot ? find(e.shadowRoot) : []), ...(e.children.length ? [] : [e.textContent.trim()])]);
  return find(document);
});

try {
  await open();
  await until(async () => (await text()).includes(job.before), 90, `it doesn't say ${job.before}`);
  say(`it says ${job.before}`);
  await pick(job.foreign.file);
  must((await text()).includes(`This file is for the ${job.foreign.model}`) && !await offered(), `it takes a file for the ${job.foreign.model}: ${await text()}`);
  say(`refuses a file for the ${job.foreign.model}`);
  if (job.early) {
    await pick(job.early);
    must(/needs ARM version 07 or newer/.test(await text()) && !await offered(), `it takes the DSP's file first: ${await text()}`);
    say("refuses the DSP's file before the ARM's");
  }
  for (const step of job.steps) await install(step);
  const entity = job.steps.at(-1).entity;
  await page.goto(job.url + "#System");
  await page.reload();
  await until(async () => (await shown()).some(t => t.endsWith("-" + entity)), 120, `no firmware entity with ${entity}`);
  say(`the firmware entity says ${entity}`);
  must(!errors.length, `errors on the page: ${errors}`);
} catch (error) {
  say("FAILED: " + error.message);
  await shot("failed").catch(() => {});
  process.exitCode = 1;
}
await browser.close();
