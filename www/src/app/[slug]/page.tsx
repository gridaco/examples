import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft, ArrowRight, ArrowUpRight, Download } from "lucide-react";
import { site } from "../../../site.config";
import { FilmViewer } from "../../components/film-viewer";
import { InitCommand } from "../../components/init-command";
import { films } from "../../lib/films";
import { pageMetadata } from "../../lib/metadata";

type Props = { params: Promise<{ slug: string }> };
export const dynamicParams = false;

export function generateStaticParams() {
  return films.map(({ slug }) => ({ slug }));
}

async function filmFor({ params }: Props) {
  const { slug } = await params;
  return films.find((film) => film.slug === slug) ?? notFound();
}

export async function generateMetadata(props: Props) {
  const film = await filmFor(props);
  return pageMetadata(`${film.title} — Grida Examples`, film.description, film.poster, "/" + film.slug);
}

export default async function Detail(props: Props) {
  const film = await filmFor(props);
  const next = films[(films.indexOf(film) + 1) % films.length];
  return (
    <main id="main" className="wrap page">
      <Link className="mb-7 inline-flex items-center gap-2 text-sm text-muted hover:text-ink" href="/">
        <ArrowLeft size={16} aria-hidden /> All examples
      </Link>
      <div className="grid items-start gap-10 lg:grid-cols-[1.85fr_1fr] xl:gap-16">
        <FilmViewer key={film.slug} title={film.title} video={film.video}
          captions={film.captions} images={film.images} poster={film.poster} />
        <article className="min-w-0 max-w-2xl lg:pt-2">
          <p className="text-sm text-muted">Film · {film.category} · {film.duration} · {film.fps} fps{film.silent && " · Silent"}</p>
          <h1 className="mt-3 text-[clamp(2.4rem,3.6vw,3.5rem)]">{film.title}</h1>
          {film.name !== film.title && <p className="mt-4 font-medium">{film.name}</p>}
          <p className="mt-3 leading-relaxed text-muted">{film.description}</p>
          <div className="mt-6 flex flex-wrap items-center gap-x-4 gap-y-3">
            <a className="button" href={film.download}>
              <Download size={16} aria-hidden /> Download project
            </a>
            <span className="text-sm text-muted">ZIP · {film.size}</span>
          </div>
          <p className="mt-3 text-sm leading-relaxed text-muted">
            Unzip and open <code className="wrap-anywhere text-ink">{film.entrypoint}</code> in Grida Film.
          </p>
          <div className="mt-5 flex flex-wrap items-center justify-between gap-2 text-sm font-medium">
            Or run in a terminal
            <a className="inline-flex items-center gap-1 hover:underline" href={site.cliInstall}>
              Install Grida CLI <ArrowUpRight size={15} aria-hidden />
            </a>
          </div>
          <InitCommand key={film.slug} command={film.initCommand} />
          <p className="mt-2 text-xs leading-relaxed text-muted">
            If <code>grida --help</code> doesn’t list <code>init</code>, use the ZIP.
          </p>
          <div className="mt-5 flex flex-wrap items-center gap-x-5 gap-y-2">
            <a className="inline-flex items-center gap-1 text-sm font-medium hover:underline" href={film.source}>
              View source <ArrowUpRight size={15} aria-hidden />
            </a>
            <a className="inline-flex items-center gap-1 text-sm font-medium hover:underline" href={film.instructions}>
              Build from source <ArrowUpRight size={15} aria-hidden />
            </a>
          </div>
          <h2 className="mt-9 border-t border-line pt-7 text-lg font-semibold tracking-tight">How it works</h2>
          <p className="mt-2 text-[15px] leading-relaxed text-muted">{film.technique}</p>
          <h2 className="mt-6 text-lg font-semibold tracking-tight">Try it</h2>
          <p className="mt-2 text-[15px] leading-relaxed text-muted">{film.experiment}</p>
        </article>
      </div>
      <Link href={`/${next.slug}`} className="mt-16 flex items-center justify-end gap-3 border-t border-line pt-6 font-medium">
        <span className="text-sm text-muted">Next example</span> {next.title} <ArrowRight size={18} aria-hidden />
      </Link>
    </main>
  );
}
