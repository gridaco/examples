const origin = "https://grida.co";

export const site = {
  origin,
  basePath: "/examples",
  media: "https://examples.grida.co",
  home: origin + "/home",
  docs: origin + "/docs",
  downloads: origin + "/downloads",
  contact: origin + "/contact",
  privacy: origin + "/privacy",
  terms: origin + "/terms",
  repository: "https://github.com/gridaco/examples",
} as const;

export function canonical(path = "") {
  return site.origin + site.basePath + path;
}

// The public origin also remains reachable when grida.co adds its /examples rewrite.
export function standalone(path = "") {
  return "https://grida-examples.vercel.app" + site.basePath + path;
}
