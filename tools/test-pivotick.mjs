import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";
import { localPivot, matchingRows, observationEdge, readCaptures, selectorId } from "../book/examples/pivotick/evidence.mjs";

const file = new URL("../book/examples/misp-3-pivot.json", import.meta.url);
const bundle = JSON.parse(await readFile(file, "utf8"));
const captures = readCaptures(bundle);
const [a, b, c] = captures;
const seedAttribute = type => a.attributes.find(attribute => attribute.type === type);

for (const [field, expected] of [
  ["favicon-mmh3", [a, b, c]], ["dom-hash", [a, b]], ["cookie", [a, b]], ["ip-dst", [a, c]],
]) {
  test("starting at A, " + field + " finds the expected records and graph edges", () => {
    const selected = seedAttribute(field);
    const rows = matchingRows(captures, selected);
    assert.deepEqual(rows.map(row => row.capture.domain), expected.map(capture => capture.domain));
    const provider = localPivot(captures, a);
    const data = provider.fetch([{ getData: () => selected }]);
    assert.deepEqual(data.nodes.map(node => node.id), expected.slice(1).map(capture => capture.id));
    assert.deepEqual(data.edges, rows.slice(1).map(observationEdge));
    for (const [i, edge] of data.edges.entries()) {
      const source = bundle.response.find(record => record.Event.uuid === edge.from).Event;
      const raw = [...source.Attribute, ...source.Object.flatMap(object => object.Attribute)];
      const original = raw.find(attribute => attribute.uuid === edge.id);
      assert.equal(edge.from, expected[i + 1].id);
      assert.equal(edge.to, selectorId(selected));
      assert.equal(edge.data.sourceEvent, source.uuid);
      assert.equal(edge.data.attributeUuid, original.uuid);
      assert.equal(edge.data.firstSeen, original.first_seen);
      assert.equal(edge.data.lastSeen, original.last_seen);
    }
  });
}

test("a different field or a case change cannot match the selected cookie name", () => {
  const cookie = seedAttribute("cookie");
  const differentField = { ...c, attributes: [{ ...cookie, type: "dom-hash" }] };
  const rows = matchingRows([a, b, differentField], cookie);
  assert.deepEqual(rows.map(row => row.capture.id), [a.id, b.id]);
  assert.deepEqual(matchingRows(captures, { type: "cookie", value: cookie.value.toUpperCase() }), []);
  assert.notEqual(selectorId(cookie), selectorId({ type: "url", value: cookie.value }));
});

test("a second copy of the same training event does not add evidence", () => {
  const copy = { response: [...bundle.response, bundle.response[0]] };
  assert.deepEqual(readCaptures(copy), captures);
});

test("C's cookie is a singleton and yields no additional graph node", () => {
  const selected = c.attributes.find(attribute => attribute.type === "cookie");
  const result = localPivot(captures, c).fetch([{ getData: () => selected }]);
  assert.deepEqual(result, { nodes: [], edges: [] });
});

test("two attributes in one matching capture retain separate edges to the same value", () => {
  const selected = seedAttribute("dom-hash");
  const first = b.attributes.find(attribute => attribute.type === selected.type);
  const second = { ...first, uuid: "3024f94a-21f9-4fda-a519-9cc9f103e765" };
  const repeated = { ...b, attributes: [...b.attributes, second] };
  const result = localPivot([a, repeated], a).fetch([{ getData: () => selected }]);
  assert.deepEqual(result.nodes.map(node => node.id), [b.id]);
  assert.deepEqual(result.edges.map(edge => edge.id), [first.uuid, second.uuid]);
});
