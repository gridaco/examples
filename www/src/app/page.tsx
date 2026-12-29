import { Gallery } from "../components/gallery";
import { cards } from "../lib/films";
import { pageMetadata } from "../lib/metadata";

const description = "Explore films made with Grida and see how they were built.";
export const metadata = pageMetadata("Examples — Grida", description, cards[0].poster);

export default function Index() {
  return (
    <main className="wrap page" id="main">
      <Gallery films={cards} description={description} />
    </main>
  );
}
