import type { MetadataRoute } from "next";
import { canonical } from "../../site.config";
import { films } from "../lib/films";

export const dynamic = "force-static";

export default function sitemap(): MetadataRoute.Sitemap {
  return [{ url: canonical() }, ...films.map(({ slug }) => ({ url: canonical("/" + slug) }))];
}
