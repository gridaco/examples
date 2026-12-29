"use client";

import { useEffect, useRef, useState } from "react";

// Mounted only while a card is hovered or keyboard-focused. Keep its image
// underneath until a frame actually plays, including when autoplay is blocked.
export function HoverPreview({ src }: { src: string }) {
  const ref = useRef<HTMLVideoElement>(null);
  const [playing, setPlaying] = useState(false);

  useEffect(() => {
    const video = ref.current!;
    const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
    let visible = false;
    function sync() {
      if (!visible || document.hidden || motion.matches) {
        video.pause();
        setPlaying(false);
        return;
      }
      if (!video.hasAttribute("src")) video.src = src;
      video.muted = true;
      void video.play().catch(() => {
        // The still remains available on playback failure.
      });
    }
    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      sync();
    });
    observer.observe(video);
    motion.addEventListener("change", sync);
    document.addEventListener("visibilitychange", sync);
    return () => {
      observer.disconnect();
      motion.removeEventListener("change", sync);
      document.removeEventListener("visibilitychange", sync);
      video.pause();
      video.removeAttribute("src");
      video.load();
    };
  }, [src]);

  return (
    <video ref={ref} aria-hidden muted loop playsInline preload="none"
      onPlaying={() => setPlaying(true)} onError={() => setPlaying(false)}
      className={`pointer-events-none absolute inset-0 size-full object-cover ${playing ? "opacity-100" : "opacity-0"}`} />
  );
}
