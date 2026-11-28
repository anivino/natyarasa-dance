const imageConfig = require("./lib/image-config.json");

/** @type {import("next").NextConfig} */
const nextConfig = {
  images: {
    // Photos are resized at build time (scripts/generate-images.mjs) and served as plain
    // files through lib/image-loader.ts. Do not switch back to the default loader on
    // Next.js 14: its on-request optimiser leaves an image size hanging for every later
    // visitor if the first request for it is aborted.
    loader: "custom",
    loaderFile: "./lib/image-loader.ts",
    deviceSizes: imageConfig.deviceSizes,
    imageSizes: imageConfig.imageSizes,
  },
};

module.exports = nextConfig;
