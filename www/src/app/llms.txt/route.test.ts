import { expect, test } from "bun:test";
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
