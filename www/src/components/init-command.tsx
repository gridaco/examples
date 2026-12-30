"use client";

import { useEffect, useRef, useState } from "react";
import { Check, Copy } from "lucide-react";

export function InitCommand({ command }: { command: string }) {
  const code = useRef<HTMLElement>(null);
  const [status, setStatus] = useState<"idle" | "copied" | "manual">("idle");

  useEffect(() => {
    if (status !== "copied") return;
    const timer = setTimeout(() => setStatus("idle"), 2000);
    return () => clearTimeout(timer);
  }, [status]);

  async function copy() {
    try {
      await navigator.clipboard.writeText(command);
      setStatus("copied");
    } catch {
      if (code.current) window.getSelection()?.selectAllChildren(code.current);
      setStatus("manual");
    }
  }

  return (
    <div className="mt-2">
      <div className="flex items-center gap-2 rounded-lg border border-line bg-neutral-50 py-1 pr-1 pl-3">
        <code ref={code} className="flex-1 text-[13px] leading-5 text-balance wrap-anywhere select-all">
          {command}
        </code>
        <button type="button" onClick={copy} aria-label="Copy command" title="Copy command"
          className="grid size-9 shrink-0 place-items-center rounded-md text-muted hover:bg-neutral-200 hover:text-ink">
          {status === "copied" ? <Check size={16} className="text-green-700" aria-hidden /> : <Copy size={16} aria-hidden />}
        </button>
      </div>
      <p role="status" className={status === "manual" ? "mt-2 text-sm" : "sr-only"}>
        {status === "copied" && "Command copied."}
        {status === "manual" && "Couldn’t copy automatically. Copy the command manually."}
      </p>
    </div>
  );
}
