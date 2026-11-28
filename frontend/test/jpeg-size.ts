import { readFileSync } from "node:fs";

/** Reads the pixel size of a JPEG from its start-of-frame marker. */
export function jpegSize(file: string): { width: number; height: number } {
  const data = readFileSync(file);
  let offset = 2; // skip the SOI marker
  while (offset < data.length) {
    if (data[offset] !== 0xff) {
      throw new Error(`Not a valid JPEG: ${file}`);
    }
    const marker = data[offset + 1];
    const isStartOfFrame =
      marker >= 0xc0 && marker <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(marker);
    if (isStartOfFrame) {
      return {
        height: data.readUInt16BE(offset + 5),
        width: data.readUInt16BE(offset + 7),
      };
    }
    offset += 2 + data.readUInt16BE(offset + 2);
  }
  throw new Error(`No size found in JPEG: ${file}`);
}
