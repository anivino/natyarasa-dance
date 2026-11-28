import { createRequire } from "node:module";
import { describe, expect, it } from "vitest";
import imageConfig from "@/lib/image-config.json";
import staticImageLoader from "@/lib/image-loader";
import { siteContent } from "@/lib/site-content";

describe("static image loader", () => {
  it("points each photo at its pre-generated file for the requested width", () => {
    expect(staticImageLoader({ src: "/performances/3.jpeg", width: 640 })).toBe(
      "/generated/performances/3-640.jpg",
    );
    expect(staticImageLoader({ src: "/images/hero-anisha-sundaram.jpg", width: 2400 })).toBe(
      "/generated/images/hero-anisha-sundaram-2400.jpg",
    );
  });

  it("encodes spaces, which would otherwise break the srcset list", () => {
    expect(staticImageLoader({ src: "/performances/performance 2.jpeg", width: 828 })).toBe(
      "/generated/performances/performance%202-828.jpg",
    );
  });

  it("leaves files that are not resized (the SVG logo, external images) untouched", () => {
    expect(staticImageLoader({ src: "/logo.svg", width: 128 })).toBe("/logo.svg");
    expect(
      staticImageLoader({ src: "https://img.youtube.com/vi/abc/hqdefault.jpg", width: 640 }),
    ).toBe("https://img.youtube.com/vi/abc/hqdefault.jpg");
  });

  it("covers every photo the site uses, so none is left without generated sizes", () => {
    const photos = [
      siteContent.heroImage.src,
      siteContent.aboutImage.src,
      ...siteContent.gallery.map((photo) => photo.image),
      ...siteContent.performancePhotos.map((photo) => photo.image),
    ];
    for (const photo of photos) {
      const folder = photo.split("/")[1];
      expect(imageConfig.sourceDirs, photo).toContain(folder);
    }
  });
});

describe("next.config.js", () => {
  // Next.js 14's on-request optimiser (/_next/image) leaves an image size hanging for every
  // later visitor if the first request for it is aborted. The site must not go back to it.
  it("serves pre-generated images through the custom loader, not the on-request optimiser", () => {
    const nextConfig = createRequire(import.meta.url)("../next.config.js");

    expect(nextConfig.images.loader).toBe("custom");
    expect(nextConfig.images.loaderFile).toBe("./lib/image-loader.ts");
    expect(nextConfig.images.deviceSizes).toEqual(imageConfig.deviceSizes);
    expect(nextConfig.images.imageSizes).toEqual(imageConfig.imageSizes);
  });
});
