import { expect, test } from "bun:test";
import { readFileSync } from "node:fs";
import { catalogFile, parseLocalCatalog } from "./catalog";
import { checkOrder, orderExamples } from "./order";

const entries = [
  { id: "film-a", name: "Zebra" },
  { id: "film-y", name: "Apple" },
  { id: "film-x", name: "apple" },
  { id: "film-b", name: "Blue" },
];

test("listed IDs lead, then catalog name and ID break ties independently of input order", () => {
  const order = ["film-b", "film-a"];
  const expected = [entries[3], entries[0], entries[2], entries[1]];
  expect(orderExamples(entries, order)).toEqual(expected);
  expect(orderExamples([...entries].reverse(), order)).toEqual(expected);
  expect(orderExamples(entries, [])).toEqual([entries[2], entries[1], entries[3], entries[0]]);
});

test("order.yml accepts only a list of unique published IDs", () => {
  expect(() => orderExamples(entries, { featured: [] })).toThrow("list");
  expect(() => orderExamples(entries, [42])).toThrow("string ID");
  expect(() => orderExamples(entries, ["film-a", "film-a"])).toThrow("Duplicate ID");
  expect(() => orderExamples(entries, ["film-unknown"])).toThrow("Unknown ID");
});

test("local catalog order matches order.yml without imposing local order on older snapshots", () => {
  const catalog = parseLocalCatalog(JSON.parse(readFileSync(catalogFile, "utf8")));
  checkOrder(catalog.examples);
  const reversed = parseLocalCatalog({ ...catalog, examples: [...catalog.examples].reverse() });
  if (catalog.examples.length > 1) expect(() => checkOrder(reversed.examples)).toThrow("sync:gallery");
  expect(orderExamples(reversed.examples)).toEqual(catalog.examples);
});
