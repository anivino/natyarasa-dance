import { existsSync, readdirSync, statSync } from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { siteContent } from "@/lib/site-content";
import { jpegSize } from "./jpeg-size";

const publicDir = path.resolve(__dirname, "../public");
const publicFile = (src: string) => path.join(publicDir, decodeURI(src));

describe("featured videos", () => {
  it("link to public YouTube watch pages, never to YouTube Studio", () => {
    for (const video of siteContent.videos) {
      expect(video.url).toBe(`https://www.youtube.com/watch?v=${video.id}`);
      expect(video.id).toMatch(/^[\w-]{11}$/);
    }
  });

  it("use the thumbnail that belongs to the same video", () => {
    for (const video of siteContent.videos) {
      expect(video.thumbnail).toBe(
        `https://img.youtube.com/vi/${video.id}/hqdefault.jpg`,
      );
    }
  });

  it("do not list the two recordings that are private on YouTube", () => {
    const ids = siteContent.videos.map((video) => video.id);
    expect(ids).not.toContain("RSfaGZ9jQnM");
    expect(ids).not.toContain("rhT2WGcXHNg");
    expect(new Set(ids).size).toBe(ids.length);
  });
});

describe("photographs", () => {
  const photos = [...siteContent.gallery, ...siteContent.performancePhotos];

  it("exist in public/ and declare their real pixel size", () => {
    for (const photo of photos) {
      const file = publicFile(photo.image);
      expect(existsSync(file), photo.image).toBe(true);
      const actual = jpegSize(file);
      expect([photo.width, photo.height], photo.image).toEqual([
        actual.width,
        actual.height,
      ]);
    }
  });

  it("serve the hero and About portraits from web-sized masters", () => {
    for (const image of [siteContent.heroImage, siteContent.aboutImage]) {
      const file = publicFile(image.src);
      expect(existsSync(file), image.src).toBe(true);
      const { width } = jpegSize(file);
      // The camera originals were 6720px / 8 MB and took ~8s to resize on the server.
      expect(width).toBeGreaterThanOrEqual(2000);
      expect(width).toBeLessThanOrEqual(3000);
      expect(statSync(file).size).toBeLessThan(1_000_000);
    }
  });
});

describe("public folder", () => {
  // Everything under public/ can be downloaded by anyone who knows the address, linked or not.
  it("holds no camera originals, only web-sized images", () => {
    const tooLarge = (readdirSync(publicDir, { recursive: true }) as string[])
      .filter((file) => /\.(jpe?g|png|webp)$/i.test(file))
      .filter((file) => statSync(path.join(publicDir, file)).size > 2_000_000);

    expect(tooLarge).toEqual([]);
  });
});
