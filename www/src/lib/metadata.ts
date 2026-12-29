import type { Metadata } from "next";
import { canonical, standalone } from "../../site.config";
import type { Film } from "./films";

export function pageMetadata(title: string, description: string, poster: Film["poster"], path = ""): Metadata {
  const url = canonical(path);
  const images = [{ url: new URL(poster.src, standalone()).href, alt: poster.alt, width: 1440, height: 810 }];
  return {
    title, description, alternates: { canonical: url },
    openGraph: { title, description, url, type: "website", siteName: "Grida", images },
    twitter: { card: "summary_large_image", site: "@grida_co", title, description, images },
  };
}
