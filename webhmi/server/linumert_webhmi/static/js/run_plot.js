/*
SPDX-License-Identifier: GPL-2.0-or-later
Model-Author: Codex
*/
"use strict";

const $ = (id) => document.getElementById(id);

function plot(svg, series, elapsed, num, symmetric = false, peak = null) {
  svg.replaceChildren();
  const points = series.flatMap((s) => s.points);
  if (!points.length) return;
  const xmax = Math.max(elapsed || 0, ...points.map((p) => p[0]), .001);
  let low = Math.min(...points.map((p) => p[1]), peak?.value_mm ?? Infinity);
  let high = Math.max(...points.map((p) => p[1]), peak?.value_mm ?? -Infinity);
  if (symmetric) { high = Math.max(Math.abs(low), Math.abs(high), .001); low = -high; }
  const margin = Math.max((high - low) * .06, .0001);
  low -= margin; high += margin;
  const x = (t) => 72 + 700 * t / xmax;
  const y = (v) => 190 - 170 * (v - low) / (high - low);
  function node(name, attrs, text = null) {
    const element = document.createElementNS(svg.namespaceURI, name);
    for (const [key, value] of Object.entries(attrs)) element.setAttribute(key, String(value));
    if (text !== null) element.textContent = text;
    svg.append(element); return element;
  }
  node("path", {d: "M72 20V190H772", class: "report-axis"});
  node("text", {x: 4, y: 24}, num(high));
  node("text", {x: 4, y: 190}, num(low));
  node("text", {x: 72, y: 215}, "0 s");
  node("text", {x: 700, y: 215}, num(xmax, 2) + " s");
  if (symmetric) node("path", {d: "M72 " + y(0) + "H772", class: "report-axis"});
  for (const s of series) {
    const group = node("g", {class: "report-series " + s.style});
    for (const [t, v] of s.points) {
      const circle = document.createElementNS(svg.namespaceURI, "circle");
      circle.setAttribute("cx", x(t)); circle.setAttribute("cy", y(v));
      circle.setAttribute("r", "1.4"); group.append(circle);
    }
  }
  if (peak) node("circle", {cx: x(peak.t), cy: y(peak.value_mm), r: 4,
                          class: "report-peak"});
}

export function createRunPlots(text, num) {
  let report = null;
  function redraw() {
    if (!report) return;
    const axis = $("jobReportAxis").value;
    const points = report.trajectory;
    const series = (key, style) => ({style, points: points.map((r) => [r.t, r.axes[axis][key]])});
    plot($("jobPositionPlot"), [series("commanded", "commanded"), series("actual", "actual")],
         report.time.elapsed_s, num);
    const peak = report.axes[axis].following_error.peak;
    plot($("jobErrorPlot"), [series("following_error", "error")], report.time.elapsed_s, num, true, peak);
    $("jobReportPeak").textContent = text("Oś ", "Axis ") + axis +
      text(" · maksimum w pełnym zapisie: ", " · full-recording maximum: ") +
      num(report.axes[axis].following_error.max_abs_mm) + text(" mm · czas ", " mm · time ") +
      num(peak?.t, 3) + text(" s · linia ruchu ", " s · motion line ") +
      (peak?.motion_line ?? text("brak danych", "no data"));
  }
  $("jobReportAxis").addEventListener("change", redraw);
  return {clear() {
    report = null; $("jobReportPlots").hidden = true;
    $("jobReportAlarms").replaceChildren();
    $("jobReportTiming").textContent = "";
  }, show(value) {
    report = value; $("jobReportPlots").hidden = false;
    $("jobPositionPlot").setAttribute("aria-label", text("Pozycja zadana i rzeczywista w czasie",
      "Commanded and actual position over time"));
    $("jobErrorPlot").setAttribute("aria-label", text("Różnica pozycji NML w czasie",
      "NML position difference over time"));
    $("jobReportQuality").textContent = report.quality.samples + text(" próbek NML · widok ", " NML samples · showing ") +
      report.trajectory.length + text(" punktów · najdłuższy odstęp ", " points · longest gap ") +
      num(report.quality.max_gap_s, 3) + text(
        " s. Czas od Start, współrzędne maszyny [mm]. Punkty pochodzą z zapisu bez interpolacji. " +
        "Maksima i RMS obejmują cały zapis, a kryterium ustalenia trzy ostatnie próbki.",
        " s. Time since Start, machine coordinates [mm]. Recorded points are shown without interpolation. " +
        "Maxima and RMS cover the full recording. The settling criterion uses the final three samples.");
    $("jobReportTiming").textContent = report.time.comparison_available
      ? text("Czas bez pauz minus dolna granica modelu: ", "Time excluding pauses minus model lower bound: ") +
        num(report.time.excess_over_lower_bound_s, 2) + " s (" +
        num(report.time.excess_over_lower_bound_percent, 2) + "%)."
      : text("Porównanie czasu całego programu niedostępne dla tego wyniku lub niepełnego zapisu.",
        "Full-program timing comparison is unavailable for this outcome or incomplete recording.");
    $("jobReportAlarms").replaceChildren();
    const alarms = [...report.alarms, ...report.controller_errors];
    for (const alarm of alarms.slice(0, 200)) {
      const li = document.createElement("li");
      li.textContent = num(alarm.observed_at_s, 3) + text(" s · ruch N", " s · motion N") +
        (alarm.motion_line ?? "?") + text(" · odczyt N", " · read N") + (alarm.line ?? "?") + " · " +
        (alarm.code || "LinuxCNC") + " · " + alarm.text;
      $("jobReportAlarms").append(li);
    }
    if (!alarms.length) $("jobReportAlarms").textContent =
      text("Brak alarmów w zapisanych próbkach.", "No alarms in the recorded samples.");
    if (alarms.length > 200) $("jobReportAlarms").append(
      text("Pozostałe zdarzenia są w raporcie JSON.", "See the report JSON for the remaining events."));
    redraw();
  }};
}
