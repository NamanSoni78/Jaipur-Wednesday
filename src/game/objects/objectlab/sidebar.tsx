"use client";

/**
 * sidebar.tsx — object browser for /objectlab: category tree + search.
 * Reads ONLY the generated index (lazy recipes load on selection).
 */

import { useMemo, useState } from "react";
import type { ObjectIndex, ObjectIndexEntry } from "../types";

export interface SidebarProps {
  index: ObjectIndex | null;
  selectedId: string | null;
  onSelect: (id: string) => void;
  indexError: string | null;
}

export default function Sidebar({ index, selectedId, onSelect, indexError }: SidebarProps) {
  const [search, setSearch] = useState("");

  const groups = useMemo(() => {
    if (!index) return [] as Array<{ cat: string; entries: ObjectIndexEntry[] }>;
    const q = search.trim().toLowerCase();
    const out: Array<{ cat: string; entries: ObjectIndexEntry[] }> = [];
    for (const cat of Object.keys(index.categories).sort()) {
      const ids = index.categories[cat].ids;
      const entries = ids
        .map((id) => index.objects[id])
        .filter((e): e is ObjectIndexEntry => Boolean(e))
        .filter((e) => {
          if (!q) return true;
          return (
            e.id.toLowerCase().includes(q) ||
            e.label.toLowerCase().includes(q) ||
            e.tags.some((t) => t.toLowerCase().includes(q))
          );
        });
      if (entries.length > 0) out.push({ cat, entries });
    }
    return out;
  }, [index, search]);

  return (
    <aside className="lab-side" aria-label="Object catalog">
      <div className="lab-side-head">
        <div className="lab-title">OBJECTLAB</div>
        <div className="lab-sub">Part-1 placeable QA studio</div>
      </div>
      <input
        className="lab-search"
        type="search"
        placeholder="search id / label / tag…"
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        aria-label="Search objects"
      />
      <div className="lab-side-note">
        {index
          ? `${Object.keys(index.objects).length} objects · ${Object.keys(index.categories).length} categories`
          : indexError
            ? "index.json failed to load"
            : "loading index…"}
      </div>
      <div className="lab-list">
        {indexError && (
          <div className="lab-error" style={{ position: "static", transform: "none", maxWidth: "none", marginBottom: 8 }}>
            {indexError}
          </div>
        )}
        {groups.map((g) => (
          <CategoryGroup
            key={g.cat}
            cat={g.cat}
            entries={g.entries}
            selectedId={selectedId}
            onSelect={onSelect}
          />
        ))}
        {index && groups.length === 0 && (
          <div className="lab-side-note" style={{ border: "none" }}>no objects match “{search}”</div>
        )}
      </div>
    </aside>
  );
}

function CategoryGroup({
  cat,
  entries,
  selectedId,
  onSelect,
}: {
  cat: string;
  entries: ObjectIndexEntry[];
  selectedId: string | null;
  onSelect: (id: string) => void;
}) {
  const [open, setOpen] = useState(true);
  return (
    <div className="lab-cat">
      <button className="lab-cat-head" onClick={() => setOpen(!open)} aria-expanded={open}>
        <span aria-hidden>{open ? "▾" : "▸"}</span>
        <span>{cat}</span>
        <span className="lab-cat-count">{entries.length}</span>
      </button>
      {open && (
        <ul className="lab-cat-list">
          {entries.map((e) => (
            <li key={e.id}>
              <button
                className={`lab-obj${e.id === selectedId ? " active" : ""}`}
                onClick={() => onSelect(e.id)}
                title={`${e.id} — ${e.label}`}
              >
                <div className="lab-obj-label">{e.label}</div>
                <div className="lab-obj-id">{e.id}</div>
                <div className="lab-obj-tris">
                  tris {e.tris ? `${e.tris[0]}/${e.tris[1]}/${e.tris[2]}` : "—"} · {e.variants ?? 0} variants
                </div>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
