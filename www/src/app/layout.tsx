import type { Metadata } from "next";
import { SiteNav } from "../components/site-nav";
import { SiteFooter } from "../components/site-footer";
import { site } from "../../site.config";
import "./globals.css";

export const metadata: Metadata = {
  metadataBase: new URL(site.origin),
  icons: { icon: `${site.basePath}/brand/grida-mark.svg` },
  publisher: "Grida",
};

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="flex min-h-dvh flex-col font-sans antialiased">
        <a href="#main" className="sr-only focus:not-sr-only">Skip to content</a>
        <SiteNav />
        {children}
        <SiteFooter />
      </body>
    </html>
  );
}
