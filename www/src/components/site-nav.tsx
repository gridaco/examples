import { site } from "../../site.config";

// Match the Grida and FX mark position. Links outside the static export are full navigations.
export function SiteNav() {
  return (
    <header className="wrap py-4 xl:py-8">
      <nav aria-label="Main" className="flex h-9 items-center justify-between">
        <a className="flex h-full items-center pr-4" href={site.home} aria-label="Grida home">
          <img className="size-5" src={site.basePath + "/brand/grida-mark.svg"} width="20" height="20" alt="" />
        </a>
        <a className="flex h-full items-center text-sm hover:underline" href={site.docs}>Docs</a>
      </nav>
    </header>
  );
}
