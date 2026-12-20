"use client";

import { FormEvent, useState } from "react";
import Image from "next/image";
import Link from "next/link";
import {
  ArrowRight,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  Instagram,
  Mail,
  MapPin,
  Menu,
  MessageCircle,
  Phone,
  Play,
  ShieldCheck,
} from "lucide-react";
import { ChatWidget } from "@/components/chat-widget";
import { SiteFooter } from "@/components/site-footer";
import { SiteLogo } from "@/components/site-logo";
import { ThemeToggle } from "@/components/theme-toggle";
import { siteContent } from "@/lib/site-content";

const navItems = [
  ["Home", "#home"],
  ["About us", "#about"],
  ["Dance courses", "#courses"],
  ["Timetable", "#timetable"],
  ["Performances & recognition", "#performances"],
  ["Contact us", "#contact"],
  ["FAQs", "#faqs"],
] as const;

type Photo = { width: number; height: number };

// The hero and About photos are 3:2 landscape files shown in 4:5 portrait frames with
// object-fit: cover, so the browser has to draw them 1.875x wider than the frame
// (5/4 x 3/2). `sizes` must state that drawn width or Next.js sends a file half the
// resolution needed and the photo looks soft. The frame is capped at 560px (1050px drawn)
// below the 1240px breakpoint; `desktopWidth` is the drawn width in the two-column layout.
function portraitFrameSizes(desktopWidth: number) {
  return `(max-width: 600px) 180vw, (max-width: 1240px) 1050px, ${desktopWidth}px`;
}

// Gallery photos have a fixed height (220px on small screens, 280px otherwise) and take their
// width from the photo's own shape.
function galleryCardSizes(photo: Photo) {
  const ratio = photo.width / photo.height;
  return `(max-width: 680px) ${Math.ceil(220 * ratio)}px, ${Math.ceil(280 * ratio)}px`;
}

// The performance stack shows each photo whole inside a 4:3 frame (1:1 on phones), so a
// portrait photo only fills part of the frame's width.
function stackPhotoSizes(photo: Photo) {
  return photo.width >= photo.height
    ? "(max-width: 820px) 92vw, 720px"
    : "(max-width: 680px) 64vw, 400px";
}

export default function HomePage() {
  const [openFaq, setOpenFaq] = useState(0);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [enquiryStatus, setEnquiryStatus] = useState("");
  const [activePerformance, setActivePerformance] = useState(0);

  const currentPerformance =
    siteContent.performancePhotos[activePerformance % siteContent.performancePhotos.length];
  const performanceStack = [0, 1, 2].map(
    (offset) =>
      siteContent.performancePhotos[
        (activePerformance + offset) % siteContent.performancePhotos.length
      ],
  );

  async function submitEnquiry(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    // React clears event.currentTarget once this handler awaits, so keep the form itself.
    const formElement = event.currentTarget;
    setEnquiryStatus("Sending inquiry");
    const form = new FormData(formElement);
    const payload = Object.fromEntries(
      Array.from(form.entries())
        .map(([key, value]) => [key, String(value).trim()])
        .filter(([, value]) => value !== ""),
    );
    let response: Response;
    try {
      response = await fetch("/api/public/school/enquiries", {
        body: JSON.stringify(payload),
        headers: { "Content-Type": "application/json" },
        method: "POST",
      });
    } catch {
      setEnquiryStatus(
        `Sorry, your inquiry could not be sent. Please email ${siteContent.contact.email}.`,
      );
      return;
    }
    if (!response.ok) {
      setEnquiryStatus(
        response.status === 422 || response.status === 400
          ? "Please check your details and include an email or phone number."
          : `Sorry, your inquiry could not be sent. Please email ${siteContent.contact.email}.`,
      );
      return;
    }
    formElement.reset();
    setEnquiryStatus("Inquiry sent. The school will follow up soon.");
  }

  return (
    <main className="nsa-site">
      <nav className="nsa-nav" aria-label="Public site navigation">
        <a className="nsa-brand" href="#home" onClick={() => setMobileOpen(false)}>
          <SiteLogo />
          <span>
            <strong>{siteContent.schoolName}</strong>
            <small>Anisha Sundaram</small>
          </span>
        </a>
        <button
          aria-expanded={mobileOpen}
          aria-label="Open navigation"
          className="nsa-menu-button"
          onClick={() => setMobileOpen((value) => !value)}
          type="button"
        >
          <Menu size={18} strokeWidth={1.5} />
        </button>
        <div className={mobileOpen ? "nsa-nav-links open" : "nsa-nav-links"}>
          {navItems.map(([label, href]) => (
            <a href={href} key={label} onClick={() => setMobileOpen(false)}>
              {label}
            </a>
          ))}
          <Link className="nsa-admin-link" href="/login">
            <ShieldCheck size={16} strokeWidth={1.5} />
            Admin
          </Link>
          <Link className="nsa-admin-link" href="/student">
            Student portal
          </Link>
        </div>
        <ThemeToggle />
      </nav>

      <section className="nsa-hero" id="home">
        <div className="nsa-hero-copy">
          <p className="nsa-eyebrow">{siteContent.heroSubtitle}</p>
          <h1>{siteContent.heroTitle}</h1>
          <p>{siteContent.heroDescription}</p>
          <div className="nsa-hero-actions">
            <a className="nsa-primary-action" href="#contact">
              Join a class
              <ArrowRight size={16} strokeWidth={1.5} />
            </a>
            <a className="nsa-secondary-action" href="#courses">
              View courses
            </a>
          </div>
          <dl className="nsa-stat-row" aria-label="School highlights">
            {siteContent.highlights.map(([value, label]) => (
              <div key={label}>
                <dt>{label}</dt>
                <dd>{value}</dd>
              </div>
            ))}
          </dl>
        </div>
        <div className="nsa-hero-stage">
          <Image
            alt={siteContent.heroImage.alt}
            className="nsa-hero-photo"
            fill
            priority
            sizes={portraitFrameSizes(1170)}
            src={siteContent.heroImage.src}
          />
          <div className="nsa-temple-arch" aria-hidden="true" />
        </div>
      </section>

      <section className="nsa-section nsa-about" id="about">
        <div className="nsa-section-heading">
          <p className="nsa-eyebrow">About us</p>
          <h2>Who teaches the classes?</h2>
        </div>
        <div className="nsa-about-grid">
          <div className="nsa-about-portrait">
            <Image
              alt={siteContent.aboutImage.alt}
              fill
              sizes={portraitFrameSizes(930)}
              src={siteContent.aboutImage.src}
            />
            <div className="nsa-temple-arch" aria-hidden="true" />
          </div>
          <div className="nsa-about-copy">
            <h3>{siteContent.teacherName}</h3>
            <p>
              A dedicated Indian classical dancer and teacher, Anisha Sundaram brings depth,
              precision, and artistry to every student journey across Bharatanatyam and Kathak.
            </p>
            <ul className="nsa-check-grid">
              {siteContent.teacherHighlights.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
            <dl className="nsa-qualification-row">
              <dt>Qualifications</dt>
              {siteContent.qualifications.map((item) => (
                <dd key={item}>{item}</dd>
              ))}
            </dl>
          </div>
        </div>
      </section>

      <section className="nsa-section nsa-gallery" id="gallery">
        <div className="nsa-section-heading">
          <p className="nsa-eyebrow">Gallery</p>
          <h2>Want to see Anisha perform?</h2>
        </div>
        <div className="nsa-gallery-showcase">
          <div className="nsa-gallery-lane">
            <div className="nsa-lane-heading">
              <h3>Photos</h3>
              <span>Performance stills</span>
            </div>
            <ul className="nsa-gallery-row" aria-label="Performance photos">
              {siteContent.gallery.map((photo) => (
                <li className="nsa-photo-card" key={photo.image}>
                  <div
                    className="nsa-photo-frame"
                    style={{ aspectRatio: `${photo.width} / ${photo.height}` }}
                  >
                    <Image
                      alt={photo.alt}
                      fill
                      sizes={galleryCardSizes(photo)}
                      src={photo.image}
                    />
                  </div>
                  <span>{photo.title}</span>
                </li>
              ))}
            </ul>
          </div>
          <div className="nsa-gallery-lane">
            <div className="nsa-lane-heading">
              <h3>Videos</h3>
              <span>Featured recordings</span>
            </div>
            <ul className="nsa-gallery-row" aria-label="Featured videos">
              {siteContent.videos.map((video) => (
                <li key={video.url}>
                  <a
                    className="nsa-video-card"
                    href={video.url}
                    rel="noreferrer"
                    target="_blank"
                  >
                    <span
                      className="nsa-video-thumb"
                      style={{ backgroundImage: `url("${video.thumbnail}")` }}
                    >
                      <Play size={18} strokeWidth={1.5} />
                    </span>
                    <strong>{video.title}</strong>
                    <span>{video.description}</span>
                  </a>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </section>

      <section className="nsa-section nsa-courses" id="courses">
        <div className="nsa-section-heading">
          <p className="nsa-eyebrow">Dance courses</p>
          <h2>Which course is right for me?</h2>
        </div>
        <div className="nsa-course-grid">
          {siteContent.courses.map((course) => (
            <article className="nsa-course-card" key={course.title}>
              <h3>{course.title}</h3>
              <p>{course.description}</p>
              <strong>{course.accent}</strong>
            </article>
          ))}
        </div>
      </section>

      <section className="nsa-section nsa-timetable" id="timetable">
        <div className="nsa-section-heading">
          <p className="nsa-eyebrow">Timetable</p>
          <h2>When are the terms?</h2>
        </div>
        <div className="nsa-term-grid">
          {siteContent.terms.map((term) => (
            <article className="nsa-term-card" key={term.title}>
              <h3>{term.title}</h3>
              <strong>{term.dates}</strong>
              <p>{term.focus}</p>
            </article>
          ))}
        </div>
        <p className="nsa-holiday-band">
          <span>Holidays</span>
          {siteContent.holidays.join(", ")}
        </p>
        <p className="nsa-fee-note">
          {siteContent.feeNote} <a href="#contact">Ask about fees</a>
        </p>
      </section>

      <section className="nsa-section nsa-coming-soon" id="performances">
        <div>
          <p className="nsa-eyebrow">Performances & recognition</p>
          <h2>Where do students perform?</h2>
          <p>
            Celebrating Natyarasa students through stage performances, class milestones, cultural
            programmes, and recognition of their progress in classical dance.
          </p>
          <ul className="nsa-recognition-list">
            {siteContent.recognitions.map((recognition) => (
              <li key={recognition}>{recognition}</li>
            ))}
          </ul>
        </div>
        <div className="nsa-performance-stack" aria-label="Student performance gallery">
          <div className="nsa-stack-stage">
            {performanceStack.map((photo, index) => (
              <article
                className={`nsa-stack-card layer-${index}`}
                key={`${photo.image}-${index}`}
                aria-hidden={index !== 0}
              >
                <Image
                  alt=""
                  aria-hidden="true"
                  className="nsa-stack-backdrop"
                  fill
                  sizes="96px"
                  src={photo.image}
                />
                <Image
                  alt={index === 0 ? photo.alt : ""}
                  className="nsa-stack-photo"
                  fill
                  priority={index === 0}
                  sizes={stackPhotoSizes(photo)}
                  src={photo.image}
                />
              </article>
            ))}
          </div>
          <div className="nsa-stack-controls">
            <strong>{currentPerformance.title}</strong>
            <span>
              {activePerformance + 1} / {siteContent.performancePhotos.length}
            </span>
            <button
              aria-label="Previous performance photo"
              onClick={() =>
                setActivePerformance(
                  (value) =>
                    (value - 1 + siteContent.performancePhotos.length) %
                    siteContent.performancePhotos.length,
                )
              }
              type="button"
            >
              <ChevronLeft size={18} strokeWidth={1.5} />
            </button>
            <button
              aria-label="Next performance photo"
              onClick={() =>
                setActivePerformance(
                  (value) => (value + 1) % siteContent.performancePhotos.length,
                )
              }
              type="button"
            >
              <ChevronRight size={18} strokeWidth={1.5} />
            </button>
          </div>
        </div>
      </section>

      <section className="nsa-section nsa-contact" id="contact">
        <div>
          <p className="nsa-eyebrow">Contact us</p>
          <h2>How do I join a class?</h2>
          <p>
            Students and parents are warmly invited to get in touch for class availability,
            suitable course guidance, term details, and joining information.
          </p>
          <ul className="nsa-contact-details">
            <li>
              <a href={`mailto:${siteContent.contact.email}`}>
                <Mail size={16} strokeWidth={1.5} />
                {siteContent.contact.email}
              </a>
            </li>
            <li>
              <a href={`tel:${siteContent.contact.phoneHref}`}>
                <Phone size={16} strokeWidth={1.5} />
                {siteContent.contact.phone}
              </a>
            </li>
            <li>
              <a href={`https://wa.me/${siteContent.contact.whatsappHref}`}>
                <MessageCircle size={16} strokeWidth={1.5} />
                {siteContent.contact.whatsapp}
              </a>
            </li>
            <li>
              <a href={siteContent.contact.instagram} rel="noreferrer" target="_blank">
                <Instagram size={16} strokeWidth={1.5} />@{siteContent.contact.instagramHandle}
              </a>
            </li>
            <li>
              <span>
                <MapPin size={16} strokeWidth={1.5} />
                {siteContent.contact.location}
              </span>
            </li>
          </ul>
        </div>
        {process.env.NEXT_PUBLIC_EMAIL_ONLY === "true" ? (
          <div className="nsa-contact-form">
            <p className="nsa-wide-field">For class enquiries, include your preferred course and availability. Under 18? Please ask a parent or guardian to contact us.</p>
            <a className="nsa-primary-action nsa-wide-field" href={`mailto:${siteContent.contact.email}?subject=Class%20enquiry`}>
              Email the school <Mail size={16} />
            </a>
          </div>
        ) : (
        <form className="nsa-contact-form" onSubmit={submitEnquiry}>
          <label>
            <span>Name</span>
            <input name="student_name" required />
          </label>
          <label>
            <span>Email</span>
            <input name="contact_email" type="email" />
          </label>
          <label>
            <span>Phone</span>
            <input name="contact_phone" />
          </label>
          <label>
            <span>Course interest</span>
            <select name="interested_class" defaultValue="">
              <option value="" disabled>
                Select a course
              </option>
              {siteContent.courses.map((course) => (
                <option key={course.title}>{course.title}</option>
              ))}
            </select>
          </label>
          <label className="nsa-wide-field">
            <span>Message</span>
            <textarea name="message" rows={5} />
          </label>
          <p className="nsa-form-privacy">
            We use these details only to reply to your enquiry. If you are under 18, please ask
            a parent or guardian to contact us for you. See our{" "}
            <Link href="/privacy">privacy notice</Link>.
          </p>
          <button className="nsa-primary-action" type="submit">
            Send inquiry
            <ArrowRight size={16} strokeWidth={1.5} />
          </button>
          {enquiryStatus ? <p role="status" className="nsa-form-status">{enquiryStatus}</p> : null}
        </form>
        )}
      </section>

      <section className="nsa-section nsa-faqs" id="faqs">
        <div className="nsa-section-heading">
          <p className="nsa-eyebrow">FAQs</p>
          <h2>What else do parents ask?</h2>
        </div>
        <div className="nsa-accordion">
          {siteContent.faqs.map((faq, index) => (
            <article className={openFaq === index ? "open" : ""} key={faq.question}>
              <button
                aria-expanded={openFaq === index}
                onClick={() => setOpenFaq(openFaq === index ? -1 : index)}
                type="button"
              >
                <span>{faq.question}</span>
                <ChevronDown size={18} strokeWidth={1.5} />
              </button>
              <p>{faq.answer}</p>
            </article>
          ))}
        </div>
      </section>

      <SiteFooter homeHref="#home" />
      <ChatWidget />
    </main>
  );
}
