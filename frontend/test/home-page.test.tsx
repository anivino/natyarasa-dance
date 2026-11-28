import { render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { metadata } from "@/app/layout";
import HomePage from "@/app/page";
import { SiteLogo } from "@/components/site-logo";

describe("home page legal information", () => {
  it("links to the privacy notice and cookie information from the footer", () => {
    render(<HomePage />);
    const footer = within(screen.getByRole("contentinfo"));

    expect(footer.getByRole("link", { name: "Privacy notice" })).toHaveAttribute(
      "href",
      "/privacy",
    );
    expect(footer.getByRole("link", { name: "Cookies" })).toHaveAttribute(
      "href",
      "/cookies",
    );
  });

  it("tells people how enquiry details are used before they send the form", () => {
    render(<HomePage />);
    const form = within(
      screen.getByRole("button", { name: /send inquiry/i }).closest("form") as HTMLFormElement,
    );

    expect(form.getByText(/only to reply to your enquiry/i)).toBeInTheDocument();
    expect(form.getByText(/under 18/i)).toBeInTheDocument();
    expect(form.getByRole("link", { name: /privacy notice/i })).toHaveAttribute(
      "href",
      "/privacy",
    );
  });
});

describe("school tagline", () => {
  it("spells \"Classical\" correctly on the page and in the search description", () => {
    render(<HomePage />);
    const text = document.body.textContent ?? "";

    expect(text).not.toMatch(/Classicial/);
    expect(text).toContain("Classical Indian Dance Academy by Anisha Sundaram");
    expect(within(screen.getByRole("contentinfo")).getByText("Classical Indian Dance Academy")).toBeInTheDocument();
    expect(metadata.description).toMatch(/^Classical Indian Dance Academy/);
  });
});

describe("logo", () => {
  it("shows the dancer mark from its own file, as decoration beside the written name", () => {
    const { container } = render(<SiteLogo />);

    expect(container.querySelector("img")).toHaveAttribute("src", "/logo.png");
    expect(container.firstElementChild).toHaveAttribute("aria-hidden", "true");
  });
});
