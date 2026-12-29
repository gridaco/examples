import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { standalone } from "../../../site.config";
import { films } from "../../lib/films";

export const dynamic = "force-static";

export function GET() {
  const guide = readFileSync(resolve(process.cwd(), "..", "llms.txt"), "utf8");
  const links = films.map(({ title, slug, description }) =>
    `- [${title}](${standalone("/" + slug)}) — ${description}`
  );
  return new Response([guide.trimEnd(), "", "## Film examples", "", ...links, ""].join("\n"), {
    headers: { "Content-Type": "text/plain; charset=utf-8" },
  });
}
