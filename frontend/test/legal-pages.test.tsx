import { readFileSync } from "node:fs";
import path from "node:path";
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import CookiesPage from "@/app/cookies/page";
import PrivacyPage from "@/app/privacy/page";
import { siteContent } from "@/lib/site-content";

describe("privacy notice", () => {
  it("covers the information UK GDPR requires at the point of collection", () => {
    render(<PrivacyPage />);
    const text = document.body.textContent ?? "";

    // who the controller is and how to reach them
    expect(text).toContain(siteContent.legal.controllerName);
    expect(text).toContain(siteContent.contact.email);
    // purposes and lawful bases
    expect(screen.getByRole("heading", { name: /what we collect and why/i })).toBeInTheDocument();
    expect(text).toMatch(/lawful basis/i);
    // recipients, transfers, retention
    expect(screen.getByRole("heading", { name: /who we share/i })).toBeInTheDocument();
    expect(text).toMatch(/outside the UK/i);
    expect(text).toContain(`${siteContent.legal.enquiryRetentionMonths} months`);
    // individual rights
    expect(screen.getByRole("heading", { name: /your rights/i })).toBeInTheDocument();
    for (const right of [/copy of/i, /correct/i, /delete/i, /object/i, /withdraw/i]) {
      expect(text).toMatch(right);
    }
  });

  it("explains how to complain to the school and to the ICO", () => {
    render(<PrivacyPage />);
    const text = document.body.textContent ?? "";

    // Data (Use and Access) Act 2025: complaints to the controller, acknowledged within 30 days
    expect(text).toMatch(/acknowledge.*within 30 days/i);
    expect(text).toContain("Information Commissioner");
    expect(screen.getByRole("link", { name: /ico\.org\.uk\/make-a-complaint/i })).toHaveAttribute(
      "href",
      "https://ico.org.uk/make-a-complaint/",
    );
  });
});

describe("cookie information", () => {
  it("names the cookies the backend actually sets", () => {
    const config = readFileSync(
      path.resolve(__dirname, "../../backend/app/core/config.py"),
      "utf8",
    );
    const cookieNames = [...config.matchAll(/auth_cookie_name: str = "([^"]+)"/g)].map(
      (match) => match[1],
    );
    expect(cookieNames).toHaveLength(2);

    render(<CookiesPage />);
    const text = document.body.textContent ?? "";
    for (const name of cookieNames) {
      expect(text).toContain(name);
    }
  });

  it("says that only essential cookies are used, so no consent is requested", () => {
    render(<CookiesPage />);
    const text = document.body.textContent ?? "";

    expect(text).toMatch(/no analytics or advertising cookies/i);
    expect(text).toMatch(/strictly necessary/i);
    expect(text).toMatch(/Cloudflare/);
    expect(text).toMatch(/ask for your consent before/i);
  });
});
