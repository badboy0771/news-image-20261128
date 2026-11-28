// news-image-20261128 — "The World in One Page", Saturday 28 November 2026.
// Node 22, standard library only. The entry image is rendered by render.py
// (PIL, fully deterministic: fixed fonts, fixed geometry, no timestamps,
// no randomness) and stored in this repo as entry.png; this program copies
// it to /output/entry.png, byte for byte, and verifies the copy landed.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
// The copy is checked twice (size, then bytes) so a truncated or partial
// write can never pass silently.

import { copyFileSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

// PNG files start with this eight-byte magic; anything else is not a PNG.
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

// Where the entry goes: /output in the grader, or MAKEFUN_OUTPUT_DIR locally.
function resolveOutDir(): string {
  return process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
}

function assertPng(bytes: Buffer): void {
  if (!bytes.subarray(0, 8).equals(PNG_MAGIC)) {
    throw new Error('entry.png is not a PNG file (bad magic bytes)');
  }
}

// Copy src to dest, then prove the copy landed whole: same size first, then
// identical bytes. A truncated or partial write can never pass silently.
function copyVerified(src: URL, dest: string): number {
  const srcBytes = readFileSync(src);
  assertPng(srcBytes);
  copyFileSync(src, dest);
  const srcSize = statSync(src).size;
  const dstSize = statSync(dest).size;
  if (srcSize !== dstSize) {
    throw new Error(
      `entry.png copy failed: source ${srcSize} bytes, ` +
        `destination ${dstSize} bytes`,
    );
  }
  if (!srcBytes.equals(readFileSync(dest))) {
    throw new Error('entry.png copy failed: destination bytes differ');
  }
  return dstSize;
}

const outDir = resolveOutDir();
const source = new URL('./entry.png', import.meta.url);
const dest = join(outDir, 'entry.png');

mkdirSync(outDir, { recursive: true });
const bytes = copyVerified(source, dest);
console.log(`entry.png (${bytes} bytes) written to ${dest}`);
