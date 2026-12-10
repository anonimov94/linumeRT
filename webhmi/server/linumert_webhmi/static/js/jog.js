/*
SPDX-License-Identifier: GPL-2.0-or-later
Model-Author: ChatGPT
Incremental jog: Model-Author: Codex
Focused keyboard jog: Model-Author: Codex
*/
"use strict";

const INTERVAL_MS = 150;
const ROTARY = new Set(["A", "B", "C"]);
const AXES = new Set(["X", "Y", "Z", "A", "B", "C", "U", "V", "W"]);
const STATUS = {
  idle: ["JOG: BEZ RUCHU", "JOG: STATIONARY"],
  stopping: ["JOG: ZATRZYMYWANIE…", "JOG: STOPPING…"],
  fault: ["JOG: STOP NIEPOTWIERDZONY", "JOG: STOP UNCONFIRMED"],
};

export function createJog({ send, ready, mayJog, onAlarm, onChange, language, onEvent = () => {} }) {
  const status = document.getElementById("jogStatus");
  const slider = document.getElementById("jogSpeed");
  const label = document.getElementById("jogSpeedValue");
  const increment = document.getElementById("jogIncrement");
  const incrementUnit = document.getElementById("jogIncrementUnit");
  const choices = new Set(["continuous", "0.001", "0.01", "0.1", "1"]);
  let active = null;
  let timer = null;
  let phase = "idle"; // idle / moving / stopping / fault
  let reason = "";
  let stopPending = false;
  let stopAcked = false;
  let unitAxis = "X";
  const t = (pl, en) => language.text(pl, en);

  function renderStatus() {
    if (phase === "moving") {
      const motion = "JOG: " + active.axis + " " + (active.speed > 0 ? "+" : "−");
      language.render(status, motion, motion);
    } else {
      language.render(status, ...STATUS[phase]);
    }
    status.title = reason;
  }
  function indicate(next) {
    phase = next;
    renderStatus();
    onChange();
  }
  function unit(axis) { return ROTARY.has(axis) ? "deg/s" : "mm/s"; }
  function units(axis = "X") {
    unitAxis = axis;
    label.textContent = Number(slider.value).toFixed(1) + " " + unit(axis);
    slider.title = language.text("Prędkość dla osi " + axis + " w " + unit(axis),
      "Speed for axis " + axis + " in " + unit(axis));
    incrementUnit.textContent = ROTARY.has(axis) ? "deg" : "mm";
  }
  function clearTimer() {
    if (timer !== null) clearInterval(timer);
    timer = null;
  }
  function stop(why = t("Zatrzymywanie jogu", "Stopping jog")) {
    if (!active) return;
    const axis = active.axis;
    active = null;
    clearTimer();
    reason = why;
    onEvent("warn", "JOG", t("Żądanie STOP dla osi ", "STOP requested for axis ") + axis + " — " + why);
    stopAcked = false;
    indicate("stopping");
    const id = send({ cmd: "jog_stop", axis }, (reply) => {
      if (reply.type === "error") {
        fault(t("Niepotwierdzony JOG STOP: ", "Unconfirmed JOG STOP: ") +
          String(reply.message || t("błąd bramy", "gateway error")));
      } else {
        stopAcked = true;
        if (!stopPending) {
          reason = "";
          indicate("idle");
        }
      }
    });
    if (id === null) fault(t("JOG STOP nie został wysłany — brak łączności.", "JOG STOP was not sent: no connection."));
  }
  function fault(message) {
    clearTimer();
    active = null;
    reason = message;
    indicate("fault");
    onAlarm(message);
  }
  function retryStop() {
    if (phase !== "fault" || !ready()) return;
    reason = t("Ponawianie zatrzymania jogu", "Retrying the jog stop");
    onEvent("warn", "JOG", t("Ponowne żądanie JOG STOP", "JOG STOP requested again"));
    stopAcked = false;
    indicate("stopping");
    const id = send({ cmd: "jog_stop" }, (reply) => {
      if (reply.type === "error") fault(t("JOG STOP nadal niepotwierdzony: ", "JOG STOP still unconfirmed: ") + String(reply.message));
      else {
        stopAcked = true;
        if (!stopPending) { reason = ""; indicate("idle"); }
      }
    });
    if (id === null) fault(t("Nie można ponowić JOG STOP.", "Cannot retry JOG STOP."));
  }
  function start(event, axis, direction, keyboard = false) {
    if (!AXES.has(axis) || (!keyboard && (!event.isPrimary || event.button !== 0))) return;
    if (phase !== "idle" || !ready() || !mayJog(axis)) return;
    const magnitude = Number(slider.value);
    if (!Number.isFinite(magnitude) || magnitude <= 0 || magnitude > 50) return;
    const selected = increment.value;
    if (!choices.has(selected)) return;
    const distance = selected === "continuous" ? null : Number(selected);
    event.preventDefault();
    active = { axis, pointerId: keyboard ? null : event.pointerId,
      key: keyboard ? event.key : null, node: event.currentTarget,
      speed: direction * magnitude, distance, sent: false };
    reason = "";
    indicate("moving");
    units(axis);
    if (!keyboard) {
      try { event.currentTarget.setPointerCapture(event.pointerId); }
      catch (_) { stop(t("Utrata przechwycenia wskaźnika", "Pointer capture lost")); return; }
    }
    function pulse() {
      if (!active) return;
      if (!ready() || !mayJog(axis) || document.hidden || !document.hasFocus()) {
        stop(t("Utrata warunków bezpiecznego JOG", "Safe JOG conditions lost")); return;
      }
      const command = active.distance === null
        ? { cmd: "jog", axis, speed: active.speed }
        : active.sent ? { cmd: "jog_keepalive", axis }
          : { cmd: "jog_increment", axis, speed: active.speed, distance: active.distance };
      active.sent = true;
      const id = send(command, (reply) => {
        if (reply.type === "error" && phase === "moving") {
          onAlarm(t("Odrzucono JOG: ", "JOG rejected: ") + String(reply.message || t("błąd", "error")));
          stop(t("Brama odrzuciła JOG", "The gateway rejected JOG"));
        }
      });
      if (id === null) stop(t("Błąd wysyłania JOG", "Cannot send JOG"));
    }
    pulse();
    if (active && timer === null) {
      onEvent("info", "JOG", "START " + axis + " " +
        (direction > 0 ? "+" : "−") + " " + magnitude + " " + unit(axis) +
        (distance === null ? t(" · ciągły", " · continuous") : t(" · krok ", " · step ") + distance + " " + incrementUnit.textContent));
      timer = setInterval(pulse, INTERVAL_MS);
    }
  }
  function button(axis, direction) {
    const node = document.createElement("button");
    node.type = "button";
    node.className = "jog-button";
    node.textContent = direction < 0 ? "−" : "+";
    node.disabled = true;
    node.setAttribute("aria-label", "Jog " + axis + " " + (direction < 0 ? "minus" : "plus"));
    node.setAttribute("aria-keyshortcuts", "Space Enter");
    node.addEventListener("pointerdown", (event) => start(event, axis, direction));
    for (const eventName of ["pointerup", "pointercancel", "lostpointercapture"]) {
      node.addEventListener(eventName, (event) => {
        if (active && active.key === null && active.pointerId === event.pointerId) {
          stop(t("Zwolnienie przycisku JOG", "JOG button released"));
        }
      });
    }
    // Only the focused JOG button handles keys; typing in a field never starts movement.
    node.addEventListener("keydown", (event) => {
      if (event.key !== " " && event.key !== "Enter") return;
      event.preventDefault();
      if (event.repeat || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      if (!node.disabled) start(event, axis, direction, true);
    });
    node.addEventListener("keyup", (event) => {
      if (event.key !== " " && event.key !== "Enter") return;
      event.preventDefault();
      if (active && active.node === node && active.key === event.key) {
        stop(t("Zwolnienie klawisza JOG", "JOG key released"));
      }
    });
    node.addEventListener("blur", () => {
      if (active && active.node === node && active.key !== null) stop(t("Utrata fokusu przycisku JOG", "JOG button lost focus"));
    });
    node.addEventListener("pointerenter", () => { if (!active) units(axis); });
    node.addEventListener("focus", () => { if (!active) units(axis); });
    return node;
  }
  function onState(state) {
    stopPending = Array.isArray(state?.jog_stop_pending) && state.jog_stop_pending.length > 0;
    if (stopPending && phase === "idle") fault(t("Brama zgłasza niepotwierdzony stop jogu.", "The gateway reports an unconfirmed jog stop."));
    if (phase === "stopping" && stopAcked && !stopPending) {
      reason = "";
      indicate("idle");
    }
    if (active && (!mayJog(active.axis) || !ready())) stop(t("Zmiana stanu maszyny", "Machine state changed"));
  }
  function onLost() {
    if (active || phase === "stopping") {
      clearTimer();
      active = null;
      fault(t("Połączenie utracone przed potwierdzeniem zatrzymania JOG.", "Connection lost before the JOG stop was confirmed."));
    }
  }
  function canStart() { return phase === "idle"; }
  function isActive() { return Boolean(active); }
  slider.addEventListener("input", () => {
    units(active?.axis || "X");
    if (active) stop(t("Zmiana prędkości podczas JOG", "Speed changed during JOG"));
  });
  increment.addEventListener("change", () => {
    if (active) stop(t("Zmiana przyrostu podczas JOG", "Increment changed during JOG"));
    onChange();
  });
  window.addEventListener("blur", () => stop(t("Utrata fokusu okna", "Window lost focus")));
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) stop(t("Ukrycie karty", "Tab hidden"));
  });
  window.addEventListener("pagehide", () => stop(t("Zamknięcie karty", "Tab closed")));
  function refreshLanguage() {
    units(unitAxis);
    renderStatus();
  }
  refreshLanguage();
  return { button, start, stop, retryStop, onState, onLost, canStart, isActive, units,
    refreshLanguage, getPhase: () => phase };
}
