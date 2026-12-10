/*
SPDX-License-Identifier: GPL-2.0-or-later
Model-Author: ChatGPT
*/
"use strict";

// Czyste porównanie migawek bramy (schema.py + pola runtime gateway.py).
// LinuxCNCReader opróżnia error_channel przy każdym read(), więc errors może
// zniknąć w następnej migawce; FakeMachine udostępnia także listę narastającą.
const event = (level, source, text) => ({ level, source, text });
const value = (data, key) => data?.[key] ?? null;
const axesByName = (state) => new Map(
  (Array.isArray(state?.axes) ? state.axes : [])
    .filter((a) => a && typeof a.name === "string")
    .map((a) => [a.name, a]),
);
const entries = (items) => Array.isArray(items) ? items.map(String) : [];
const unique = (items) => [...new Set(items)].sort();
const count = (list) => {
  const counts = new Map();
  for (const item of entries(list)) counts.set(item, (counts.get(item) || 0) + 1);
  return counts;
};

export function diffState(prev, next, t = (pl) => pl) {
  if (!next || typeof next !== "object") return [];
  const result = [];
  const add = (level, source, text) => result.push(event(level, source, text));
  for (const field of ["task_state", "mode", "interp_state"]) {
    if (value(prev, field) === value(next, field)) continue;
    const current = String(value(next, field) ?? t("nieznany", "unknown"));
    const names = { task_state: t("Zasilanie/E-STOP", "Power/E-STOP"), mode: t("Tryb", "Mode"),
      interp_state: "Interpreter" };
    const level = field === "task_state"
      ? (current === "estop" ? "alarm" : current === "on" ? "info" : "warn")
      : field === "interp_state" && current === "paused" ? "warn" : "info";
    add(level, t("MASZYNA", "MACHINE"), names[field] + ": " + current);
  }
  if (prev?.all_homed !== next.all_homed && typeof next.all_homed === "boolean") {
    add(next.all_homed ? "info" : "warn", t("BAZOWANIE", "HOMING"), next.all_homed
      ? t("Wszystkie osie zbazowane", "All axes homed") : t("Nie wszystkie osie zbazowane", "Not all axes are homed"));
  }
  const previousAxes = axesByName(prev);
  for (const [name, axis] of axesByName(next)) {
    const previous = previousAxes.get(name);
    if (previous?.homed !== axis.homed && typeof axis.homed === "boolean") {
      add(axis.homed ? "info" : "warn", t("OŚ ", "AXIS ") + name,
        axis.homed ? t("Bazowanie potwierdzone", "Homing confirmed") : t("Oś niezbazowana", "Axis not homed"));
    }
    if (previous?.limit_hit !== axis.limit_hit && typeof axis.limit_hit === "boolean") {
      add(axis.limit_hit ? "alarm" : "info", t("OŚ ", "AXIS ") + name,
        axis.limit_hit ? t("Krańcówka AKTYWNA", "Limit switch ACTIVE") : t("Krańcówka zwolniona", "Limit switch released"));
    }
  }
  const previousErrors = count(prev?.errors);
  const seen = new Map();
  for (const message of entries(next.errors)) {
    const occurrence = (seen.get(message) || 0) + 1;
    seen.set(message, occurrence);
    if (occurrence > (previousErrors.get(message) || 0)) {
      add("alarm", t("BŁĘDY CNC", "CNC ERRORS"), message);
    }
  }
  const oldError = String(prev?.gateway_error || "");
  const newError = String(next.gateway_error || "");
  if (oldError !== newError) {
    if (newError) add("alarm", t("BRAMA", "GATEWAY"), t("Błąd odczytu: ", "Read error: ") + newError);
    else add("info", t("BRAMA", "GATEWAY"), t("Błąd odczytu ustąpił", "Read error cleared"));
  }
  const oldPending = unique(entries(prev?.jog_stop_pending));
  const newPending = unique(entries(next.jog_stop_pending));
  if (oldPending.join("|") !== newPending.join("|")) {
    if (newPending.length) add("alarm", "JOG", t("Stop niepotwierdzony dla: ", "Stop unconfirmed for: ") + newPending.join(", "));
    else add("info", "JOG", t("Brak oczekujących zatrzymań JOG", "No pending JOG stops"));
  }
  if (prev?.tool !== next.tool && next.tool !== undefined) {
    add("info", t("NARZĘDZIE", "TOOL"), t("Numer: ", "Number: ") + String(next.tool ?? t("brak", "none")));
  }
  if (prev?.program !== next.program && next.program !== undefined) {
    add("info", "PROGRAM", t("Plik: ", "File: ") + (next.program || t("brak", "none")));
  }
  return result;
}
