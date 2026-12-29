import { ArrowLeft } from "lucide-react";
import { site } from "../../site.config";

export function SiteFooter() {
  return (
    <footer className="mt-auto px-4 pb-10 text-center text-muted">
      <div aria-hidden className="mx-auto mb-7 h-px max-w-6xl bg-linear-to-r from-transparent via-line to-transparent" />
      <nav aria-label="Resources" className="flex flex-wrap items-center justify-center gap-x-5 gap-y-3 text-xs">
        <a className="inline-flex items-center gap-1 font-medium text-ink" href={site.home}>
          <ArrowLeft size={14} aria-hidden /> Back to Grida
        </a>
        <a href={site.downloads}>Download</a>
        <a href={site.basePath + "/llms.txt"}>Registry guide</a>
        <a href={site.repository}>GitHub</a>
        <a href={site.contact}>Contact</a>
      </nav>
      <nav aria-label="Legal" className="mt-4 flex justify-center gap-2 text-[11px]">
        <a href={site.privacy}>Privacy</a>
        <span aria-hidden>·</span>
        <a href={site.terms}>Terms</a>
      </nav>
    </footer>
  );
}
