import test from "node:test";
import { readFileSync, readdirSync } from "node:fs";
import { addStreetPorch } from "../../../src/game/objects/streetPorch.ts";
import { streetLod } from "../../../src/game/objects/streetLod.ts";
import { SurfaceTable } from "../../../src/game/objects/surfaceTable.ts";
import { fascia } from "../../../src/game/objects/citySigns.ts";
// Exercise the fallback interpreter with the same indexed buffers as the
// browser. Node strips TS but does not resolve Next's extensionless imports.
import { registerHooks } from "node:module";
import { existsSync } from "node:fs";
import assert from "node:assert/strict";
const hook = registerHooks({
  resolve(path, ctx, next) {
    if (
      path.startsWith("./") &&
      ctx.parentURL?.includes("/src/game/objects/") &&
      existsSync(new URL(path + ".ts", ctx.parentURL))
    )
      return next(path + ".ts", ctx);
    return next(path, ctx);
  },
});
const { sourceGeometry } = await import("../../../src/game/objects/sourceCity.ts");
hook.deregister();
const read = (path) => JSON.parse(readFileSync(path));
const dir = "public/assets/objects/catalog/handmade_z26/";
const stores = readdirSync(dir)
  .filter((f) => fascia.test(f))
  .map((f) => read(dir + f));
const profiles = read("src/game/objects/streetProfiles.json");
test("measured shops only add counters and steps when their display exists", () => {
  assert.equal(stores.length, 6);
  const table = new SurfaceTable();
  for (const r of stores) {
    const base = table.register(r),
      profile = profiles[r.id];
    for (let lod = 0; lod <= 2; lod++) {
      const g = sourceGeometry(r, lod, base).opaque;
      const old = g.index.count;
      const trim = addStreetPorch(g, base, profile, r.id);
      table.preparePanes(g);
      const entries = [];
      for (let i = 0; i < g.index.count; i += 6) {
        const v = g.index.getX(i);
        if (g.attributes.aPane.getX(v) < 0.501) continue;
        assert.ok(g.attributes.normal.getZ(v) > 0.99);
        assert.ok(g.attributes.position.getY(v) < 4);
        entries.push(Math.round(g.attributes.aPane.getX(v) * 255) - 128);
      }
      if (lod === 0) {
        assert.ok(trim?.size, r.id);
        assert.ok(g.index.count > old);
        assert.equal(entries.length, 1, r.id);
        const mid = streetLod(g, r, base, trim);
        assert.ok(mid, r.id);
        assert.ok(mid.index.count < g.index.count * 0.86);
        mid.dispose();
      }
      assert.ok(entries.every((w) => w >= 16 && w <= 110));
      const first = g.index.count;
      addStreetPorch(g, base, profile, r.id);
      assert.equal(g.index.count, first);
      g.dispose();
    }
    const bare = sourceGeometry({ ...r, parts: [r.parts[0]] }, 0, base).opaque;
    addStreetPorch(bare, base, profile, r.id);
    assert.equal(bare.index.count, 36);
    bare.dispose();
  }
  table.texture.dispose();
});
