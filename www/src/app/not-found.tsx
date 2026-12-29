import Link from "next/link";

export default function NotFound() {
  return (
    <main className="wrap page" id="main">
      <h1>Example unavailable</h1>
      <Link href="/" className="button mt-8">Browse examples</Link>
    </main>
  );
}
