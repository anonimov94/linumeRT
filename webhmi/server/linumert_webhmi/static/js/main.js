/*
SPDX-License-Identifier: GPL-2.0-or-later
Model-Author: ChatGPT
*/
"use strict";

import { allowed } from "./interlocks.js";
import { createConnection } from "./connection.js";
import { createJog } from "./jog.js";
import { createDRO } from "./dro.js";
import { initScene } from "./scene.js";
import { diffState } from "./events.js";
import { createLog } from "./log.js";
import { createJobs } from "./jobs.js";
import { bindLanguage } from "./language.js";
import { toolDataText } from "./tool_data.js";

const $ = (id) => document.getElementById(id);
const language = bindLanguage(document);
const FRESH_MS = 500;
const LOST_MS = 2000;
const DOUBLE_RESET_MS = 600;
const controls = [...document.querySelectorAll("[data-cmd], [data-mode]")];
let state = null;
let receivedAt = 0;
let version = -1;
let haveConnected = false;
let jog;
let dro;
let jobs;
const journal = createLog(language.text);
let stateReceipts = [];
let lastReset = 0;
let lastAckMs = null;
let telemetryWasFresh = false;
let previousLinkStatus = "";
let linkText = ["ROZŁĄCZONO", "DISCONNECTED"];
let bannerText = [$("banner").textContent.trim(),
  "Connect to the gateway in simulation mode. The panel is not a safety system."];
let sentToolRequest = null;
let resultText = ["Brak wysłanych poleceń.", "No commands sent."];

function refreshDiagnostics() {
  const now = Date.now();
  stateReceipts = stateReceipts.filter((time) => now - time < 1000);
  journal.metrics(stateReceipts.length, age(), lastAckMs);
  journal.lamps(state, connection.ready(), fresh(), jog.getPhase());
}

function result(pl, kind = "", en = pl) {
  resultText = [pl, en];
  language.render($("commandResult"), ...resultText);
  $("commandResult").className = "command-result " + kind;
}
function banner(pl, en = pl) {
  bannerText = [pl, en];
  language.render($("banner"), ...bannerText);
}
function age() { return receivedAt ? Math.max(0, Date.now() - receivedAt) : Infinity; }
function fresh() { return connection.ready() && age() <= FRESH_MS; }
function rights() {
  const rules = allowed(state, { connected: connection.ready(), fresh: fresh() }, language.text);
  if (accessRole === "operator" || rolePending) {
    const reason = language.text("Zmiana offsetu detalu wymaga roli technologa.",
      "Changing the work offset requires the technologist role.");
    rules.work_zero = rules.probe = { ok: false, reason };
  }
  return rules;
}
function access(key) {
  return rights()[key] ?? { ok: false, reason: language.text("Polecenie nieobsługiwane", "Unsupported command") };
}
function setButton(button, rule) {
  button.disabled = !rule.ok;
  button.title = rule.ok ? "" : rule.reason;
  const hint = button.querySelector(".interlock-reason");
  if (hint) hint.textContent = rule.ok ? "" : rule.reason;
}
function updateControls() {
  const connected = connection.ready();
  const pending = state?.manual_m6;
  $("manualToolChange").hidden = !pending || !fresh() || Boolean(state?.gateway_error);
  if (pending) {
    if (pending.tool === 0) {
      language.render($("manualToolPrompt"), "Wyjmij narzędzie i potwierdź opróżnienie wrzeciona.",
        "Remove the tool and confirm that the spindle is empty.");
    } else {
      language.render($("manualToolPrompt"), "Załóż narzędzie T" + pending.tool + " i potwierdź wymianę.",
        "Install tool T" + pending.tool + " and confirm the change.");
    }
  }
  const info = pending?.info;
  $("manualToolData").hidden = !info;
  if (info) language.render($("manualToolData"), ...toolDataText(info));
  const requested = $("manualToolChange").hidden || sentToolRequest === pending?.id;
  $("manualToolCancel").disabled = requested;
  $("manualToolConfirm").disabled = requested || Boolean(state?.drive_fault_axes?.length);
  const rules = rights();
  for (const button of controls) {
    const key = button.dataset.mode ? "mode:" + button.dataset.mode : button.dataset.cmd;
    setButton(button, rules[key]);
  }
  const mdi = rules.mdi;
  $("mdiText").disabled = $("mdiSend").disabled = !mdi.ok;
  $("mdiText").title = mdi.ok ? "" : mdi.reason;
  $("mdiSend").title = mdi.ok ? "" : mdi.reason;
  const mdiHint = $("mdiSend").querySelector(".interlock-reason");
  mdiHint.textContent = mdi.ok ? "" : mdi.reason;
  const open = rules.open;
  $("programSelect").disabled = !open.ok;
  setButton($("programOpen"), open.ok && !$("programSelect").value
    ? { ok: false, reason: language.text("Wybierz plik programu", "Select a program file") } : open);
  const probe = rules.probe;
  for (const id of ["probeAxis", "probeDirection", "probeDistance", "probeValue"]) {
    $(id).disabled = !probe.ok;
  }
  setButton($("probeRun"), probe);
  const jogRule = rules.jog;
  const needsHoming = $("jogIncrement").value !== "continuous" && state?.all_homed !== true;
  const jogOK = jogRule.ok && !needsHoming && (jog.canStart() || jog.isActive());
  let jogReason = jogRule.reason;
  if (jogRule.ok && needsHoming) {
    jogReason = language.text("Przyrost JOG wymaga bazowania wszystkich osi", "Home all axes before incremental JOG");
  } else if (jogRule.ok && !jogOK) {
    jogReason = language.text("Oczekiwanie na potwierdzenie JOG STOP", "Waiting for JOG stop confirmation");
  }
  dro.jogButtons(jogOK, jogReason);
  $("jogLockReason").textContent = jogReason;
  $("connect").disabled = connection.isOpening();
  $("disconnect").disabled = !connection.isOpening();
  $("connect").firstChild.data = haveConnected && connection.hasToken()
    ? language.text("Połącz ponownie", "Reconnect") : language.text("Połącz", "Connect");
  if (state?.hmi_hal === true) {
    language.render($("alarmResetHint"),
      "Reset raz: alarmy, których przyczyna ustała. Dwa razy szybko: potwierdzenie E-STOP " +
      "w zatrzasku HAL — otwarty obwód safety nadal blokuje maszynę.",
      "Press Reset once to clear alarms whose cause is gone. Press twice quickly to acknowledge " +
      "E-STOP through the HAL latch. An open safety circuit keeps the machine inhibited.");
  } else {
    language.render($("alarmResetHint"),
      "Reset kasuje alarmy, których przyczyna ustała. E-STOP potwierdza się zatrzaskiem w HAL, nie z tego ekranu.",
      "Reset clears alarms whose cause is gone. Acknowledge E-STOP through the HAL latch outside this screen.");
  }
  dro.freshness(age(), connected);
  const emptyAlarm = $("alarmRows").querySelector(".alarm-none");
  if (emptyAlarm) language.render(emptyAlarm, "Brak aktywnych alarmów.", "No active alarms.");
  refreshDiagnostics();
}
function renderAlarms(items) {
  const list = $("alarmRows");
  const alarms = Array.isArray(items) ? items.slice(0, 3) : [];
  list.replaceChildren();
  if (!alarms.length) {
    const li = document.createElement("li");
    li.className = "alarm-none";
    language.render(li, "Brak aktywnych alarmów.", "No active alarms.");
    list.appendChild(li);
  }
  for (const alarm of alarms) {
    const li = document.createElement("li");
    const code = document.createElement("strong");
    code.textContent = String(alarm.code ?? "?");
    const message = document.createElement("span");
    const original = String(alarm.text ?? "");
    if (typeof alarm.text_en === "string") language.render(message, original, alarm.text_en);
    else message.textContent = original;
    li.append(code, " ", message, alarm.count > 1 ? " (×" + alarm.count + ")" : "");
    list.appendChild(li);
  }
  document.querySelector(".alarm-strip").classList.toggle("active", alarms.length > 0);
}
function renderProgramPlaceholder(hasPrograms) {
  const empty = $("programSelect").options[0];
  if (hasPrograms) language.render(empty, "— wybierz plik —", "— select a file —");
  else language.render(empty, "— brak plików —", "— no files —");
}
function renderPrograms(items) {
  const select = $("programSelect");
  const names = Array.isArray(items) ? items.map(String) : [];
  const current = [...select.options].map((option) => option.value).filter(Boolean);
  renderProgramPlaceholder(names.length > 0);
  if (names.join("\n") === current.join("\n")) return;
  const chosen = select.value;
  select.replaceChildren(select.options[0]);
  for (const name of names) {
    const option = document.createElement("option");
    option.value = option.textContent = name;
    select.appendChild(option);
  }
  if (names.includes(chosen)) select.value = chosen;
}
function send(command, onReply = null) {
  const id = connection.send(command, onReply);
  if (id === null) result("Nie wysłano polecenia: brak aktywnego WebSocket.", "error",
    "Command not sent: no active WebSocket.");
  return id;
}
function execute(command) {
  const key = command.cmd === "mode" ? "mode:" + command.mode : command.cmd;
  const rule = access(key);
  if (!rule.ok) {
    result(language.text("Zablokowano ", "Blocked ") + key + ": " + rule.reason, "error");
    journal.add("warn", language.text("BLOKADA", "BLOCKED"), key + ": " + rule.reason);
    return;
  }
  // STOP i E-STOP wysyłamy bez opóźniania przez inne polecenia.
  if (command.cmd === "stop" || command.cmd === "estop") {
    send(command);
    jog.stop(language.text("Polecenie zatrzymania operatora", "Operator stop command"));
    if (command.cmd === "stop") jog.retryStop();
  } else {
    jog.stop(language.text("Zmiana polecenia operatora", "Operator command changed"));
    send(command);
  }
}
let accessRole = null;
let accessResult = "ok";
let rolePending = false;
const roleNames = { operator: ["Operator", "Operator"],
  technolog: ["Technolog", "Technologist"], serwis: ["Serwis", "Service"] };
const roleResults = {
  ok: ["", ""], denied: [" · Odmowa logowania", " · Sign-in denied"],
  busy: [" · Weryfikacja PIN jest zajęta", " · PIN verification is busy"],
  unavailable: [" · Baza PIN niedostępna", " · PIN database unavailable"],
};

function renderRole() {
  $("roleForm").hidden = !Object.hasOwn(roleNames, accessRole);
  if ($("roleForm").hidden) return;
  const [pl, en] = roleNames[accessRole];
  const [resultPl, resultEn] = roleResults[accessResult];
  language.render($("roleStatus"), "Rola karty: " + pl + resultPl, "Tab role: " + en + resultEn);
  $("roleLogin").disabled = rolePending;
  $("roleLogout").disabled = rolePending || accessRole === "operator";
}

function changeRole(command) {
  if (rolePending || $("roleForm").hidden) return;
  rolePending = connection.send(command, (reply) => {
    rolePending = false;
    accessRole = reply.role;
    accessResult = Object.hasOwn(roleResults, reply.code) ? reply.code : "unavailable";
    renderRole();
    updateControls();
  }) !== null;
  renderRole();
  updateControls();
}

$("roleForm").addEventListener("submit", (event) => {
  event.preventDefault();
  const pin = $("rolePin").value;
  $("rolePin").value = "";
  changeRole({ cmd: "role_login", role: $("roleSelect").value, pin });
});
$("roleLogout").addEventListener("click", () => changeRole({ cmd: "role_logout" }));

const connection = createConnection({
  text: language.text,
  onStatus(text, online, english) {
    jobs?.setOnline(online);
    linkText = [text, english];
    language.render($("connectionStatus"), ...linkText);
    $("connectionStatus").className = "status-tag " + (online ? "online" : "offline");
    if (text !== previousLinkStatus) {
      if (online) journal.add("info", language.text("ŁĄCZE", "LINK"),
        language.text("Połączono i uwierzytelniono WebSocket", "WebSocket connected and authenticated"));
      else if (english === "CONNECTING") journal.add("info", language.text("ŁĄCZE", "LINK"),
        language.text("Łączenie z bramą", "Connecting to the gateway"));
      previousLinkStatus = text;
    }
    updateControls();
  },
  onState(next, nextVersion, access) {
    accessRole = access?.role ?? null;
    renderRole();
    if (!next.read_only) journal.appendAll(diffState(state, next, language.text));
    state = next;
    receivedAt = Date.now();
    stateReceipts.push(receivedAt);
    if (!telemetryWasFresh && !state.read_only) journal.add("info", language.text("TELEMETRIA", "TELEMETRY"),
      language.text("Dane aktualne", "Data is current"));
    telemetryWasFresh = true;
    version = nextVersion;
    document.body.classList.toggle("report-viewer", state.read_only === true);
    if (state.read_only === true) {
      jobs?.update(state);
      updateControls();
      banner("Przeglądanie raportów offline. Sterowanie maszyną jest niedostępne.",
        "Offline report viewer. Machine controls are unavailable.");
      return;
    }
    dro.render(state, version);
    jobs?.update(state);
    renderAlarms(state.alarms);
    renderPrograms(state.programs);
    jog.onState(state);
    updateControls();
    if (Array.isArray(state.jog_stop_pending) && state.jog_stop_pending.length) {
      banner("UWAGA: brama zgłasza zatrzymanie JOG oczekujące na potwierdzenie.",
        "Warning: the gateway is still waiting for JOG stop confirmation.");
    } else if (state.gateway_error) {
      banner("Błąd odczytu bramy. Sterowanie ruchem zablokowane.",
        "Cannot read the gateway state. Motion controls are blocked.");
    } else {
      banner("Brama online. Panel WebHMI nie zastępuje sprzętowego E-STOP i watchdog HAL.",
        "Gateway online. WebHMI does not replace the hardware E-STOP or HAL watchdog.");
    }
  },
  onReply(reply, command, latencyMs) {
    const cmd = command ?? "id=" + String(reply.id ?? "?");
    const refusal = reply.type === "error" && reply.message != null
      ? language.text(String(reply.message), String(reply.message_en ?? reply.message)) : null;
    journal.add(reply.type === "error" ? "alarm" : "info", language.text("POLECENIE", "COMMAND"),
      (reply.type === "error" ? "ERROR " : "ACK ") + cmd + " (#" + String(reply.id ?? "?") +
      ")" + (Number.isFinite(latencyMs) ? " " + Math.round(latencyMs) + " ms" : "") +
      (reply.type === "error" ? ": " + (refusal ?? language.text("błąd", "error")) : ""));
    if (reply.type === "ack" && Number.isFinite(latencyMs)) lastAckMs = latencyMs;
    if (reply.type === "error") {
      const message = language.text("ODRZUCONO [", "REJECTED [") + (command ?? reply.id ?? "?") + "]: " +
        (refusal ?? language.text("Nieznany błąd", "Unknown error"));
      result(message, "error");
      banner(message);
      if (jog.isActive()) jog.stop(language.text("Odmowa bramy", "Gateway refusal"));
    } else if (command && command !== "jog" && command !== "jog_keepalive") {
      const reference = "[" + command + "] ID " + reply.id;
      result("POTWIERDZONO " + reference, "ok", "ACKNOWLEDGED " + reference);
    }
    updateControls();
  },
  onDisconnect(message) {
    accessRole = null;
    accessResult = "ok";
    rolePending = false;
    $("rolePin").value = "";
    renderRole();
    journal.add("warn", language.text("ŁĄCZE", "LINK"), language.text("Rozłączono: ", "Disconnected: ") + message);
    telemetryWasFresh = false;
    receivedAt = 0;
    sentToolRequest = null;
    jog.onLost();
    result(message + language.text(" — sprawdź fizyczny stan maszyny.", " — check the physical machine state."), "error");
    banner("BRAK POŁĄCZENIA. DRO NIEAKTUALNE. Nie potwierdzono stanu ruchu.",
      "DISCONNECTED. DRO IS STALE. Motion state is unconfirmed.");
    updateControls();
  },
  onError(message) {
    journal.add("alarm", language.text("KLIENT", "CLIENT"), message);
    result(message, "error"); banner(message);
  },
});
for (const [element, cmd] of [
  ["manualToolConfirm", "tool_confirm"], ["manualToolCancel", "tool_cancel"],
]) {
  $(element).addEventListener("click", () => {
    const pending = state?.manual_m6;
    if (!pending || $(element).disabled || !fresh()) return;
    sentToolRequest = pending.id;
    if (send({ cmd, tool_request_id: pending.id }, (reply) => {
      if (reply.type === "error" && sentToolRequest === pending.id) sentToolRequest = null;
      updateControls();
    }) === null) sentToolRequest = null;
    updateControls();
  });
}
jobs = createJobs((path, options) => connection.request(path, options), language);
jog = createJog({
  send, language,
  ready: () => connection.ready(),
  mayJog: (axis) => {
    const rule = access("jog");
    return rule.ok && ($("jogIncrement").value === "continuous" || state?.all_homed === true) &&
      Array.isArray(state?.axes) &&
      state.axes.some((a) => a.name === axis && !a.limit_hit);
  },
  onAlarm(message) {
    journal.add("alarm", "JOG", message);
    result("ALARM: " + message, "error"); banner("ALARM: " + message);
  },
  onEvent(level, source, text) { journal.add(level, source, text); },
  onChange() { updateControls(); },
});
dro = createDRO(jog, () => jog.stop(language.text("Zmiana konfiguracji osi", "Axis configuration changed")), language);

const mdiHint = document.createElement("span");
mdiHint.className = "interlock-reason";
mdiHint.setAttribute("aria-hidden", "true");
$("mdiSend").appendChild(mdiHint);
for (const button of controls) {
  const hint = document.createElement("span");
  hint.className = "interlock-reason";
  hint.setAttribute("aria-hidden", "true");
  button.appendChild(hint);
  button.addEventListener("click", () => {
    const command = button.dataset.mode
      ? { cmd: "mode", mode: button.dataset.mode }
      : { cmd: button.dataset.cmd };
    if (command.cmd === "reset") {
      // D37: drugi Reset w ciągu DOUBLE_RESET_MS potwierdza E-STOP w zatrzasku HAL (brama z --hal).
      const now = Date.now();
      if (now - lastReset <= DOUBLE_RESET_MS) command.double = true;
      lastReset = command.double ? 0 : now;
    }
    if (button.dataset.axis) command.axis = button.dataset.axis;
    execute(command);
  });
}
$("programSelect").addEventListener("change", updateControls);
$("probeRun").addEventListener("click", () => {
  const distance = Number($("probeDistance").value);
  const value = Number($("probeValue").value);
  if (!(distance > 0 && distance <= 100) || !Number.isFinite(value)) {
    result("Sonda: droga 1–100 mm i skończona współrzędna styku.", "error",
      "Probing: enter a travel of 1–100 mm and a finite contact coordinate.");
    return;
  }
  execute({ cmd: "probe", axis: $("probeAxis").value, direction: Number($("probeDirection").value),
    probe_distance: distance, probe_value: value });
});
$("programOpen").addEventListener("click", () => {
  const name = $("programSelect").value;
  if (!name) {
    result("Program: wybierz plik z listy.", "error", "Program: select a file from the list.");
    return;
  }
  execute({ cmd: "open", name });
});
$("connect").addEventListener("click", () => {
  const entered = $("token").value;
  if (connection.connect(entered)) {
    haveConnected = true;
    $("token").value = "";
  }
});
$("disconnect").addEventListener("click", () => {
  jog.stop(language.text("Rozłączenie na żądanie operatora", "Disconnect requested by the operator"));
  connection.close(language.text("Operator rozłączył panel", "The operator disconnected the panel"));
});
$("token").addEventListener("keydown", (event) => {
  if (event.key === "Enter") { event.preventDefault(); $("connect").click(); }
});
$("mdiForm").addEventListener("submit", (event) => {
  event.preventDefault();
  if (!access("mdi").ok) {
    result("MDI: " + access("mdi").reason, "error");
    journal.add("warn", language.text("BLOKADA", "BLOCKED"), "MDI: " + access("mdi").reason);
    return;
  }
  const text = $("mdiText").value.trim();
  if (!text || text.length > 200 || /[\r\n\x00-\x1f]/.test(text)) {
    result("MDI: jedna niepusta linia, maks. 200 znaków.", "error",
      "MDI: one non-empty line, max. 200 characters.");
    journal.add("warn", language.text("BLOKADA", "BLOCKED"),
      language.text("MDI: niepoprawne polecenie", "MDI: invalid command"));
    return;
  }
  jog.stop(language.text("Wysyłanie MDI", "Sending MDI"));
  send({ cmd: "mdi", text });
});

const watch = setInterval(() => {
  const currentAge = age();
  if (connection.ready()) {
    if (currentAge > FRESH_MS && telemetryWasFresh) {
      telemetryWasFresh = false;
      journal.add("warn", language.text("TELEMETRIA", "TELEMETRY"),
        language.text("NIEAKTUALNE: ", "STALE: ") + Math.round(currentAge) + " ms");
    }
    if (currentAge > FRESH_MS) {
      jog.stop(language.text("Telemetria starsza niż 500 ms", "Telemetry older than 500 ms"));
      const ageMs = Math.round(currentAge);
      banner("NIEAKTUALNA TELEMETRIA (" + ageMs + " ms). JOG ZABLOKOWANY.",
        "STALE TELEMETRY (" + ageMs + " ms). JOG IS BLOCKED.");
    }
    if (currentAge > LOST_MS) {
      jog.stop(language.text("Brak stanu dłużej niż 2 sekundy", "No state for over 2 seconds"));
      connection.close(language.text("Brak telemetrii przez ponad 2 sekundy", "No telemetry for over 2 seconds"));
    }
  } else if (connection.isOpening() && connection.ageFromOpen() > LOST_MS) {
    connection.close(language.text("Brak pierwszego stanu bramy przez ponad 2 sekundy", "No first gateway state for over 2 seconds"));
  }
  updateControls();
}, 100);

window.addEventListener("pagehide", () => {
  clearInterval(watch);
  jog.stop(language.text("Zamknięcie karty", "Tab closed"));
  connection.close(language.text("Zamknięcie karty", "Tab closed"));
});
$("operatorLanguage").addEventListener("change", () => {
  if (!state?.read_only) renderAlarms(state?.alarms);
  renderProgramPlaceholder($("programSelect").options.length > 1);
  journal.refreshLanguage();
  jog.refreshLanguage();
  jobs.refreshReportLanguage();
  renderRole();
  language.render($("connectionStatus"), ...linkText);
  language.render($("banner"), ...bannerText);
  language.render($("commandResult"), ...resultText);
  updateControls();
});
initScene(() => state);
language.render($("connectionStatus"), ...linkText);
language.render($("banner"), ...bannerText);
language.render($("commandResult"), ...resultText);
renderProgramPlaceholder(false);
updateControls();
