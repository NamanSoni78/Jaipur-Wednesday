#!/usr/bin/env python3
"""Shared constants + the EXACT coordinate transform from docs/SPEC-WORLD-DATA.md §1.

Transform chain (WGS84 → three.js local frame):
  1. WGS84 → UTM zone 43N (EPSG:32643), pyproj always_xy=True.
  2. C = UTM(center_lon=75.8193355, center_lat=26.94077825); offsets (de, dn).
  3. theta = atan2(dn_e, de_e) with (de_e, dn_e) = UTM(SE) - UTM(SW)  [SW→SE edge, ≈ -21.36°]
     Rotate offsets by -theta  ->  x_e (east-ish), y_n (north-ish).
  4. X = x_e, Z = -y_n  (three.js: X east-ish, Z south-ish), Y = relative elevation.
  5. World square: X,Z ∈ [-4000, +4000] (the 8.02 km user square clipped to exactly 8000 m).
  6. manifest.rotationDeg = -theta in degrees (normative formula of spec §1.5; note the
     spec's §3 example value -21.36 quotes theta itself — we follow the FORMULA, see
     report-A.md).

Determinism: no randomness in this module. All steps import from here.
"""
import json
import math
import os

import numpy as np
from pyproj import Transformer

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache")
WORLD = os.path.join(ROOT, "public", "world")
QA = os.path.join(ROOT, "research", "qa", "pipeline")
CHUNKS = os.path.join(WORLD, "chunks")

SIZE_M = 8000          # world square edge (m), clipped from the user's 8.02 km square
CHUNK_M = 400           # chunk edge (m)
GRID_N = 20             # 20x20 = 400 chunks
HM_RES = 1024           # heightmap resolution
PX_M = SIZE_M / HM_RES  # 7.8125 m per pixel

# --- user-provided vertices (lat, lon) ---
VERTICES_LATLON = {
    "NW": (26.986903, 75.804954),
    "NE": (26.963344, 75.871342),
    "SE": (26.893307, 75.838148),
    "SW": (26.919559, 75.762898),
}
# outer envelope bbox for downloads: W, S, E, N
BBOX_WSEN = (75.762898, 26.893307, 75.871342, 26.986903)
CENTER_LON, CENTER_LAT = 75.8193355, 26.94077825

_T_FWD = Transformer.from_crs("EPSG:4326", "EPSG:32643", always_xy=True)
_T_INV = Transformer.from_crs("EPSG:32643", "EPSG:4326", always_xy=True)


def _ll_to_utm(lon, lat):
    return _T_FWD.transform(lon, lat)


def compute_transform():
    """Return (theta_rad, Cx, Cy): theta from the SW→SE edge, C = UTM of the center."""
    sw_e, sw_n = _ll_to_utm(VERTICES_LATLON["SW"][1], VERTICES_LATLON["SW"][0])
    se_e, se_n = _ll_to_utm(VERTICES_LATLON["SE"][1], VERTICES_LATLON["SE"][0])
    theta = math.atan2(se_n - sw_n, se_e - sw_e)
    cx, cy = _ll_to_utm(CENTER_LON, CENTER_LAT)
    return theta, cx, cy


THETA, CX, CY = compute_transform()
ROTATION_DEG = -math.degrees(THETA)   # spec §1.5: rotationDeg = -theta (≈ +21.36°)
_COS_N, _SIN_N = math.cos(-THETA), math.sin(-THETA)
_COS_P, _SIN_P = math.cos(THETA), math.sin(THETA)


def ll_to_xz(lat, lon):
    """WGS84 lat/lon → three.js world meters (X east-ish, Z south-ish)."""
    e, n = _ll_to_utm(lon, lat)
    de, dn = e - CX, n - CY
    x_e = de * _COS_N - dn * _SIN_N
    y_n = de * _SIN_N + dn * _COS_N
    return x_e, -y_n


def ll_to_xz_batch(lat, lon):
    """Vectorized: arrays of lat/lon → (x, z) arrays in meters."""
    e, n = _T_FWD.transform(np.asarray(lon), np.asarray(lat))
    de, dn = e - CX, n - CY
    x_e = de * _COS_N - dn * _SIN_N
    y_n = de * _SIN_N + dn * _COS_N
    return x_e, -y_n


def xz_to_ll_batch(x, z):
    """Vectorized inverse: world meters (X, Z) → (lat, lon). Engine mirrors this (spec §1.6)."""
    x_e = np.asarray(x)
    y_n = -np.asarray(z)
    de = x_e * _COS_P - y_n * _SIN_P
    dn = x_e * _SIN_P + y_n * _COS_P
    lon, lat = _T_INV.transform(CX + de, CY + dn)
    return lat, lon


def in_world(x, z, margin=0.0):
    """True if (x, z) is inside the [-4000,4000]² square (optionally with margin)."""
    return (-SIZE_M / 2 - margin) <= x <= (SIZE_M / 2 + margin) and \
           (-SIZE_M / 2 - margin) <= z <= (SIZE_M / 2 + margin)


# ---------------------------------------------------------------- manifest ---
MANIFEST_KEYS = ["version", "worldName", "centerLatLon", "rotationDeg", "sizeM",
                 "chunkSizeM", "gridN", "heightmap", "minimap", "atlas", "landmarks",
                 "roadClasses", "roadWidthsM", "roles", "roofStyles", "zoneTypes",
                 "treeKinds", "stats", "sources"]

ROAD_CLASSES = ["motorway", "trunk", "primary", "secondary", "tertiary",
                "residential", "unclassified", "service", "track", "pedestrian"]
ROAD_WIDTHS_M = [20, 16, 14, 11, 8.5, 6, 5, 3.5, 3.5, 4]
ROLES = ["residential", "commercial", "shop", "civic", "religious", "industrial", "monument"]
ROOF_STYLES = ["flat", "parapet", "gabled"]
ZONE_TYPES = ["park", "forest", "scrub", "farmland", "barren", "water", "urban"]
TREE_KINDS = ["broadleaf", "palm", "scrub", "pine"]

SOURCES = [
    {"name": "Overture Maps (OSM/ODbL)", "url": "https://overturemaps.org",
     "license": "ODbL, (c) OpenStreetMap contributors"},
    {"name": "Copernicus DEM GLO-30", "url": "https://registry.opendata.aws/copernicus-dem/",
     "license": "ESA free license, contains modified Copernicus data"},
]


def manifest_base():
    return {
        "version": "0.1.0",
        "worldName": "Jaipur",
        "centerLatLon": [26.94077825, 75.8193355],
        "rotationDeg": round(ROTATION_DEG, 4),
        "sizeM": SIZE_M,
        "chunkSizeM": CHUNK_M,
        "gridN": GRID_N,
        "heightmap": {"file": "heightmap.bin", "res": HM_RES, "hMinAbsM": 0.0,
                      "hMaxRelM": 0.0, "unit": "cm", "row0": "north"},
        "minimap": "minimap.png",
        "atlas": "atlas/atlas.json",
        "landmarks": "landmarks.json",
        "roadClasses": list(ROAD_CLASSES),
        "roadWidthsM": list(ROAD_WIDTHS_M),
        "roles": list(ROLES),
        "roofStyles": list(ROOF_STYLES),
        "zoneTypes": list(ZONE_TYPES),
        "treeKinds": list(TREE_KINDS),
        "stats": {"buildings": 0, "roads": 0, "waterPolys": 0, "trees": 0,
                  "streetlights": 0, "heightCoveragePct": 0.0},
        "sources": SOURCES,
    }


def read_manifest():
    with open(os.path.join(WORLD, "manifest.json")) as f:
        return json.load(f)


def write_manifest(m):
    with open(os.path.join(WORLD, "manifest.json"), "w") as f:
        json.dump(m, f, separators=(",", ":"), ensure_ascii=False)


# ------------------------------------------------------------------- meta ---
def read_meta():
    p = os.path.join(CACHE, "meta.json")
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return {}


def write_meta(meta):
    os.makedirs(CACHE, exist_ok=True)
    with open(os.path.join(CACHE, "meta.json"), "w") as f:
        json.dump(meta, f, separators=(",", ":"), ensure_ascii=False, indent=1)


# -------------------------------------------------------------------- DEM ---
# Walled City ring (spec §5) in lat/lon, pre-transformed to the local frame.
WALLED_LATLON = [(26.9253, 75.8170), (26.9284, 75.8215), (26.9290, 75.8265),
                 (26.9245, 75.8320), (26.9150, 75.8277), (26.9085, 75.8133),
                 (26.9130, 75.8090), (26.9205, 75.8125)]


def walled_ring():
    import shapely
    return shapely.Polygon([ll_to_xz(la, lo) for la, lo in WALLED_LATLON])


class Dem:
    """Bilinear DEM sampler over the cached Copernicus window (absolute meters).

    Usage: dem = Dem(); dem.sample_rel(x_arr, z_arr)  → relative meters (world datum,
    min terrain = 0) using the SAME inverse transform chain as the engine.
    """

    def __init__(self, path=None):
        import rasterio
        from rasterio.windows import bounds as win_bounds  # noqa: F401
        if path is None:
            path = os.path.join(CACHE, "dem_window.tif")
        with rasterio.open(path) as ds:
            self.z = ds.read(1).astype(np.float64)
            self.transform = ds.transform
            self.crs = ds.crs
        z = self.z
        bad = ~np.isfinite(z) | (z < -1000)
        if bad.any():
            from scipy.ndimage import distance_transform_edt
            idx = distance_transform_edt(bad, return_distances=False, return_indices=True)
            z = z[tuple(idx)]
            self.z = z

    def sample_abs_ll(self, lon, lat):
        """Bilinear DEM (absolute m) at WGS84 lon/lat arrays."""
        from scipy.ndimage import map_coordinates
        inv = ~self.transform
        cols, rows = inv * (np.asarray(lon, dtype=np.float64),
                            np.asarray(lat, dtype=np.float64))
        return map_coordinates(self.z, [rows, cols], order=1, mode="nearest")

    def sample_abs_xz(self, x, z):
        lat, lon = xz_to_ll_batch(x, z)
        return self.sample_abs_ll(lon, lat)

    def sample_rel_xz(self, x, z, h_min_abs):
        return self.sample_abs_xz(x, z) - h_min_abs


def heightmap_grid(dem, h_min_abs=None):
    """Resample the DEM onto the 1024×1024 world grid (meters, ABSOLUTE unless
    h_min_abs given → relative). Row 0 = north (Z=-4000+px/2), col 0 = west."""
    c = (np.arange(HM_RES) + 0.5) * PX_M - SIZE_M / 2.0        # X per column
    r = (np.arange(HM_RES) + 0.5) * PX_M - SIZE_M / 2.0        # Z per row
    zz, xx = np.meshgrid(r, c, indexing="ij")                   # zz rows north→south
    grid = dem.sample_abs_xz(xx.ravel(), zz.ravel()).reshape(HM_RES, HM_RES)
    if h_min_abs is not None:
        return grid - h_min_abs
    return grid
