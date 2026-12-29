"use client";

import { useRef, useState } from "react";
import { ArrowUpRight, ChevronLeft, ChevronRight, Play } from "lucide-react";
import type { Film } from "../lib/films";

type Props = Pick<Film, "title" | "video" | "captions" | "images" | "poster">;

export function FilmViewer({ title, video, captions, images, poster }: Props) {
  const player = useRef<HTMLVideoElement>(null);
  const [index, setIndex] = useState<number | null>(null);
  const [failed, setFailed] = useState(false);
  const still = index === null ? null : images[index];

  function showFrame(i: number) {
    player.current?.pause();
    setIndex((i + images.length) % images.length);
  }

  function previous() { showFrame((index ?? 0) - 1); }
  function next() { showFrame((index ?? -1) + 1); }

  return (
    <section aria-label="Film and stills" className="min-w-0">
      {/* Keep the player mounted so going back to the film preserves the playhead. */}
      <div hidden={!!still}>
        <video ref={player} className="aspect-video w-full rounded-xl bg-black"
          aria-label={`${title} — full film`} controls playsInline preload="metadata"
          poster={poster.src} crossOrigin="anonymous" src={video}
          onError={() => setFailed(true)} onLoadedMetadata={() => setFailed(false)}>
          {captions && <track kind="captions" label="English" srcLang="en" src={captions} default />}
        </video>
        {failed && (
          <p className="mt-3 text-sm" role="alert">
            The film couldn’t load.{" "}
            <button className="underline" onClick={() => player.current?.load()}>Try again</button>
          </p>
        )}
      </div>
      {still && (
        <img className="aspect-video w-full rounded-xl bg-neutral-100" src={still.src}
          width="1440" height="810" alt={still.alt} />
      )}
      <div onKeyDown={(event) => {
        if (event.key === "ArrowLeft") previous();
        if (event.key === "ArrowRight") next();
      }}>
        <div className="mt-4 flex items-center justify-between">
          <p className="text-sm text-muted" aria-live="polite">
            {still ? <>Frame {still.frame}<span className="sr-only">. {still.alt}</span></> : "Full film · 1080p"}
          </p>
          <div className="flex items-center gap-1">
            {still ? (
              <button className="mr-1 flex items-center gap-1.5 rounded-full px-3 py-2 text-sm font-medium hover:bg-neutral-100"
                onClick={() => setIndex(null)}>
                <Play size={14} fill="currentColor" aria-hidden /> Back to film
              </button>
            ) : (
              <a className="mr-1 inline-flex items-center gap-1 rounded-full px-3 py-2 text-sm font-medium hover:bg-neutral-100"
                href={video} target="_blank" rel="noopener">
                Open MP4 <ArrowUpRight size={15} aria-hidden />
              </a>
            )}
            <button className="rounded-full p-2 hover:bg-neutral-100" onClick={previous} aria-label="Previous still">
              <ChevronLeft size={19} aria-hidden />
            </button>
            <button className="rounded-full p-2 hover:bg-neutral-100" onClick={next} aria-label="Next still">
              <ChevronRight size={19} aria-hidden />
            </button>
          </div>
        </div>
        <div className="mt-3 flex gap-2 sm:gap-3">
          {images.map((image, i) => (
            <button key={image.frame} title={`Frame ${image.frame}`} className="max-w-32 min-w-0 min-h-8 rounded-md opacity-65 transition-opacity hover:opacity-100 aria-pressed:opacity-100 aria-pressed:ring-2 aria-pressed:ring-ink aria-pressed:ring-offset-2"
              onClick={() => showFrame(i)} aria-label={`Show frame ${image.frame}`} aria-pressed={index === i}>
              <img className="aspect-video w-full rounded-md" src={image.src} alt="" width="1440" height="810" />
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}
