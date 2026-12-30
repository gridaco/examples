import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { canonical } from "../../../site.config";
import { films, repositoryRoot } from "../../lib/films";

export const dynamic = "force-static";

export function GET() {
  const guide = readFileSync(resolve(repositoryRoot, "llms.txt"), "utf8");
  const links = films.map(({ title, slug, description, initCommand, entrypoint }) =>
    `- [${title}](${canonical("/" + slug)}) — ${description}\n` +
    `  - Run \`${initCommand}\` and open \`${entrypoint}\` in the project folder.`
  );
  return new Response([guide.trimEnd(), "", "## Film examples", "", ...links, ""].join("\n"), {
    headers: { "Content-Type": "text/plain; charset=utf-8" },
  });
}
