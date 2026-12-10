"use client";

/**
 * studio.tsx — the /objectlab application shell.
 *
 * Loads public/assets/objects/index.json (recipes lazy-fetch on selection),
 * renders the catalog sidebar + three.js viewport + controls + stats bar.
 * Fully self-contained: no engine imports (lighting presets copy engine
 * values, see presets.ts).
 *
 * URL params (used by the QA capture script + deep links):
 *   ?object=<id>&light=day|golden|night&lod=0|1|2|auto
 *   &variant=<n>&batch=<1..64>&bbox=1&refcube=1&spin=1
 */

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { ObjectIndex, PlaceableRecipe } from "../types";
import { objectLibrary } from "../library";
import Sidebar from "./sidebar";
import Controls from "./controls";
import StatsBar from "./statsbar";
import { ObjectLabScene, type LabStats, type LodMode } from "./scene";
import type { LightPresetId } from "./presets";
import "./objectlab.css";

export default function ObjectLabStudio() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const sceneRef = useRef<ObjectLabScene | null>(null);

  const [index, setIndex] = useState<ObjectIndex | null>(null);
  const [indexError, setIndexError] = useState<string | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [recipe, setRecipe] = useState<PlaceableRecipe | null>(null);
  const [recipeError, setRecipeError] = useState<string | null>(null);

  // URL query params (QA deep links) — parsed ONCE via lazy state initializers
  // (client-only route: this component never renders on the server)
  const [params] = useState(() => new URLSearchParams(window.location.search));
  const [light, setLight] = useState<LightPresetId>(() => {
    const l = params.get("light");
    return l === "day" || l === "golden" || l === "night" ? l : "day";
  });
  const [lod, setLod] = useState<LodMode>(() => {
    const l = params.get("lod");
    if (l === "0" || l === "1" || l === "2") return Number(l) as LodMode;
    if (l === "auto") return "auto";
    return 0;
  });
  const [variant, setVariant] = useState(() => {
    const v = Number(params.get("variant"));
    return Number.isFinite(v) ? Math.max(-1, v) : -1;
  });
  const [showBBox, setShowBBox] = useState(() => params.get("bbox") === "1");
  const [turntable, setTurntable] = useState(() => params.get("spin") === "1");
  const [refCube, setRefCube] = useState(() => params.get("refcube") === "1");
  const [batch, setBatch] = useState(() => {
    const b = Number(params.get("batch"));
    return Number.isFinite(b) ? Math.min(64, Math.max(1, Math.round(b))) : 1;
  });
  const [stats, setStats] = useState<LabStats | null>(null);

  /* ------------------------------- boot -------------------------------- */

  // load the index once
  useEffect(() => {
    let alive = true;
    objectLibrary
      .loadIndex()
      .then((idx) => {
        if (alive) setIndex(idx);
      })
      .catch((e: unknown) => {
        if (alive) setIndexError(String(e instanceof Error ? e.message : e));
      });
    return () => {
      alive = false;
    };
  }, []);

  // deep-linked object (?object=…) — loaded async, never setState in the body
  useEffect(() => {
    const obj = params.get("object");
    if (!obj) return;
    // index may not be loaded yet — select as soon as the recipe resolves
    objectLibrary
      .loadRecipe(obj)
      .then((r) => {
        setSelectedId(obj);
        setRecipe(r);
      })
      .catch(() => {
        /* the index-driven path below will surface a proper error */
      });
  }, [params]);

  // boot the three.js scene once the canvas exists
  useEffect(() => {
    if (!canvasRef.current) return;
    const scene = new ObjectLabScene(canvasRef.current, { onStats: setStats });
    sceneRef.current = scene;
    return () => {
      scene.dispose();
      sceneRef.current = null;
    };
  }, []);

  // selection -> lazy-load the recipe
  useEffect(() => {
    if (!selectedId) return;
    if (recipe && recipe.id === selectedId) return;
    let alive = true;
    objectLibrary
      .loadRecipe(selectedId)
      .then((r) => {
        if (alive) {
          setRecipeError(null);
          setRecipe(r);
        }
      })
      .catch((e: unknown) => {
        if (alive) setRecipeError(String(e instanceof Error ? e.message : e));
      });
    return () => {
      alive = false;
    };
  }, [selectedId, recipe]);

  // push state into the scene
  useEffect(() => {
    sceneRef.current?.setLight(light);
  }, [light]);
  useEffect(() => {
    sceneRef.current?.setRecipe(recipe);
  }, [recipe]);
  useEffect(() => {
    sceneRef.current?.setLod(lod);
  }, [lod]);
  useEffect(() => {
    sceneRef.current?.setVariant(variant);
  }, [variant]);
  useEffect(() => {
    sceneRef.current?.setBBox(showBBox);
  }, [showBBox]);
  useEffect(() => {
    sceneRef.current?.setTurntable(turntable);
  }, [turntable]);
  useEffect(() => {
    sceneRef.current?.setRefCube(refCube);
  }, [refCube]);
  useEffect(() => {
    sceneRef.current?.setBatch(batch);
  }, [batch]);

  /* ------------------------------ derived ------------------------------ */

  const variantCount = recipe?.variants?.length ?? 0;
  const variantName = useMemo(() => {
    if (!recipe || variant < 0 || !recipe.variants?.[variant]) return "base";
    return recipe.variants[variant].name;
  }, [recipe, variant]);

  const cycleVariant = useCallback(() => {
    setVariant((v) => (v + 2) % (variantCount + 1) - 1);
  }, [variantCount]);

  const selectObject = useCallback((id: string) => {
    setSelectedId(id);
    setVariant(-1);
    setBatch(1);
  }, []);

  const effectiveLod = stats?.effectiveLod ?? (lod === "auto" ? 0 : lod);

  return (
    <div className="lab-root">
      <Sidebar
        index={index}
        selectedId={selectedId}
        onSelect={selectObject}
        indexError={indexError}
      />
      <div className="lab-main">
        <div className="lab-viewport">
          <canvas ref={canvasRef} aria-label="Object 3D viewport" />
          {!recipe && !recipeError && (
            <div className="lab-empty">
              <b>select an object from the catalog</b>
              <span>it will be lazy-loaded, evaluated and rendered at LOD0</span>
              <span>drag to orbit · scroll to zoom · right-drag to pan</span>
            </div>
          )}
          {recipeError && <div className="lab-error">failed to load recipe: {recipeError}</div>}
          <Controls
            light={light}
            onLight={setLight}
            lod={lod}
            onLod={setLod}
            effectiveLod={effectiveLod}
            variantIndex={variant}
            variantName={variantName}
            variantCount={variantCount}
            onCycleVariant={cycleVariant}
            showBBox={showBBox}
            onBBox={setShowBBox}
            turntable={turntable}
            onTurntable={setTurntable}
            refCube={refCube}
            onRefCube={setRefCube}
            batch={batch}
            onBatch={setBatch}
            onResetCamera={() => sceneRef.current?.resetCamera()}
            disabled={!recipe}
          />
        </div>
        <StatsBar stats={stats} objectId={selectedId} variantName={variantName} />
      </div>
    </div>
  );
}
