import { readdir, readFile, stat } from "node:fs/promises";
import { join } from "node:path";

// Only delivery packs are routable. The exact JSON archive stays offline.
const directory = join(process.cwd(), "rust", "baked");
const publicDir = join(process.cwd(), "public");
const assets = /^(?:catalog|height|a(?:64|128|512|513)|m[012]_\d{1,4}|c\d{1,3}_\d{1,3})\.jw$/;
const noStore = { "Cache-Control": "no-store" };

async function manifest() {
  try {
    const path = join(directory, "manifest.json");
    const [bytes, stamp] = await Promise.all([readFile(path, "utf8"), stat(path)]);
    const data = JSON.parse(bytes);
    if (data.version !== 1 || data.catalogOnly) return null;
    // Common authoring commands regenerate their index. A stale build should
    // fall back cleanly, even if a previous export is still on disk.
    const files = await Promise.all([
      stat(join(publicDir, "assets/objects/index.json")),
      stat(join(publicDir, "world/part2/zones.json")),
      stat(join(publicDir, "world/heightmap.bin")),
      stat(join(publicDir, "world/atlas/ground_atlas.png")),
      stat(join(publicDir, "world/atlas/ground_normal.png")),
      stat(join(publicDir, "world/atlas/water_normal.png")),
    ]);
    if (files.some((file) => file.mtimeMs > stamp.mtimeMs)) return null;
    return data;
  } catch {
    // npm run dev/build and catalog authoring require no Rust installation.
    return null;
  }
}

export async function GET(request: Request, context: { params: Promise<{ asset: string }> }) {
  const { asset } = await context.params;
  if (asset === "manifest") {
    const heroes = await readdir(join(publicDir, "world", "heroes")).catch(() => []);
    const manifests = heroes.filter((name) => /^(?:manifest|a\d+|w\d+)\.json$/.test(name)).sort();
    return Response.json({ packs: await manifest(), heroes: manifests }, { headers: noStore });
  }
  if (!assets.test(asset)) return new Response(null, { status: 404, headers: noStore });
  if (!/^\d{1,10}$/.test(new URL(request.url).searchParams.get("g") ?? "")) {
    return new Response(null, { status: 400, headers: noStore });
  }
  try {
    // Client validates kind, generation, id, byte length and CRC in WASM.
    const bytes = await readFile(join(directory, asset + ".gz"));
    return new Response(new Uint8Array(bytes.buffer, bytes.byteOffset, bytes.byteLength), {
      headers: {
        "Content-Type": "application/gzip",
        "Cache-Control": "private, no-cache",
        "X-Content-Type-Options": "nosniff",
      },
    });
  } catch {
    // The asset generation may have changed while this page was streaming.
    return new Response(null, { status: 204, headers: noStore });
  }
}
