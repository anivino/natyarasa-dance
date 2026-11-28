// Resizes every photo in public/images and public/performances to the widths the site asks
// for and writes them to public/generated/, where they are served as plain files.
// Runs automatically before `npm run dev` and `npm run build`.
import { mkdir, readdir, stat } from "node:fs/promises";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import sharp from "sharp";

const config = createRequire(import.meta.url)("../lib/image-config.json");
const isPhoto = (file) => /\.(jpe?g|png)$/i.test(file);

async function modifiedAt(file) {
  try {
    return (await stat(file)).mtimeMs;
  } catch {
    return null; // not generated yet
  }
}

export async function generateImageVariants({
  publicDir,
  sourceDirs = config.sourceDirs,
  outputDir = config.outputDir,
  widths = [...config.imageSizes, ...config.deviceSizes],
  quality = config.jpegQuality,
}) {
  let written = 0;
  let skipped = 0;

  for (const dir of sourceDirs) {
    const files = (await readdir(path.join(publicDir, dir), { recursive: true })).filter(isPhoto);
    for (const file of files) {
      const source = path.join(publicDir, dir, file);
      const sourceModified = await modifiedAt(source);
      const target = path.join(publicDir, outputDir, dir, file.replace(/\.[^.]+$/, ""));
      await mkdir(path.dirname(target), { recursive: true });

      await Promise.all(
        widths.map(async (width) => {
          const output = `${target}-${width}.jpg`;
          const outputModified = await modifiedAt(output);
          if (outputModified !== null && outputModified >= sourceModified) {
            skipped += 1;
            return;
          }
          await sharp(source)
            .rotate() // apply the camera's orientation; metadata is not copied to the output
            .resize({ width, withoutEnlargement: true })
            .jpeg({ quality, mozjpeg: true })
            .toFile(output);
          written += 1;
        }),
      );
    }
  }

  return { written, skipped };
}

const runDirectly = process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href;
if (runDirectly) {
  const started = Date.now();
  const publicDir = fileURLToPath(new URL("../public", import.meta.url));
  const { written, skipped } = await generateImageVariants({ publicDir });
  const seconds = ((Date.now() - started) / 1000).toFixed(1);
  console.log(`Images: ${written} generated, ${skipped} already up to date (${seconds}s)`);
}
