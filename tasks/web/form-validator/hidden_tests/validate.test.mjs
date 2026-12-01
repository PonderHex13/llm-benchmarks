import { test } from "node:test";
import assert from "node:assert/strict";
const m = await import(process.cwd() + "/src/validate.js");

test("email accepts normal addresses", () => {
  for (const e of ["ana@example.com", "  ana.novak+tag@mail.example.si ", "x@y.io"]) assert.equal(m.validateEmail(e), true, e);
});
test("email rejects bad addresses", () => {
  for (const e of ["a@b", "john@@example.com", "@example.com", "an a@example.com", "ana.example.com", ""]) assert.equal(m.validateEmail(e), false, e);
});
test("password valid returns []", () => assert.deepEqual(m.validatePassword("Abcdefgh12"), []));
test("password returns all problems", () => {
  assert.deepEqual([...m.validatePassword("abc")].sort(), ["no_digit", "no_upper", "too_short"]);
  assert.deepEqual([...m.validatePassword("ABCDEFGHIJ1")].sort(), ["no_lower"]);
});
test("password length boundary is 10", () => {
  assert.ok(m.validatePassword("Abcdefgh1").includes("too_short"));
  assert.ok(!m.validatePassword("Abcdefgh12").includes("too_short"));
});
test("phone normalizes valid numbers", () => {
  assert.equal(m.validatePhone("+386 41 123 456"), "+38641123456");
  assert.equal(m.validatePhone("+1 (555) 123-4567"), "+15551234567");
});
test("phone rejects invalid", () => {
  for (const p of ["041 123 456", "+123", "+1234567890123456", "+386 41 12a 456"]) assert.equal(m.validatePhone(p), null, p);
});
test("validateForm still works", () => {
  assert.deepEqual(m.validateForm({ email: "ana@example.com", password: "Abcdefgh12" }), {});
  assert.equal(m.validateForm({ email: "bad", password: "Abcdefgh12" }).email, "invalid");
});
