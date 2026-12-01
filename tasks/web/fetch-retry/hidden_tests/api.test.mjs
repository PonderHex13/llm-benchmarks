import { test } from "node:test";
import assert from "node:assert/strict";
const { fetchJson, ApiError } = await import(process.cwd() + "/src/api.js");

function mockFetch(responses) {
  const calls = [];
  globalThis.fetch = async (url, init = {}) => {
    calls.push({ url, init, t: Date.now() });
    const r = responses[Math.min(calls.length - 1, responses.length - 1)];
    if (r === "network") throw new TypeError("fetch failed");
    if (r === "hang") return new Promise((_, rej) => init.signal?.addEventListener("abort", () => rej(new DOMException("aborted", "AbortError"))));
    return { ok: r >= 200 && r < 300, status: r, json: async () => ({ status: r }) };
  };
  return calls;
}

test("success on first try returns JSON and passes headers", async () => {
  const calls = mockFetch([200]);
  assert.deepEqual(await fetchJson("/x", { headers: { A: "1" } }), { status: 200 });
  assert.equal(calls.length, 1);
  assert.deepEqual(calls[0].init.headers, { A: "1" });
});
test("retries 503 then succeeds", async () => {
  const calls = mockFetch([503, 502, 200]);
  assert.deepEqual(await fetchJson("/x", { backoffMs: 1 }), { status: 200 });
  assert.equal(calls.length, 3);
});
test("retries 429 and network errors", async () => {
  const calls = mockFetch([429, "network", 200]);
  await fetchJson("/x", { backoffMs: 1 });
  assert.equal(calls.length, 3);
});
test("does not retry 404", async () => {
  const calls = mockFetch([404, 200]);
  await assert.rejects(fetchJson("/x", { backoffMs: 1 }), (e) => e instanceof ApiError && e.status === 404);
  assert.equal(calls.length, 1);
});
test("gives up after retries with last status", async () => {
  const calls = mockFetch([500]);
  await assert.rejects(fetchJson("/x", { retries: 3, backoffMs: 1 }), (e) => e instanceof ApiError && e.status === 500);
  assert.equal(calls.length, 4);
});
test("network failure -> status 0", async () => {
  mockFetch(["network"]);
  await assert.rejects(fetchJson("/x", { retries: 1, backoffMs: 1 }), (e) => e instanceof ApiError && e.status === 0);
});
test("timeout aborts and is retried", async () => {
  const calls = mockFetch(["hang", 200]);
  const t0 = Date.now();
  assert.deepEqual(await fetchJson("/x", { timeoutMs: 50, backoffMs: 1 }), { status: 200 });
  assert.equal(calls.length, 2);
  assert.ok(calls[0].init.signal, "passes an AbortSignal");
  assert.ok(Date.now() - t0 < 2000);
});
test("exponential backoff", async () => {
  const calls = mockFetch([503, 503, 503, 200]);
  await fetchJson("/x", { retries: 3, backoffMs: 40 });
  const gaps = calls.slice(1).map((c, i) => c.t - calls[i].t);
  assert.ok(gaps[0] >= 35 && gaps[1] >= 75 && gaps[2] >= 155, `gaps ${gaps}`);
  assert.ok(gaps[2] > gaps[1] && gaps[1] > gaps[0], `gaps grow ${gaps}`);
});
test("default retries is 2", async () => {
  const calls = mockFetch([503]);
  await assert.rejects(fetchJson("/x", { backoffMs: 1 }));
  assert.equal(calls.length, 3);
});
