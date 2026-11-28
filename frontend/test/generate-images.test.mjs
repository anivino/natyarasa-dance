// @vitest-environment node
import { copyFile, mkdir, mkdtemp, readdir } from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import sharp from "sharp";
import { describe, expect, it } from "vitest";
import { generateImageVariants } from "../scripts/generate-images.mjs";

const sample = path.resolve(__dirname, "../public/images/Website color tone.jpeg"); // 1206px wide

describe("image generator", () => {
  it("writes one JPEG per width, never enlarges, and skips files that are up to date", async () => {
    const publicDir = await mkdtemp(path.join(os.tmpdir(), "nsa-images-"));
    await mkdir(path.join(publicDir, "images"));
    await copyFile(sample, path.join(publicDir, "images", "banner photo.jpeg"));
    const options = { publicDir, sourceDirs: ["images"], outputDir: "generated", widths: [128, 640, 1920] };

    const first = await generateImageVariants(options);

    expect(first).toEqual({ written: 3, skipped: 0 });
    const outDir = path.join(publicDir, "generated", "images");
    expect((await readdir(outDir)).sort()).toEqual([
      "banner photo-128.jpg",
      "banner photo-1920.jpg",
      "banner photo-640.jpg",
    ]);
    const widths = {};
    for (const width of [128, 640, 1920]) {
      const meta = await sharp(path.join(outDir, `banner photo-${width}.jpg`)).metadata();
      expect(meta.format).toBe("jpeg");
      widths[width] = meta.width;
    }
    // the 1920 file keeps the photo's own 1206px rather than being blown up
    expect(widths).toEqual({ 128: 128, 640: 640, 1920: 1206 });

    expect(await generateImageVariants(options)).toEqual({ written: 0, skipped: 3 });
  });
});
