import { captureNode, fields, localPivot, matchingRows, observationEdge, readCaptures, selectorId } from "./evidence.mjs";

const byId = id => document.getElementById(id);
const seedPicker = byId("seed");
const fieldPicker = byId("fields");
const recordList = byId("rows");
const status = byId("status");
let graph;
let captures;

function element(tag, text, className) {
  const item = document.createElement(tag);
  item.textContent = text;
  if (className) item.className = className;
  return item;
}

function timeWindow(attribute) {
  const format = (value, options) => new Intl.DateTimeFormat("en-GB", {
    timeZone: "UTC", ...options,
  }).format(new Date(value));
  const date = { day: "numeric", month: "short", year: "numeric" };
  const time = { hour: "2-digit", minute: "2-digit", hourCycle: "h23" };
  const start = format(attribute.first_seen, date);
  const end = format(attribute.last_seen, date);
  return start + " · " + format(attribute.first_seen, time) + "–" +
    (start === end ? "" : end + " · ") + format(attribute.last_seen, time);
}

function inspect(row) {
  for (const button of recordList.children) {
    button.setAttribute("aria-pressed", String(button.value === row.attribute.uuid));
  }
  const details = document.createElement("dl");
  for (const [label, value] of [["Event UUID", row.capture.id], ["Attribute UUID", row.attribute.uuid]]) {
    const entry = document.createElement("dd");
    entry.append(element("code", value));
    details.append(element("dt", label), entry);
  }
  byId("detail").replaceChildren(element("span", row.capture.title, "caption"), details);
}

function renderRecords(rows, selected) {
  byId("field-name").textContent = fields.get(selected.type);
  byId("value").textContent = selected.value;
  byId("count").textContent = rows.length === 1 ? "1 record" : rows.length + " records";
  recordList.replaceChildren();
  for (const row of rows) {
    const button = element("button", "", "row");
    button.value = row.attribute.uuid;
    const summary = element("span", "");
    summary.append(element("strong", row.capture.domain), element("small", timeWindow(row.attribute)));
    const marker = element("span", "›", "mark");
    marker.setAttribute("aria-hidden", "true");
    button.append(summary, marker);
    button.addEventListener("click", () => inspect(row));
    recordList.append(button);
  }
  inspect(rows.find(row => row.attribute.uuid === selected.uuid));
}

async function showPivot(seed, selected) {
  seedPicker.disabled = true;
  for (const button of fieldPicker.children) {
    button.disabled = true;
    button.setAttribute("aria-pressed", String(button.value === selected.uuid));
  }
  const rows = matchingRows(captures, selected);
  renderRecords(rows, selected);
  const valueNode = {
    id: selectorId(selected),
    data: { role: "value", label: fields.get(selected.type), type: selected.type, value: selected.value },
    x: 0, y: 0, fx: 0, fy: 0,
  };
  const seedRows = rows.filter(row => row.capture.id === seed.id);
  graph?.destroy();
  const host = byId("graph");
  host.replaceChildren();
  try {
    graph = new Pivotick(host, {
      nodes: [captureNode(seed, "seed", -148, 0), valueNode],
      edges: seedRows.map(observationEdge),
    }, {
      UI: { mode: "static" },
      simulation: { enabled: false, useWorker: false },
      render: {
        zoomAnimation: false,
        nodeTypeAccessor: node => node.getData().role,
        nodeStyleMap: {
          seed: { shape: "circle", color: "#183f50", size: 17 },
          value: { shape: "hexagon", color: "#bc6324", size: 20 },
          match: { shape: "square", color: "#168376", size: 15 },
        },
        defaultNodeStyle: {
          text: node => node.getData().label, textColor: "#173a44", textFontSize: 12,
          textTruncate: false, textVerticalShift: -1.6, strokeColor: "#ffffff",
        },
        defaultEdgeStyle: { strokeColor: "#6f928e", strokeWidth: 2, curveStyle: "straight" },
      },
      callbacks: {
        onNodeClick: (_event, node) => {
          const row = rows.find(item => item.capture.id === node.id);
          if (row) inspect(row);
        },
      },
    });
    await new Promise(resolve => graph.on("ready", resolve));
    graph.pivots.register(localPivot(captures, seed));
    const result = await graph.pivots.run("recorded-value", [graph.getMutableNode(valueNode.id)]);
    if (result.status !== "ingested") throw new Error("Pivot ended with status " + result.status);
    fitGraph();
    status.textContent = "";
  } catch (error) {
    status.textContent = "Could not draw the graph. " + error.message;
  } finally {
    seedPicker.disabled = false;
    for (const button of fieldPicker.children) button.disabled = false;
  }
}

// Keep the longest domain label inside the viewport, including on narrow screens.
function fitGraph() {
  const host = byId("graph");
  graph?.renderer.fitAndCenter(Math.min(1.35, host.clientWidth / 480, host.clientHeight / 240));
}

new ResizeObserver(fitGraph).observe(byId("graph"));

function chooseSeed() {
  const seed = captures.find(capture => capture.id === seedPicker.value);
  const previousType = fieldPicker.querySelector('[aria-pressed="true"]')?.dataset.type;
  fieldPicker.replaceChildren();
  for (const attribute of seed.attributes) {
    const button = element("button", fields.get(attribute.type));
    button.value = attribute.uuid;
    button.dataset.type = attribute.type;
    button.addEventListener("click", () => showPivot(seed, attribute));
    fieldPicker.append(button);
  }
  showPivot(seed, seed.attributes.find(attribute => attribute.type === previousType) ?? seed.attributes[0]);
}

async function start() {
  const response = await fetch("../misp-3-pivot.json");
  if (!response.ok) throw new Error("Training export returned HTTP " + response.status);
  captures = readCaptures(await response.json());
  for (const capture of captures) seedPicker.add(new Option(capture.domain, capture.id));
  seedPicker.addEventListener("change", chooseSeed);
  chooseSeed();
}

start().catch(error => { status.textContent = "Could not load the training export. " + error.message; });
