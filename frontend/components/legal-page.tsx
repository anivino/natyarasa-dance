import type { ReactNode } from "react";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { SiteFooter } from "@/components/site-footer";
import { SiteLogo } from "@/components/site-logo";
import { ThemeToggle } from "@/components/theme-toggle";
import { siteContent } from "@/lib/site-content";

type LegalPageProps = {
  title: string;
  intro: string;
  children: ReactNode;
};

/** Shared frame for the privacy notice and the cookie page. */
export function LegalPage({ title, intro, children }: LegalPageProps) {
  return (
    <main className="nsa-site">
      <nav className="nsa-nav" aria-label="Site navigation">
        <Link className="nsa-brand" href="/">
          <SiteLogo />
          <span>
            <strong>{siteContent.schoolName}</strong>
            <small>{siteContent.teacherName}</small>
          </span>
        </Link>
        <Link className="nsa-legal-back" href="/">
          <ArrowLeft size={16} />
          Back to home
        </Link>
        <ThemeToggle />
      </nav>
      <article className="nsa-legal">
        <p className="nsa-eyebrow">Legal information</p>
        <h1>{title}</h1>
        <p className="nsa-legal-updated">Last updated: {siteContent.legal.lastUpdated}</p>
        <p className="nsa-legal-intro">{intro}</p>
        {children}
      </article>
      <SiteFooter />
    </main>
  );
}
