import imageConfig from "./image-config.json";

type LoaderArgs = { src: string; width: number; quality?: number };

// Photos are resized once, at build time, by scripts/generate-images.mjs and served as plain
// files. This loader turns "/performances/3.jpeg" at 640px into
// "/generated/performances/3-640.jpg".
//
// The site does not use Next.js's on-request optimiser (/_next/image): in Next.js 14, if a
// browser abandons a request while a size is being generated for the first time, that size
// hangs for every later visitor until the server restarts.
export default function staticImageLoader({ src, width }: LoaderArgs): string {
  const isLocalPhoto = src.startsWith("/") && /\.(jpe?g|png)$/i.test(src);
  if (!isLocalPhoto) {
    return src;
  }
  const withoutExtension = src.replace(/\.[^.]+$/, "");
  return encodeURI(`/${imageConfig.outputDir}${withoutExtension}-${width}.jpg`);
}
