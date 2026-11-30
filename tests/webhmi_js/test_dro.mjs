/*
SPDX-License-Identifier: GPL-2.0-or-later
Model-Author: Codex
*/
import assert from "node:assert/strict";
import test from "node:test";
import {createDRO, formatAxisValue} from "../../webhmi/server/linumert_webhmi/static/js/dro.js";

const pl = (pl) => pl;
const en = (_pl, en) => en;

test("DRO formats mm and inches without converting rotary axes", () => {
  assert.equal(formatAxisValue(25.4, "X", "mm", pl), "25,4000");
  assert.equal(formatAxisValue(25.4, "X", "in", en), "1.000000");
  assert.equal(formatAxisValue(-12.7, "Z", "in", pl), "-0,500000");
  assert.equal(formatAxisValue(25.4, "A", "in", en), "25.4000°");
  assert.equal(formatAxisValue(null, "X", "in", en), "—");
});

test("changing units refreshes live readings, preserves the warning threshold and leaves JOG alone", () => {
  class Element {
    value = "mm";
    children = [];
    handlers = {};
    appendChild(node) { this.children.push(node); }
    replaceChildren() { this.children = []; }
    addEventListener(name, fn) { this.handlers[name] = fn; }
  }
  const elements = new Map();
  const get = (id) => {
    if (!elements.has(id)) elements.set(id, new Element());
    return elements.get(id);
  };
  globalThis.document = { getElementById: get, createElement: () => new Element() };
  try {
    let axesChanges = 0;
    let jogUnits = null;
    let text = pl;
    const dro = createDRO({units: (axis) => { jogUnits = axis; }, button: () => new Element()},
      () => { axesChanges++; }, {text: (...args) => text(...args)});
    const state = {all_homed: true, axes: [
      {name: "X", work_position: 25.4, position: 50.8, following_error: 0.051},
      {name: "A", work_position: 90, position: 90, following_error: 0},
    ]};
    dro.render(state, 1);
    const [x, a] = get("axisRows").children;
    assert.equal(x.children[1].textContent, "25,4000");
    assert.equal(x.children[5].className, "ferr-warning");

    const selector = get("droUnits");
    selector.value = "in";
    selector.handlers.change();
    assert.equal(x.children[1].textContent, "1,000000");
    assert.equal(x.children[2].textContent, "2,000000");
    assert.equal(a.children[1].textContent, "90,0000°");
    assert.equal(x.children[5].className, "ferr-warning");
    assert.equal(axesChanges, 1);
    assert.equal(jogUnits, "X");

    text = en;
    get("operatorLanguage").handlers.change();
    assert.equal(x.children[1].textContent, "1.000000");
    assert.equal(get("homingStatus").textContent, "AXES HOMED");
  } finally {
    delete globalThis.document;
  }
});
