import type { Metadata } from "next";
import Link from "next/link";
import { LegalPage } from "@/components/legal-page";

export const metadata: Metadata = {
  title: "Cookies - Natyarasa School Of Arts",
  description: "The cookies Natyarasa School Of Arts uses on this website and why.",
};

// Keep this list in step with the cookies the backend sets (backend/app/core/config.py and
// the set_cookie calls in the auth and student_portal routes). A test checks the names.
const sessionCookies = [
  {
    name: "natyarasa_student_session",
    setWhen: "When a student or parent signs in to the Student Portal.",
    purpose: "Keeps you signed in while you use the portal.",
  },
  {
    name: "natyarasa_admin_session",
    setWhen: "When school staff sign in to the admin area.",
    purpose: "Keeps staff signed in while they manage the school.",
  },
];

export default function CookiesPage() {
  return (
    <LegalPage
      intro="Cookies are small files a website stores on your device. This page lists the ones we use. We use no analytics or advertising cookies."
      title="Cookies"
    >
      <h2>The short version</h2>
      <p>
        Browsing this website does not set any cookies of ours. The only cookies we use are
        strictly necessary ones: they keep you signed in to the Student Portal or admin area,
        or protect the website from misuse. UK law (the Privacy and Electronic Communications
        Regulations) does not require consent for strictly necessary cookies, which is why you
        are not shown a cookie banner. We do not use local storage or similar technologies.
      </p>

      <h2>Cookies we set</h2>
      {sessionCookies.map((cookie) => (
        <section className="nsa-legal-card" key={cookie.name}>
          <h3>
            <code>{cookie.name}</code>
          </h3>
          <dl>
            <dt>Set</dt>
            <dd>{cookie.setWhen}</dd>
            <dt>Purpose</dt>
            <dd>{cookie.purpose}</dd>
            <dt>Lasts</dt>
            <dd>Up to 8 hours, or until you sign out.</dd>
            <dt>Type</dt>
            <dd>
              Strictly necessary. It can only be read by this website, not by scripts or other
              sites.
            </dd>
          </dl>
        </section>
      ))}

      <h2>Cookies set by our network provider</h2>
      <p>
        This website is delivered through Cloudflare, which protects it from automated attacks.
        To tell real visitors from bots, Cloudflare may set a security cookie such as{" "}
        <code>__cf_bm</code> (expires after 30 minutes without activity) or{" "}
        <code>cf_clearance</code>. These are strictly necessary and are not used to track you
        or show you advertising.
      </p>

      <h2>Other websites</h2>
      <p>
        The video previews in our gallery are images loaded from YouTube; loading them does not
        set cookies through this website. If you follow a link to YouTube, Instagram or
        WhatsApp, those services set their own cookies under their own policies.
      </p>

      <h2>Controlling cookies</h2>
      <p>
        You can block or delete cookies in your browser settings. If you block ours, the public
        website still works, but you will not be able to stay signed in to the Student Portal.
      </p>

      <h2>If this changes</h2>
      <p>
        If we ever add cookies that are not strictly necessary, for example to measure visits
        or embed video players, we will update this page and ask for your consent before
        setting them.
      </p>
      <p>
        For how we handle personal information more generally, see our{" "}
        <Link href="/privacy">privacy notice</Link>.
      </p>
    </LegalPage>
  );
}
