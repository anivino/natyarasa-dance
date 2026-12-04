import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { createElement, type ReactNode } from "react";
import { afterEach, vi } from "vitest";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

// next/image and next/link need the Next.js runtime; plain elements are enough here.
vi.mock("next/image", () => ({
  default: ({
    alt,
    src,
    sizes,
    className,
  }: {
    alt: string;
    src: string;
    sizes?: string;
    className?: string;
  }) => createElement("img", { alt, className, sizes, src }),
}));

vi.mock("next/link", () => ({
  default: ({
    children,
    href,
    className,
  }: {
    children: ReactNode;
    href: string;
    className?: string;
  }) => createElement("a", { className, href }, children),
}));
