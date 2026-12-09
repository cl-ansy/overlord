"use strict";

const WORKFLOW_ID = (location.pathname.match(/^\/w\/([^/]+)\/$/) || [])[1];
const POLL_MS = 3000;
let shownVersion = null;

async function api(path) {
  const response = await fetch(path, { cache: "no-store" });
  const type = response.headers.get("Content-Type") || "";
  const body = type.startsWith("application/json") ? await response.json() : await response.text();
  if (!response.ok) throw new Error(body.error || response.statusText);
  return body;
}

function el(tag, props = {}, children = []) {
  const node = document.createElement(tag);
  for (const [name, value] of Object.entries(props)) {
    if (name === "class") node.className = value; else if (name === "text") node.textContent = value; else node.setAttribute(name, value);
  }
  for (const child of [].concat(children)) if (child) node.append(child);
  return node;
}

async function showFile(file) {
  const viewer = document.getElementById("viewer");
  document.getElementById("viewer-name").textContent = file;
  document.getElementById("viewer-text").textContent = "Loading…";
  viewer.showModal();
  try {
    document.getElementById("viewer-text").textContent = await api(`/api/w/${WORKFLOW_ID}/files/${file.split("/").map(encodeURIComponent).join("/")}`);
  } catch (error) {
    document.getElementById("viewer-text").textContent = "Could not load: " + error.message;
  }
}

async function sendCommand(action, confirmText) {
  if (confirmText && !confirm(confirmText)) return;
  const stamp = document.getElementById("stamp");
  try {
    const response = await fetch(`/api/w/${WORKFLOW_ID}/commands`, {
      method: "POST", cache: "no-store", headers: { "Content-Type": "application/json" }, body: JSON.stringify(action),
    });
    const body = await response.json();
    if (!response.ok) throw new Error(body.error || response.statusText);
    await load();
    stamp.textContent = `Queued "${body.text}" (${body.queued}). This page updates when the orchestrator acts on it.`;
  } catch (error) {
    await load();
    stamp.textContent = "Not sent: " + error.message;
  }
}

// A cell is null, a string, a list of cells, or {text, href?, file?, action?, confirm?, style?, tone?}.
function cell(value) {
  if (value == null) return null;
  if (typeof value === "string") return document.createTextNode(value);
  if (Array.isArray(value)) return el("span", { class: "cells" }, value.map(cell));
  if (value.action) {
    const button = el("button", { type: "button", text: value.text });
    button.addEventListener("click", () => sendCommand(value.action, value.confirm));
    return button;
  }
  const classes = [value.style, value.tone].filter(Boolean).join(" ");
  if (value.href) return el("a", { href: value.href, text: value.text, class: classes, target: "_blank", rel: "noopener noreferrer" });
  if (value.file) {
    const link = el("a", { href: "#", text: value.text, class: classes });
    link.addEventListener("click", (event) => { event.preventDefault(); showFile(value.file); });
    return link;
  }
  return el(value.style === "code" ? "code" : "span", { text: value.text, class: classes });
}

function counts(items) {
  return items.map((item) => el("div", { class: "count" + (item.hot ? " hot" : "") + (item.value ? "" : " zero") },
    [el("b", { text: String(item.value) }), el("span", { text: item.label })]));
}

// A section's title without its count, so it stays open across redraws when the count changes.
function sectionName(title) {
  return title.replace(/ \(\d+\)$/, "");
}

function section(spec, open) {
  const table = el("div", { class: "tablewrap" }, el("table", {}, [
    el("thead", {}, el("tr", {}, spec.columns.map((name) => el("th", { text: name })))),
    el("tbody", {}, spec.rows.map((row) => el("tr", {},
      row.cells.map((value) => el("td", { class: typeof value === "string" ? "wrap" : "" }, cell(value)))))),
  ]));
  if (spec.collapsed) {
    const details = el("details", { "data-name": sectionName(spec.title) }, [el("summary", { text: spec.title }), table]);
    details.open = open.has(sectionName(spec.title));
    return details;
  }
  return el("section", {}, [el("h2", { text: spec.title }), table]);
}

function renderWorkflow(data) {
  document.title = data.title;
  document.getElementById("title").textContent = data.title;
  shownVersion = data.version;
  document.getElementById("home").hidden = false;
  document.getElementById("stamp").textContent = data.stamp;
  const target = data.target ? `→ orchestrator, tuios session ${data.target}` : "orchestrator not started";
  document.getElementById("actions").replaceChildren(el("span", { class: "sub", text: target }), ...(data.actions || []).map(cell));
  document.getElementById("notes").replaceChildren(...data.notes.map((text) => el("div", { class: "err", text })));
  document.getElementById("counts").replaceChildren(...counts(data.counts));
  const open = new Set([...document.querySelectorAll("main details[open]")].map((node) => node.dataset.name));
  document.getElementById("main").replaceChildren(...data.sections.map((spec) => section(spec, open)));
  if (!data.target) for (const button of document.querySelectorAll("#actions button, main button")) button.disabled = true;
}

function renderOverview(data) {
  document.getElementById("stamp").textContent = "";
  document.getElementById("main").replaceChildren(el("div", { class: "cards" }, data.workflows.map((workflow) => {
    const card = el("a", { class: "card", href: `/w/${encodeURIComponent(workflow.id)}/` }, [el("h2", { text: workflow.title })]);
    if (workflow.error) card.append(el("div", { class: "err", text: workflow.error }));
    card.append(el("div", { class: "counts" }, counts(workflow.counts)));
    return card;
  })));
}

async function load() {
  try {
    if (WORKFLOW_ID) renderWorkflow(await api(`/api/w/${WORKFLOW_ID}/state`));
    else renderOverview(await api("/api/overview"));
  } catch (error) {
    document.getElementById("stamp").textContent = "Could not load: " + error.message;
  }
}

// Redraw when the store changes: after a tick, or once a command sent from here is acted on.
async function poll() {
  if (document.hidden || shownVersion === null) return;
  try {
    const { version } = await api(`/api/w/${WORKFLOW_ID}/version`);
    if (version !== shownVersion) await load();
  } catch (error) {
    document.getElementById("stamp").textContent = "Could not check for changes: " + error.message;
  }
}

document.getElementById("viewer-close").addEventListener("click", () => document.getElementById("viewer").close());
load();
if (WORKFLOW_ID) setInterval(poll, POLL_MS);
