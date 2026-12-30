import { expect, test } from "bun:test";
import catalog from "../../../public/registry/v1/index.json";
import { films } from "../../lib/films";
import { GET } from "./route";

test("the guide links once to each public resource and film", async () => {
  const guide = await GET().text();
  expect(guide).not.toMatch(/grida-examples\.vercel\.app/i);
  const links = Array.from(guide.matchAll(/\]\(([^)]+)\)/g), match => match[1]);
  const paths = [
    "", "/registry/v1/index.json", "/registry/v1/schema.json", "/llms.txt",
    ...films.map(({ slug }) => "/" + slug),
  ];
  for (const path of paths) {
    const url = "https://grida.co/examples" + path;
    expect(links.filter(link => link === url)).toEqual([url]);
  }
});

test("the guide pairs each registry ID with its command and entrypoint", async () => {
  const guide = await GET().text();
  expect(guide).toContain("](https://grida.co/docs/cli#install)");
  expect(guide).toContain("grida --help");
  expect(guide).toContain("Download project");
  const sections = guide.split("\n- ");
  for (const { id, entrypoint } of catalog.examples) {
    const section = sections.find(text => text.includes(`](https://grida.co/examples/${id})`));
    expect(section).toContain(`\`grida init --example ${id}\``);
    expect(section).toContain(`\`${entrypoint}\``);
  }
});
