// Spot-check real WebGL2 BC7 decoding, including sRGB conversion, against an
// independent CPU decoder. One layer per tile, read back together.
import { chromium } from "playwright";
import { strict as assert } from "node:assert";
import { read } from "three/addons/libs/ktx-parse.module.js";
import { decode_atlas } from "../../../src/wasm/pkg/jw_chunk.js";
import { openPack } from "./packed.mjs";
import { decodeBC7 } from "./textures.mjs";

const pack = openPack();
const browser = await chromium.launch({
  args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
});
const page = await browser.newPage();
try {
  for (const schedule of [...pack.manifest.textures, ...Object.values(pack.manifest.terrain ?? {})]) {
    const edge = schedule.edge;
    const item = schedule.item ?? edge;
    const file = read(decode_atlas(pack.pack("a" + item), pack.manifest.generation, item));
    const count = Math.min(16, file.layerCount);
    const indices = Array.from({ length: count }, (_, i) =>
      Math.floor(((file.layerCount - 1) * i) / (count - 1)),
    );
    const stride = edge * edge;
    const data = indices.map((i) => file.levels[0].levelData.slice(i * stride, (i + 1) * stride));
    const expected = data.map((d) => decodeBC7(d, edge));
    const bytes = (x) => Buffer.concat(x).toString("base64");
    const report = await page.evaluate(
      ({ edge, count, bc7, reference, srgb }) => {
        const canvas = document.createElement("canvas");
        canvas.width = edge;
        canvas.height = edge * count;
        const gl = canvas.getContext("webgl2", { antialias: false, premultipliedAlpha: false, alpha: true });
        const ext = gl.getExtension("EXT_texture_compression_bptc");
        if (!ext) throw Error("Missing BPTC sRGB support");
        const program = gl.createProgram();
        for (const [kind, source] of [
          [
            gl.VERTEX_SHADER,
            `#version 300 es
         void main() {
           vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
           gl_Position=vec4(2.*p-1.,0.,1.);
         }`,
          ],
          [
            gl.FRAGMENT_SHADER,
            `#version 300 es
         precision highp float;
         uniform highp sampler2DArray t;
         out vec4 col;
         void main(){
           int n=textureSize(t,0).x;
           ivec2 p=ivec2(gl_FragCoord.xy);
           vec4 c=texelFetch(t,ivec3(p.x,p.y%n,p.y/n),0);
           col=${srgb ? "vec4(mix(c.rgb*12.92,1.055*pow(c.rgb,vec3(1./2.4))-.055,greaterThan(c.rgb,vec3(.0031308))),c.a)" : "c"};
         }`,
          ],
        ]) {
          const shader = gl.createShader(kind);
          gl.shaderSource(shader, source);
          gl.compileShader(shader);
          if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader));
          gl.attachShader(program, shader);
        }
        gl.linkProgram(program);
        gl.useProgram(program);
        const target = gl.TEXTURE_2D_ARRAY,
          format = srgb ? ext.COMPRESSED_SRGB_ALPHA_BPTC_UNORM_EXT : ext.COMPRESSED_RGBA_BPTC_UNORM_EXT;
        gl.bindTexture(target, gl.createTexture());
        gl.texStorage3D(target, 1, format, edge, edge, count);
        const decode = (data) => Uint8Array.from(atob(data), (c) => c.charCodeAt(0));
        gl.compressedTexSubImage3D(target, 0, 0, 0, 0, edge, edge, count, format, decode(bc7));
        gl.texParameteri(target, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
        gl.disable(gl.DITHER);
        gl.drawArrays(gl.TRIANGLES, 0, 3);
        const pixels = new Uint8Array(edge * edge * count * 4);
        gl.readPixels(0, 0, edge, edge * count, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
        const expected = decode(reference);
        let diff = 0,
          max = 0;
        for (let i = 0; i < pixels.length; i++) {
          const delta = Math.abs(expected[i] - pixels[i]);
          max = Math.max(max, delta);
          diff += Number(delta > 2);
        }
        return { edge, srgb, layers: count, error: gl.getError(), max, disagreements: diff };
      },
      { edge, count, srgb: file.vkFormat === 146, bc7: bytes(data), reference: bytes(expected) },
    );
    console.log(report);
    assert.equal(report.error, 0);
    assert.equal(report.disagreements, 0);
  }
} finally {
  await browser.close();
}
