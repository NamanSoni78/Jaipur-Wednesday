"use client";

/**
 * page.tsx — client-only game route. The engine touches WebGL / pointer
 * lock / workers, so GameShell is loaded with ssr:false (SPEC-ENGINE §1).
 */

import dynamic from "next/dynamic";

const GameShell = dynamic(() => import("@/components/GameShell"), {
  ssr: false,
  loading: () => <div className="jw-boot">JAIPUR WEDNESDAY</div>,
});

export default function Home() {
  return <main className="jw-page"><GameShell /></main>;
}
