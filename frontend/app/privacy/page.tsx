import type { Metadata } from "next";
import Link from "next/link";
import { LegalPage } from "@/components/legal-page";
import { siteContent } from "@/lib/site-content";

export const metadata: Metadata = {
  title: "Privacy notice - Natyarasa School Of Arts",
  description:
    "How Natyarasa School Of Arts collects, uses and protects personal information.",
};

export default function PrivacyPage() {
  const { contact, legal } = siteContent;
  const emailLink = <a href={`mailto:${contact.email}`}>{contact.email}</a>;

  return (
    <LegalPage
      intro="This notice explains what personal information we collect through this website and when you contact us, why we collect it, and the rights you have over it."
      title="Privacy notice"
    >
      <h2>Who we are</h2>
      <p>
        {legal.controllerName} (&ldquo;we&rdquo;, &ldquo;us&rdquo;) is the controller of your
        personal information under UK data protection law. You can contact us about anything
        in this notice:
      </p>
      <ul>
        <li>Email: {emailLink}</li>
        <li>
          Phone or WhatsApp: <a href={`tel:${contact.phoneHref}`}>{contact.phone}</a>
        </li>
        {legal.postalAddress ? <li>Post: {legal.postalAddress}</li> : null}
        {legal.icoRegistrationNumber ? (
          <li>ICO registration number: {legal.icoRegistrationNumber}</li>
        ) : null}
      </ul>

      <h2>What we collect and why</h2>

      <h3>When you send an enquiry</h3>
      <p>
        The enquiry form asks for a name, an email address or phone number, the course you are
        interested in and your message. We use these details only to reply to you, answer your
        questions about classes and, if you wish, arrange for you or your child to join. We
        collect the same kind of information when you email, phone or message us.
      </p>
      <p>
        Lawful basis: taking steps at your request before you enrol (UK GDPR Article 6(1)(b))
        and our legitimate interest in responding to people who contact us (Article 6(1)(f)).
        You do not have to give us any information, but we cannot reply without a name and a
        way to contact you.
      </p>

      <h3>When you or your child join the school</h3>
      <p>
        If you enrol, we use the details you give us to run classes, keep attendance and
        payment records, and contact you about lessons, terms and performances. Students and
        parents can see their own records after signing in to the Student Portal.
      </p>
      <p>
        Lawful basis: performing our agreement with you (Article 6(1)(b)) and meeting our legal
        obligations, for example keeping financial records (Article 6(1)(c)).
      </p>

      <h3>When you visit this website</h3>
      <p>
        We do not use analytics, advertising or tracking tools, and we do not build profiles of
        visitors. Like every website, ours receives your IP address and basic browser details
        so that pages can be delivered and the site protected from misuse. This is handled by
        our network provider, Cloudflare. Lawful basis: our legitimate interest in running a
        secure website (Article 6(1)(f)).
      </p>
      <p>
        The video previews in the gallery are images loaded from YouTube, so your browser also
        contacts Google&rsquo;s servers when you open the home page. The cookies this website
        uses are described on our <Link href="/cookies">cookie page</Link>.
      </p>

      <h3 id="chat-assistant">When you use the chat assistant</h3>
      <p>
        The &ldquo;Ask a question&rdquo; chat on the home page answers questions using only the
        school&rsquo;s public information. What you type is sent, together with the rest of that
        conversation, to Anthropic, whose AI model Claude writes the reply. Replies are generated
        automatically and can be wrong, so please check anything important with us.
      </p>
      <p>
        We do not store chats: our website keeps no copy of what you or the assistant wrote. To
        prevent misuse, it counts messages per visitor using your IP address, held in memory for
        no more than a day. Anthropic deletes the messages within 30 days, unless it needs to
        keep them longer to enforce its usage policy or to comply with the law. Please do not
        type personal details into the chat; use the enquiry form if you would like us to reply
        about you or your child. Lawful basis: our legitimate interest in answering
        visitors&rsquo; questions (Article 6(1)(f)).
      </p>

      <h3>Photographs and videos</h3>
      <p>
        This website shows photographs and videos of classes and performances. If you or your
        child appear in one and would like it removed, tell us and we will take it down.
      </p>

      <h2>Who we share information with</h2>
      <p>
        We never sell personal information. We share it only with the service providers we need
        to run the school and this website, and only as far as they need it:
      </p>
      <ul>
        <li>
          Cloudflare, which delivers and protects this website and routes email sent to{" "}
          {contact.email};
        </li>
        <li>Microsoft, which provides our email mailbox;</li>
        <li>
          Google (YouTube), which hosts our videos and supplies the video preview images;
        </li>
        <li>
          WhatsApp and Instagram (Meta), if you choose to contact us through those services;
        </li>
        <li>Anthropic, which provides the AI model behind the chat assistant, if you use it.</li>
      </ul>
      <p>
        Enquiries and student records are stored on a server that we operate ourselves. We may
        also share information where the law requires us to.
      </p>
      <p>
        Some of these providers process information outside the UK. Where they do, the transfer
        is covered by safeguards recognised in UK data protection law, such as UK adequacy
        regulations or approved contractual clauses.
      </p>

      <h2>How long we keep information</h2>
      <ul>
        <li>
          Enquiries that do not lead to enrolment: up to {legal.enquiryRetentionMonths} months
          after our last contact with you, then deleted.
        </li>
        <li>
          Student records: while the student attends the school and for a limited period
          afterwards. Payment records are kept for as long as tax law requires.
        </li>
        <li>Sign-in sessions for the Student Portal: up to 8 hours.</li>
        <li>
          Chat assistant messages: not stored by us; deleted by Anthropic within 30 days (see
          above).
        </li>
      </ul>

      <h2>Your rights</h2>
      <p>You can ask us at any time to:</p>
      <ul>
        <li>give you a copy of the personal information we hold about you;</li>
        <li>correct information that is wrong or incomplete;</li>
        <li>delete your information;</li>
        <li>restrict how we use it, or object to our using it;</li>
        <li>send your information to you or another organisation in a portable format;</li>
        <li>
          withdraw your consent where we rely on it, for example for a photograph. Withdrawing
          consent does not affect what we did before you withdrew it.
        </li>
      </ul>
      <p>
        To use any of these rights, email {emailLink}. It is free, and we will reply within one
        month. We do not make decisions about you by automated means.
      </p>

      <h2>How to complain</h2>
      <p>
        If you are unhappy with how we have handled your personal information, please tell us
        first by emailing {emailLink} with &ldquo;Data protection complaint&rdquo; in the
        subject line. We will acknowledge your complaint within 30 days, look into it, and tell
        you the outcome without undue delay.
      </p>
      <p>
        You can also complain to the Information Commissioner&rsquo;s Office (ICO), the UK data
        protection regulator, at{" "}
        <a href="https://ico.org.uk/make-a-complaint/" rel="noreferrer" target="_blank">
          ico.org.uk/make-a-complaint
        </a>
        , by phone on 0303 123 1113, or by post to Information Commissioner&rsquo;s Office,
        Wycliffe House, Water Lane, Wilmslow, Cheshire, SK9 5AF.
      </p>

      <h2>Children</h2>
      <p>
        Many of our students are children. If you are under 18, please ask a parent or guardian
        to contact us for you. Parents and guardians can use the rights above on behalf of
        their child.
      </p>

      <h2>Changes to this notice</h2>
      <p>
        We will update this page if the way we use personal information changes. The date at
        the top shows when it was last revised.
      </p>
    </LegalPage>
  );
}
