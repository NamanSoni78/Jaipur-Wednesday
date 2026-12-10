"use client";

/**
 * controls.tsx — floating QA panel for /objectlab: lighting preset, LOD,
 * variant cycling, bbox/turntable/reference toggles, batch slider, camera reset.
 */

import type { LightPresetId } from "./presets";
import type { LodMode } from "./scene";

export interface ControlsProps {
  light: LightPresetId;
  onLight: (l: LightPresetId) => void;
  lod: LodMode;
  onLod: (l: LodMode) => void;
  effectiveLod: number;
  variantIndex: number;
  variantName: string;
  variantCount: number;
  onCycleVariant: () => void;
  showBBox: boolean;
  onBBox: (b: boolean) => void;
  turntable: boolean;
  onTurntable: (b: boolean) => void;
  refCube: boolean;
  onRefCube: (b: boolean) => void;
  batch: number;
  onBatch: (n: number) => void;
  onResetCamera: () => void;
  disabled: boolean;
}

export default function Controls(props: ControlsProps) {
  const { disabled } = props;
  return (
    <div className="lab-controls" role="group" aria-label="Viewer controls">
      <div>
        <div className="lab-ctl-label">Lighting</div>
        <div className="lab-seg">
          {(["day", "golden", "night"] as LightPresetId[]).map((l) => (
            <button
              key={l}
              className={`lab-btn${props.light === l ? " active" : ""}`}
              onClick={() => props.onLight(l)}
            >
              {l === "day" ? "DAY" : l === "golden" ? "GOLDEN" : "NIGHT"}
            </button>
          ))}
        </div>
      </div>

      <div>
        <div className="lab-ctl-label">LOD{props.lod === "auto" ? ` (auto → ${props.effectiveLod})` : ""}</div>
        <div className="lab-seg">
          {([0, 1, 2, "auto"] as LodMode[]).map((l) => (
            <button
              key={String(l)}
              className={`lab-btn${props.lod === l ? " active" : ""}`}
              onClick={() => props.onLod(l)}
            >
              {l === "auto" ? "AUTO" : `LOD${l}`}
            </button>
          ))}
        </div>
      </div>

      <div>
        <div className="lab-ctl-label">Variant</div>
        <button
          className="lab-btn wide"
          onClick={props.onCycleVariant}
          disabled={disabled || props.variantCount === 0}
          title="Cycle color variants"
        >
          {props.variantCount === 0 ? "no variants" : "cycle"} ({props.variantIndex + 1}/{props.variantCount + 1})
        </button>
        <div className="lab-variant-name">{props.variantName}</div>
      </div>

      <div>
        <div className="lab-ctl-label">Toggles</div>
        <div className="lab-row">
          <button
            className={`lab-btn${props.showBBox ? " active" : ""}`}
            onClick={() => props.onBBox(!props.showBBox)}
            disabled={disabled}
            title="BBox wireframe (from recipe bbox)"
          >
            BBOX
          </button>
          <button
            className={`lab-btn${props.turntable ? " active" : ""}`}
            onClick={() => props.onTurntable(!props.turntable)}
          >
            SPIN
          </button>
          <button
            className={`lab-btn${props.refCube ? " active" : ""}`}
            onClick={() => props.onRefCube(!props.refCube)}
            title="1 m reference cube"
          >
            1M
          </button>
        </div>
      </div>

      <div>
        <div className="lab-ctl-label">Batch demo (instanced)</div>
        <div className="lab-slider-row">
          <input
            className="lab-slider"
            type="range"
            min={1}
            max={64}
            step={1}
            value={props.batch}
            onChange={(e) => props.onBatch(Number(e.target.value))}
            disabled={disabled}
            aria-label="Instance count (1 to 64)"
          />
          <span className="lab-slider-val">{props.batch}</span>
        </div>
      </div>

      <button className="lab-btn wide" onClick={props.onResetCamera} title="Reset camera to the default framing">
        RESET CAMERA
      </button>
    </div>
  );
}
