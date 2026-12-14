import type { ArraySchedule, TileSchedule } from "./runtime";

// JWPK length/CRC/kind/generation are validated in Rust. Check the KTX2
// array shape against its manifest before any texture reaches WebGL.
export function bc7Levels(schedule: ArraySchedule | TileSchedule, ktx: Uint8Array, skip = 0) {
  const view = new DataView(ktx.buffer, ktx.byteOffset, ktx.byteLength);
  const depth = view.getUint32(32, true);
  if (
    !depth ||
    depth !== ("names" in schedule ? schedule.names.length : schedule.layers) ||
    view.getUint32(12, true) !== ("item" in schedule && schedule.item === 513 ? 145 : 146) ||
    view.getUint32(20, true) !== schedule.edge ||
    view.getUint32(24, true) !== schedule.edge ||
    view.getUint32(28, true) !== 0 ||
    !Number.isInteger(skip) ||
    skip < 0 ||
    skip >= schedule.mips.length ||
    schedule.mips.length !== Math.log2(schedule.edge) + 1 ||
    schedule.bytes !== schedule.mips.reduce((a, b) => a + b, 0) ||
    view.getUint32(40, true) !== schedule.mips.length ||
    view.getUint32(44, true) !== 0 ||
    view.getUint32(36, true) !== 1
  ) {
    throw Error("Invalid KTX2 array descriptor");
  }
  const levels = [];
  let size = 0;
  for (let i = skip; i < schedule.mips.length; i++) {
    const offset = Number(view.getBigUint64(80 + 24 * i, true));
    const length = Number(view.getBigUint64(88 + 24 * i, true));
    const width = schedule.edge >> i;
    if (
      offset < 80 + 24 * schedule.mips.length ||
      !width ||
      offset % 16 ||
      length !== schedule.mips[i] ||
      length !== Math.ceil(width / 4) ** 2 * 16 * depth ||
      offset + length > ktx.byteLength
    )
      throw Error("Invalid BC7 mip span");
    const pixels = ktx.subarray(offset, offset + length);
    levels.push({ data: skip ? pixels.slice() : pixels, width, height: width });
    size += length;
  }
  const edge = schedule.edge >> skip;
  return { levels, edge, depth, size };
}
