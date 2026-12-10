"use client";

/**
 * page.tsx — /objectlab, the Part-1 object QA studio (client-only route).
 *
 * The studio touches WebGL + fetches recipe JSON, so it is dynamically
 * imported with ssr:false (same pattern as the game route in src/app/page.tsx).
 * Deep-linkable for QA scripts:
 *   /objectlab?object=samples.door.wood.panel.a&light=day&lod=0&bbox=1
 */

import dynamic from "next/dynamic";

const ObjectLabStudio = dynamic(() => import("@/game/objects/objectlab/studio"), {
  ssr: false,
  loading: () => (
    <div
      style={{
        position: "fixed",
        inset: 0,
        display: "grid",
        placeItems: "center",
        background: "#07080b",
        color: "#ffb26b",
        fontFamily: "monospace",
      }}
    >
      OBJECTLAB — loading…
    </div>
  ),
});

export default function ObjectLabPage() {
  return <ObjectLabStudio />;
}
