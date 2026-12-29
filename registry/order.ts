import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { parse } from "yaml";
import type { Entry } from "./catalog";

const orderFile = resolve(import.meta.dir, "order.yml");
const byName = new Intl.Collator("en", { sensitivity: "base" });

// Order an already validated catalog. An omitted ID still belongs to the release.
export function orderExamples<T extends Pick<Entry, "id" | "name">>(
  entries: readonly T[], order: unknown = parse(readFileSync(orderFile, "utf8")),
): T[] {
  assert(Array.isArray(order), "registry/order.yml must be a list of example IDs");
  const remaining = new Map(entries.map(entry => [entry.id, entry]));
  const seen = new Set<string>();
  const first = order.map(id => {
    assert(typeof id === "string", "Expected a string ID in registry/order.yml");
    assert(!seen.has(id), `Duplicate ID in registry/order.yml: ${id}`);
    seen.add(id);
    const entry = remaining.get(id);
    assert(entry, `Unknown ID in registry/order.yml: ${id}`);
    remaining.delete(id);
    return entry;
  });
  const rest = [...remaining.values()].sort((a, b) =>
    byName.compare(a.name, b.name) || a.id.localeCompare(b.id, "en"));
  return [...first, ...rest];
}

export function checkOrder(entries: Entry[]) {
  const expected = orderExamples(entries);
  assert.deepEqual(entries.map(entry => entry.id), expected.map(entry => entry.id),
    "Catalog order differs from registry/order.yml. Run bun run sync:gallery.");
}
