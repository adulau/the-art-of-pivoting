// The exercise stores cookie names in "cookie" attributes and addresses in domain-ip objects.
export const fields = new Map([
  ["favicon-mmh3", "Favicon hash"],
  ["dom-hash", "DOM hash"],
  ["cookie", "Cookie name"],
  ["ip-dst", "IP address"],
]);

export function readCaptures(bundle) {
  const captures = new Map();
  for (const { Event: event } of bundle.response) {
    if (captures.has(event.uuid)) continue; // A second copy of the same training event.
    const objects = (event.Object ?? []).filter(object => object.name === "domain-ip");
    const network = objects.flatMap(object => object.Attribute);
    const domain = network.find(attribute => attribute.type === "domain")?.value;
    const attributes = [
      ...event.Attribute.filter(attribute => fields.has(attribute.type) && attribute.type !== "ip-dst"),
      ...network.filter(attribute => attribute.type === "ip-dst"),
    ];
    captures.set(event.uuid, { id: event.uuid, title: event.info, domain, attributes });
  }
  return [...captures.values()];
}

export function matchingRows(captures, selector) {
  return captures.flatMap(capture => capture.attributes
    .filter(attribute => attribute.type === selector.type && attribute.value === selector.value)
    .map(attribute => ({ capture, attribute })));
}

// Stable IDs keep capture identity, field identity and observation identity distinct.
export function selectorId(attribute) {
  return JSON.stringify([attribute.type, attribute.value]);
}

export function observationEdge({ capture, attribute }) {
  return {
    id: attribute.uuid,
    from: capture.id,
    to: selectorId(attribute),
    data: {
      relation: "recorded", sourceEvent: capture.id, attributeUuid: attribute.uuid,
      firstSeen: attribute.first_seen, lastSeen: attribute.last_seen,
    },
  };
}

export function captureNode(capture, role, x, y) {
  return { id: capture.id, data: { role, label: capture.domain }, x, y, fx: x, fy: y };
}

export function localPivot(captures, seed) {
  return {
    id: "recorded-value",
    label: "Find captures recording this value",
    appliesTo: nodes => nodes.length === 1 && nodes[0].getData().role === "value",
    autoIngest: true,
    fetch: ([node]) => {
      const rows = matchingRows(captures, node.getData()).filter(row => row.capture.id !== seed.id);
      const others = [...new Set(rows.map(row => row.capture))];
      return {
        nodes: others.map((capture, i) =>
          captureNode(capture, "match", 148, (i - (others.length - 1) / 2) * 122)),
        edges: rows.map(observationEdge),
      };
    },
  };
}
