"use client";

import { FormEvent, useState } from "react";
import Image from "next/image";
import Link from "next/link";
import {
  ArrowRight,
  Award,
  BookOpenCheck,
  CalendarDays,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  GraduationCap,
  Instagram,
  Mail,
  MapPin,
  Menu,
  MessageCircle,
  Music2,
  Phone,
  Play,
  ShieldCheck,
  Sparkles,
  Star,
} from "lucide-react";
import { ChatWidget } from "@/components/chat-widget";
import { SiteFooter } from "@/components/site-footer";
import { SiteLogo } from "@/components/site-logo";
import { siteContent } from "@/lib/site-content";

const navItems = [
  ["Home", "#home"],
  ["About Us", "#about"],
  ["Dance Courses", "#courses"],
  ["Time Table", "#timetable"],
  ["Performances & Recognition", "#performances"],
  ["Contact Us", "#contact"],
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

// Gallery cards have a fixed height (230px on small screens, up to 320px) and take their
// width from the photo's own shape.
function galleryCardSizes(photo: Photo) {
  const ratio = photo.width / photo.height;
  return `(max-width: 760px) ${Math.ceil(230 * ratio)}px, ${Math.ceil(320 * ratio)}px`;
}

// The performance stack shows each photo whole inside a 4:3 frame (1:1 on phones), so a
// portrait photo only fills part of the frame's width.
function stackPhotoSizes(photo: Photo) {
  return photo.width >= photo.height
    ? "(max-width: 820px) 92vw, 720px"
    : "(max-width: 680px) 64vw, 400px";
}

export default function HomePage() {
  const [tilt, setTilt] = useState({ x: 0, y: 0 });
  const [openFaq, setOpenFaq] = useState(0);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [enquiryStatus, setEnquiryStatus] = useState("");
  const [activePerformance, setActivePerformance] = useState(0);

  const galleryPhotoLoop = [...siteContent.gallery, ...siteContent.gallery];
  const galleryVideoLoop = [...siteContent.videos, ...siteContent.videos];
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
      setEnquiryStatus("Please add an email or phone number and try again.");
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
          <Menu size={20} />
        </button>
        <div className={mobileOpen ? "nsa-nav-links open" : "nsa-nav-links"}>
          {navItems.map(([label, href]) => (
            <a href={href} key={label} onClick={() => setMobileOpen(false)}>
              {label}
            </a>
          ))}
          <Link className="nsa-admin-link" href="/login">
            <ShieldCheck size={15} />
            Admin
          </Link>
          <Link className="nsa-admin-link" href="/student">
            Student Portal
          </Link>
        </div>
      </nav>

      <section className="nsa-hero" id="home">
        <div className="nsa-hero-copy">
          <p className="nsa-eyebrow">Indian classical dance school</p>
          <h1>{siteContent.heroTitle}</h1>
          <h2>{siteContent.heroSubtitle}</h2>
          <p>{siteContent.heroDescription}</p>
          <div className="nsa-hero-actions">
            <a className="nsa-primary-action" href="#contact">
              Join a Class
              <ArrowRight size={17} />
            </a>
            <a className="nsa-secondary-action" href="#courses">
              View Courses
            </a>
            <a className="nsa-secondary-action" href="#contact">
              Contact Us
            </a>
          </div>
          <div className="nsa-stat-row" aria-label="School highlights">
            {siteContent.highlights.map(([value, label]) => (
              <div key={label}>
                <strong>{value}</strong>
                <span>{label}</span>
              </div>
            ))}
          </div>
        </div>
        <div
          className="nsa-hero-stage"
          onMouseMove={(event) => {
            const rect = event.currentTarget.getBoundingClientRect();
            const x = ((event.clientX - rect.left) / rect.width - 0.5) * 10;
            const y = ((event.clientY - rect.top) / rect.height - 0.5) * -10;
            setTilt({ x, y });
          }}
          onMouseLeave={() => setTilt({ x: 0, y: 0 })}
          style={{
            transform: `perspective(1200px) rotateX(${tilt.y}deg) rotateY(${tilt.x}deg)`,
          }}
        >
          <div className="nsa-temple-arch" aria-hidden="true" />
          <Image
            alt={siteContent.heroImage.alt}
            className="nsa-hero-photo"
            fill
            priority
            sizes={portraitFrameSizes(1170)}
            src={siteContent.heroImage.src}
          />
          <div className="nsa-floating-card nsa-card-top">
            <Sparkles size={16} />
            <span>Tradition</span>
          </div>
          <div className="nsa-floating-card nsa-card-bottom">
            <Music2 size={16} />
            <span>Performance excellence</span>
          </div>
        </div>
      </section>

      <section className="nsa-section nsa-about" id="about">
        <div className="nsa-section-heading">
          <p className="nsa-eyebrow">About Us</p>
          <h2>Discover the Teacher</h2>
        </div>
        <div className="nsa-about-grid">
          <div className="nsa-about-portrait">
            <Image
              alt={siteContent.aboutImage.alt}
              fill
              sizes={portraitFrameSizes(930)}
              src={siteContent.aboutImage.src}
            />
          </div>
          <div className="nsa-glass-panel nsa-about-copy">
            <h3>{siteContent.teacherName}</h3>
            <p>
              A dedicated Indian classical dancer and teacher, Anisha Sundaram brings depth,
              precision, and artistry to every student journey across Bharatanatyam and Kathak.
            </p>
            <div className="nsa-check-grid">
              {siteContent.teacherHighlights.map((item) => (
                <span key={item}>
                  <Award size={17} />
                  {item}
                </span>
              ))}
            </div>
            <div className="nsa-qualification-row">
              {siteContent.qualifications.map((item) => (
                <strong key={item}>
                  <GraduationCap size={18} />
                  {item}
                </strong>
              ))}
            </div>
          </div>
        </div>
      </section>

      <section className="nsa-section nsa-gallery" id="gallery">
        <div className="nsa-section-heading">
          <p className="nsa-eyebrow">Gallery</p>
          <h2>Anisha&apos;s performances and featured videos</h2>
        </div>
        <div className="nsa-gallery-showcase" aria-label="Anisha gallery photos and videos">
          <div className="nsa-gallery-lane">
            <div>
              <span>Photos</span>
              <strong>Performance stills</strong>
            </div>
            <div className="nsa-gallery-marquee" aria-label="Photo gallery carousel">
              <div className="nsa-gallery-track">
                {galleryPhotoLoop.map((photo, index) => (
                  <article
                    className="nsa-photo-stack-card"
                    key={`${photo.image}-${index}`}
                    style={{ aspectRatio: `${photo.width} / ${photo.height}` }}
                  >
                    <span className="nsa-card-glow" aria-hidden="true" />
                    <Image
                      alt={photo.alt}
                      fill
                      sizes={galleryCardSizes(photo)}
                      src={photo.image}
                    />
                    <div>
                      <Sparkles size={15} />
                      <strong>{photo.title}</strong>
                    </div>
                  </article>
                ))}
              </div>
            </div>
          </div>
          <div className="nsa-gallery-lane">
            <div>
              <span>Videos</span>
              <strong>Featured recordings</strong>
            </div>
            <div className="nsa-gallery-marquee reverse" aria-label="Video gallery carousel">
              <div className="nsa-gallery-track">
                {galleryVideoLoop.map((video, index) => (
                  <a
                    className="nsa-video-stack-card"
                    href={video.url}
                    key={`${video.url}-${index}`}
                    rel="noreferrer"
                    target="_blank"
                  >
                    <span className="nsa-card-glow" aria-hidden="true" />
                    <span
                      className="nsa-video-thumb"
                      style={{ backgroundImage: `url("${video.thumbnail}")` }}
                    >
                      <Play size={28} />
                    </span>
                    <div>
                      <strong>{video.title}</strong>
                      <p>{video.description}</p>
                    </div>
                  </a>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="nsa-section nsa-courses" id="courses">
        <div className="nsa-section-heading">
          <p className="nsa-eyebrow">Dance Courses</p>
          <h2>Classical training paths with clear progression</h2>
        </div>
        <div className="nsa-course-grid">
          {siteContent.courses.map((course, index) => (
            <article className="nsa-course-card" key={course.title}>
              <span className="nsa-course-number">0{index + 1}</span>
              <BookOpenCheck size={26} />
              <h3>{course.title}</h3>
              <p>{course.description}</p>
              <strong>{course.accent}</strong>
            </article>
          ))}
        </div>
      </section>

      <section className="nsa-section nsa-timetable" id="timetable">
        <div className="nsa-section-heading">
          <p className="nsa-eyebrow">Time Table</p>
          <h2>Three terms per year</h2>
        </div>
        <div className="nsa-term-grid">
          {siteContent.terms.map((term) => (
            <article className="nsa-term-card" key={term.title}>
              <CalendarDays size={24} />
              <h3>{term.title}</h3>
              <strong>{term.dates}</strong>
              <p>{term.focus}</p>
            </article>
          ))}
        </div>
        <div className="nsa-holiday-band">
          <span>Holiday notes</span>
          {siteContent.holidays.map((holiday) => (
            <strong key={holiday}>{holiday}</strong>
          ))}
        </div>
        <p className="nsa-fee-note">{siteContent.feeNote}</p>
      </section>

      <section className="nsa-section nsa-coming-soon" id="performances">
        <div>
          <p className="nsa-eyebrow">Performances & Recognition</p>
          <h2>Stage work, recognitions, and memories</h2>
          <p>
            Celebrating Natyarasa students through stage performances, class milestones, cultural
            programmes, and recognition of their progress in classical dance.
          </p>
          <div className="nsa-recognition-list">
            {siteContent.recognitions.map((recognition) => (
              <span key={recognition}>
                <Star size={16} />
                {recognition}
              </span>
            ))}
          </div>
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
            <strong>{currentPerformance.title}</strong>
          </div>
          <div className="nsa-stack-controls">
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
              <ChevronLeft size={20} />
            </button>
            <span>
              {activePerformance + 1} / {siteContent.performancePhotos.length}
            </span>
            <button
              aria-label="Next performance photo"
              onClick={() =>
                setActivePerformance(
                  (value) => (value + 1) % siteContent.performancePhotos.length,
                )
              }
              type="button"
            >
              <ChevronRight size={20} />
            </button>
          </div>
        </div>
      </section>

      <section className="nsa-section nsa-contact" id="contact">
        <div>
          <p className="nsa-eyebrow">Contact Us</p>
          <h2>Begin your Natyarasa journey</h2>
          <p>
            Students and parents are warmly invited to get in touch for class availability,
            suitable course guidance, term details, and joining information.
          </p>
          <div className="nsa-contact-details">
            <a href={`mailto:${siteContent.contact.email}`}>
              <Mail size={18} />
              {siteContent.contact.email}
            </a>
            <a href={`tel:${siteContent.contact.phoneHref}`}>
              <Phone size={18} />
              {siteContent.contact.phone}
            </a>
            <a href={`https://wa.me/${siteContent.contact.whatsappHref}`}>
              <MessageCircle size={18} />
              {siteContent.contact.whatsapp}
            </a>
            <a href={siteContent.contact.instagram} rel="noreferrer" target="_blank">
              <Instagram size={18} />
              @{siteContent.contact.instagramHandle}
            </a>
            <span>
              <MapPin size={18} />
              {siteContent.contact.location}
            </span>
          </div>
        </div>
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
            Send Inquiry
            <ArrowRight size={17} />
          </button>
          {enquiryStatus ? <p className="nsa-form-status">{enquiryStatus}</p> : null}
        </form>
      </section>

      <section className="nsa-section nsa-faqs" id="faqs">
        <div className="nsa-section-heading">
          <p className="nsa-eyebrow">FAQs</p>
          <h2>Questions from students and parents</h2>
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
                <ChevronDown size={18} />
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
