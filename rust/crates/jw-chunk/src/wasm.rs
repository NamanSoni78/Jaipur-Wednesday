use super::{expand, mesh::Page};
use jw_fmt::{unpack, Kind};
use jw_height::Heightfield;
use wasm_bindgen::prelude::*;

fn error(e: impl std::fmt::Display) -> JsValue {
    JsValue::from_str(&e.to_string())
}

#[wasm_bindgen]
pub fn cloud_field(seed: u32) -> Vec<u8> {
    super::weather::cloud_field(seed)
}

#[wasm_bindgen]
pub fn decode_chunk(bytes: &[u8], generation: u32, item: u32) -> Result<Vec<u8>, JsValue> {
    unpack(bytes, Kind::Chunk, generation, item)
        .and_then(expand)
        .map_err(error)
}

#[wasm_bindgen]
pub struct Residency(Vec<f32>);

#[wasm_bindgen]
impl Residency {
    #[wasm_bindgen(constructor)]
    pub fn new(sizes: Vec<f32>) -> Result<Self, JsValue> {
        if !sizes.len().is_multiple_of(3) || sizes.iter().any(|v| !v.is_finite() || *v < 0.) {
            return Err(error("invalid recipe bounds"));
        }
        Ok(Self(sizes))
    }

    pub fn chunk(
        &self,
        bytes: &[u8],
        generation: u32,
        item: u32,
        x: f32,
        z: f32,
    ) -> Result<Vec<u8>, JsValue> {
        unpack(bytes, Kind::Chunk, generation, item)
            .and_then(|data| {
                super::expand_for_ring(data, Some((self.0.as_chunks::<3>().0, [x, z])))
            })
            .map_err(error)
    }
}

#[wasm_bindgen]
pub fn decode_catalog(bytes: &[u8], generation: u32) -> Result<Vec<u8>, JsValue> {
    unpack(bytes, Kind::Catalog, generation, 0)
        .map(Vec::from)
        .map_err(error)
}

#[wasm_bindgen]
pub fn decode_atlas(bytes: &[u8], generation: u32, item: u32) -> Result<Vec<u8>, JsValue> {
    let ktx = unpack(bytes, Kind::Atlas, generation, item).map_err(error)?;
    let (edge, format) = if item == 513 {
        (512_u32, 145_u32)
    } else {
        (item, 146_u32)
    };
    if ktx.len() < 80
        || ktx[..12] != *b"\xabKTX 20\xbb\r\n\x1a\n"
        || ktx[12..16] != format.to_le_bytes()
        || ktx[20..24] != edge.to_le_bytes()
        || ktx[24..28] != edge.to_le_bytes()
    {
        return Err(error("expected BC7 KTX2 array"));
    }
    Ok(ktx.to_vec())
}

#[wasm_bindgen]
pub struct MeshPage(Page);

#[wasm_bindgen]
impl MeshPage {
    #[wasm_bindgen(constructor)]
    pub fn new(bytes: &[u8], generation: u32, item: u32) -> Result<MeshPage, JsValue> {
        let data = unpack(bytes, Kind::Mesh, generation, item).map_err(error)?;
        Page::parse(data.to_vec()).map(MeshPage).map_err(error)
    }
    pub fn geometry(&self, id: u32) -> Result<Vec<u8>, JsValue> {
        self.0.geometry(id).map(Vec::from).map_err(error)
    }
    pub fn build(&self, ids: &[u32]) -> Result<Vec<u8>, JsValue> {
        self.0.build(ids).map_err(error)
    }
}

// For unbaked recipe previews and cross-language parity. The browser's own
// sin/cos avoid libm last-bit differences on near-cancelling rotations.
#[wasm_bindgen]
extern "C" {
    #[wasm_bindgen(js_namespace = Math)]
    fn sin(x: f64) -> f64;
    #[wasm_bindgen(js_namespace = Math)]
    fn cos(x: f64) -> f64;
}

#[wasm_bindgen]
pub fn evaluate_recipe(json: &[u8], lod: u8) -> Result<Vec<u8>, JsValue> {
    let recipe = serde_json::from_slice(json).map_err(error)?;
    let result = jw_geo::evaluate(&recipe, lod, &|t| (sin(t), cos(t))).map_err(error)?;
    Ok(jw_geo::encode(&result))
}

#[wasm_bindgen]
pub struct Terrain(Heightfield);

#[wasm_bindgen]
impl Terrain {
    #[wasm_bindgen(constructor)]
    pub fn new(raw: &[u8], res: usize, side: f64) -> Result<Terrain, JsValue> {
        Heightfield::new(raw, res, side).map(Terrain).map_err(error)
    }
    pub fn from_pack(bytes: &[u8], generation: u32) -> Result<Terrain, JsValue> {
        unpack(bytes, Kind::Height, generation, 0)
            .and_then(Heightfield::decode)
            .map(Terrain)
            .map_err(error)
    }
    pub fn lattice(&self, intervals: usize) -> Result<Vec<f32>, JsValue> {
        self.0.lattice(intervals).map_err(error)
    }
    pub fn road_mask(
        &self,
        x0: f64,
        z0: f64,
        edge: usize,
        boxes: &[f64],
    ) -> Result<Vec<u8>, JsValue> {
        jw_height::road_mask(x0, z0, edge, boxes).map_err(error)
    }
    pub fn height(&self, x: f64, z: f64) -> f64 {
        self.0.height(x, z)
    }
    pub fn surface(&self, x: f64, z: f64, chunk: f64, n: u32) -> f64 {
        self.0.surface(x, z, chunk, n)
    }
    pub fn average(&self, x: f64, z: f64, width: f64, n: u32) -> f64 {
        self.0.average(x, z, width, n)
    }
    pub fn normal(&self, x: f64, z: f64, r: f64) -> Vec<f64> {
        self.0.normal(x, z, r).to_vec()
    }
    pub fn ray(&self, origin: &[f64], direction: &[f64], limit: f64) -> Option<f64> {
        self.0
            .ray(origin.try_into().ok()?, direction.try_into().ok()?, limit)
    }
    /// Inputs: xyz, rotation degrees, slab width/top/depth. Outputs: DEM,
    /// triangle, pivot minus DEM, centre/min/max clearance in metres.
    pub fn grade(&self, queries: &[f64]) -> Result<Vec<f64>, JsValue> {
        let (rows, extra) = queries.as_chunks::<7>();
        if !extra.is_empty() {
            return Err(error("incomplete grade query"));
        }
        let mut out = Vec::with_capacity(rows.len() * 6);
        for &[x, y, z, rotation, w, top, d] in rows {
            out.extend(self.0.grade([x, y, z], rotation, [w, top, d]).values());
        }
        Ok(out)
    }
}

#[wasm_bindgen]
pub struct Visibility(super::visibility::Visibility);

#[wasm_bindgen]
impl Visibility {
    #[wasm_bindgen(constructor)]
    pub fn new() -> Visibility {
        Visibility(super::visibility::Visibility::default())
    }
    pub fn add(&mut self, id: u32, data: &[f32]) -> Result<(), JsValue> {
        self.0.add(id, data).map_err(error)
    }
    pub fn remove(&mut self, id: u32) {
        self.0.remove(id);
    }
    pub fn update(&mut self, view: &[f32]) -> Result<usize, JsValue> {
        self.0
            .update(view.try_into().map_err(|_| error("bad view"))?);
        Ok(self.0.changes().len())
    }
    pub fn changes(&self) -> Vec<u32> {
        self.0.changes().to_vec()
    }
}
