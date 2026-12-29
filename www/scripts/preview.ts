import { realpath, stat } from "node:fs/promises";
import { resolve, sep } from "node:path";
import { site } from "../site.config";

const root = await realpath(resolve(import.meta.dir, "../out"));
const port = Number(process.env.PORT ?? 3102);
const { basePath } = site;

async function findFile(relative: string) {
  for (const path of relative ? [relative, relative + ".html"] : ["index.html"]) {
    const file = await realpath(resolve(root, path)).catch(() => null);
    if (file?.startsWith(root + sep) && (await stat(file)).isFile()) return file;
  }
}

const server = Bun.serve({
  hostname: "127.0.0.1",
  port,
  async fetch(request) {
    if (!["GET", "HEAD"].includes(request.method)) {
      return new Response(null, { status: 405, headers: { Allow: "GET, HEAD" } });
    }
    const url = new URL(request.url);
    if (url.pathname === "/" || url.pathname.endsWith("/")) {
      url.pathname = url.pathname.replace(/\/+$/, "") || basePath;
      return Response.redirect(url, 308);
    }

    let path: string;
    try {
      path = decodeURIComponent(url.pathname);
    } catch {
      return new Response("Invalid path", { status: 400 });
    }
    const mounted = path === basePath || path.startsWith(basePath + "/");
    const file = mounted ? await findFile(path.slice(basePath.length + 1)) : undefined;
    const body = Bun.file(file ?? resolve(root, "404.html"));
    return new Response(request.method === "HEAD" ? null : body, {
      status: file ? 200 : 404,
      headers: {
        "Content-Type": body.type, "Content-Length": String(body.size),
        ...(file && (path.startsWith(basePath + "/registry/") || path === basePath + "/artwork.json") ? {
          "Access-Control-Allow-Origin": "*", "Cache-Control": "public, max-age=0, must-revalidate",
        } : {}),
      },
    });
  },
});
console.log(`Grida Examples preview at http://${server.hostname}:${server.port}${basePath}`);
