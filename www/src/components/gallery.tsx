"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowUpRight, LayoutGrid, List } from "lucide-react";
import { HoverPreview } from "./hover-preview";
import type { cards } from "../lib/films";

export function Gallery({ films, description }: { films: typeof cards; description: string }) {
  const [list, setList] = useState(false);
  const [active, setActive] = useState<string | null>(null);
  return (
    <>
      <div className="mb-8 flex items-end justify-between gap-4 sm:mb-10">
        <div>
          <h1>Examples</h1>
          <p className="mt-3 text-base text-muted sm:text-lg">{description}</p>
        </div>
        <div className="hidden shrink-0 gap-0.5 rounded-xl bg-neutral-100 p-1 sm:flex" role="group" aria-label="Gallery layout">
          <button className="layout-option" aria-label="Grid view" aria-pressed={!list} onClick={() => setList(false)}>
            <LayoutGrid size={18} aria-hidden />
          </button>
          <button className="layout-option" aria-label="List view" aria-pressed={list} onClick={() => setList(true)}>
            <List size={20} aria-hidden />
          </button>
        </div>
      </div>
      <ul className={list ? "gallery rows" : "gallery"}>
        {films.map(({ slug, title, category, duration, poster, preview }, i) => (
          <li key={slug}>
            <Link className="project group" href={`/${slug}`}
              onPointerEnter={(event) => {
                if (event.pointerType === "mouse") setActive(slug);
              }}
              onPointerLeave={() => setActive(null)}
              onFocus={(event) => {
                if (event.currentTarget.matches(":focus-visible")) setActive(slug);
              }}
              onBlur={() => setActive(null)}
            >
              <div className="poster relative aspect-video overflow-hidden rounded-xl bg-neutral-100">
                <img className="size-full"
                  src={poster.src} alt={poster.alt} width="1440" height="810" loading={i < 2 ? "eager" : "lazy"} />
                {active === slug && <HoverPreview src={preview} />}
                <span className="absolute right-3 bottom-3 rounded-md bg-black/70 px-2 py-1 font-mono text-xs leading-4 text-white">
                  {duration}
                </span>
              </div>
              <div className="flex items-center justify-between gap-4">
                <div>
                  <h2 className="text-xl font-semibold tracking-tight sm:text-2xl">{title}</h2>
                  <p className="mt-1 text-sm text-muted">Film <span className="px-1 text-neutral-400">·</span> {category}</p>
                </div>
                <ArrowUpRight size={22} strokeWidth={1.7} className="motion-safe:transition-transform motion-safe:group-hover:translate-x-0.5 motion-safe:group-hover:-translate-y-0.5" aria-hidden />
              </div>
            </Link>
          </li>
        ))}
      </ul>
    </>
  );
}
