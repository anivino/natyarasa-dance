import Link from "next/link";
import { Instagram, Mail, Youtube } from "lucide-react";
import { SiteLogo } from "@/components/site-logo";
import { siteContent } from "@/lib/site-content";

type SiteFooterProps = {
  /** Where the brand links to: "#home" on the home page, "/" everywhere else. */
  homeHref?: "#home" | "/";
};

export function SiteFooter({ homeHref = "/" }: SiteFooterProps) {
  const { contact, legal, schoolName } = siteContent;
  const brand = (
    <>
      <SiteLogo />
      <span>
        <strong>{schoolName}</strong>
        <small>Classicial Indian Dance Academy</small>
      </span>
    </>
  );

  return (
    <footer className="nsa-footer">
      <div>
        {homeHref === "/" ? (
          <Link className="nsa-brand" href="/">
            {brand}
          </Link>
        ) : (
          <a className="nsa-brand" href={homeHref}>
            {brand}
          </a>
        )}
        <p>Copyright © 2026 Natyarasa School Of Arts. All rights reserved.</p>
        {/* Business identity: name, address and email must stay easy to find on every page. */}
        <p className="nsa-footer-identity">
          {legal.controllerName}
          {legal.postalAddress ? ` · ${legal.postalAddress}` : ""}
          {" · "}
          <a href={`mailto:${contact.email}`}>{contact.email}</a>
        </p>
      </div>
      <nav className="nsa-footer-legal" aria-label="Legal information">
        <Link href="/privacy">Privacy notice</Link>
        <Link href="/cookies">Cookies</Link>
      </nav>
      <div className="nsa-socials" aria-label="Social media links">
        <a aria-label="Instagram" href={contact.instagram} rel="noreferrer" target="_blank">
          <Instagram size={18} />
        </a>
        <a
          aria-label="YouTube"
          href={siteContent.videos[0].url}
          rel="noreferrer"
          target="_blank"
        >
          <Youtube size={18} />
        </a>
        <a aria-label="Email" href={`mailto:${contact.email}`}>
          <Mail size={18} />
        </a>
      </div>
    </footer>
  );
}
