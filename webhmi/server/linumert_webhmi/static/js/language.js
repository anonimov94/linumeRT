/*
SPDX-License-Identifier: GPL-2.0-or-later
Model-Author: Codex
*/
const STORAGE_KEY = "linumert.operatorLanguage";

export function bindLanguage(doc) {
  const selector = doc.getElementById("operatorLanguage");
  // Only marked labels switch language. Text nodes preserve icons, hints and live values.
  const labels = [...doc.querySelectorAll("[data-en]")].map((element) => ({
    element, text: element.firstChild, pl: element.firstChild.data,
  }));
  const attributes = [["aria-label", "enAriaLabel"], ["placeholder", "enPlaceholder"], ["title", "enTitle"]]
    .flatMap(([name, key]) => [...doc.querySelectorAll("[data-en-" + name + "]")]
      .map((element) => ({ element, name, key, pl: element.getAttribute(name) })));
  // Messages written by render(); switching the language rewrites the ones still on the page.
  const messages = new Map();
  let language = "pl";

  function apply(value) {
    language = value === "en" ? "en" : "pl";
    selector.value = language;
    for (const { element, text, pl } of labels) {
      text.data = language === "en" ? element.dataset.en : pl;
      element.lang = language;
    }
    for (const { element, name, key, pl } of attributes) {
      element.setAttribute(name, language === "en" ? element.dataset[key] : pl);
      element.lang = language;
    }
    for (const [element, [pl, en]] of messages) {
      if (element.isConnected === false) messages.delete(element);
      else render(element, pl, en);
    }
  }

  try {
    apply(doc.defaultView.localStorage.getItem(STORAGE_KEY));
  } catch {
    apply("pl");
  }
  selector.addEventListener("change", () => {
    apply(selector.value);
    try {
      doc.defaultView.localStorage.setItem(STORAGE_KEY, language);
    } catch {
      // The active page still switches with storage disabled.
    }
  });
  const text = (pl, en) => language === "en" ? en : pl;
  function render(element, pl, en) {
    messages.set(element, [pl, en]);
    const value = text(pl, en);
    if (element.textContent !== value) element.textContent = value;
    if (element.lang !== language) element.lang = language;
  }
  return { text, render };
}
