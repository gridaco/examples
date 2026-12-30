const origin = "https://grida.co";

export const site = {
  origin,
  basePath: "/examples",
  media: "https://examples.grida.co",
  home: origin + "/home",
  docs: origin + "/docs",
  cliInstall: origin + "/docs/cli#install",
  downloads: origin + "/downloads",
  contact: origin + "/contact",
  privacy: origin + "/privacy",
  terms: origin + "/terms",
  repository: "https://github.com/gridaco/examples",
} as const;

export function canonical(path = "") {
  return site.origin + site.basePath + path;
}

// Pruning checks the deployment directly, independently of the main site's rewrites.
export function standalone(path = "") {
  return "https://grida-examples.vercel.app" + site.basePath + path;
}
