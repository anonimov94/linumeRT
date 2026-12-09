// Model-Author: Claude. Sesja 034: tekst danych narzędzia w dialogu M6.
import test from "node:test";
import assert from "node:assert/strict";
import { toolDataText } from "../../webhmi/server/linumert_webhmi/static/js/tool_data.js";

test("pełne dane z ToolDB w PL i EN", () => {
  const [pl, en] = toolDataText({ status: "ok", type: "flat", d: 5.98, l: 41.5, description: "Zgrubny" });
  assert.equal(pl, "Typ: Frez palcowy · D 5.9800 mm · L 41.5000 mm · Opis: Zgrubny");
  assert.equal(en, "Type: Flat end mill · D 5.9800 mm · L 41.5000 mm · Description: Zgrubny");
});

test("braki i błędy są jawne", () => {
  assert.match(toolDataText({ status: "ok", type: null, d: null, l: null, description: "" })[0], /D — · L —/);
  assert.equal(toolDataText({ status: "missing" })[0], "Brak narzędzia w bazie.");
  assert.equal(toolDataText({ status: "error" })[1], "Cannot read the tool database.");
});
