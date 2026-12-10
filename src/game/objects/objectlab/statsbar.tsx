"use client";

/**
 * statsbar.tsx — bottom QA telemetry: FPS, rendered tris, draw calls
 * (renderer.info.render.calls — watch it stay flat as the batch slider grows),
 * geometries, textures, instances, effective LOD, stage scale, GPU adapter.
 */

import type { LabStats } from "./scene";

export interface StatsBarProps {
  stats: LabStats | null;
  objectId: string | null;
  variantName: string;
}

function fmt(n: number): string {
  return n.toLocaleString("en-US");
}

export default function StatsBar({ stats, objectId, variantName }: StatsBarProps) {
  return (
    <div className="lab-statsbar" role="status" aria-label="Render statistics">
      <span className="lab-stat">
        <span className="lab-stat-k">fps</span>
        <span className={`lab-stat-v${stats && stats.fps >= 50 ? " good" : ""}`}>
          {stats ? stats.fps : "—"}
        </span>
      </span>
      <span className="lab-stat">
        <span className="lab-stat-k">tris</span>
        <span className="lab-stat-v accent">{stats ? fmt(stats.tris) : "—"}</span>
      </span>
      <span className="lab-stat">
        <span className="lab-stat-k">draw calls</span>
        <span className="lab-stat-v accent">{stats ? stats.drawCalls : "—"}</span>
      </span>
      <span className="lab-stat">
        <span className="lab-stat-k">geometries</span>
        <span className="lab-stat-v">{stats ? stats.geometries : "—"}</span>
      </span>
      <span className="lab-stat">
        <span className="lab-stat-k">textures</span>
        <span className="lab-stat-v">{stats ? stats.textures : "—"}</span>
      </span>
      <span className="lab-stat">
        <span className="lab-stat-k">instances</span>
        <span className="lab-stat-v">{stats ? stats.instances : "—"}</span>
      </span>
      <span className="lab-stat">
        <span className="lab-stat-k">lod</span>
        <span className="lab-stat-v">{stats ? stats.effectiveLod : "—"}</span>
      </span>
      <span className="lab-stat">
        <span className="lab-stat-k">stage ×</span>
        <span className="lab-stat-v">{stats ? stats.stageScale.toFixed(2) : "—"}</span>
      </span>
      <span className="lab-stat">
        <span className="lab-stat-k">gpu</span>
        <span className="lab-stat-v" style={{ fontSize: 11 }}>{stats ? stats.gpu : "—"}</span>
      </span>
      <span className="lab-stat-object">
        {objectId ? `${objectId} · variant: ${variantName}` : "no object selected"}
      </span>
    </div>
  );
}
