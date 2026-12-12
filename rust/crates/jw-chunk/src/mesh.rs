//! Small, independently addressable pages. A page is for one LOD and stores
//! material metadata next to canonical Float32/u32 geometry. Assemble only
//! requested recipes, so visiting one chunk never expands the entire catalog.
use jw_fmt::{invalid, words, Reader};
use std::io::Result;

pub struct Page {
    data: Vec<u8>,
    offsets: Vec<usize>,
    first: u32,
}

pub fn pack_page(first: u32, records: &[Vec<u8>]) -> Vec<u8> {
    let mut out = Vec::new();
    words(&mut out, &[first, records.len() as u32]);
    let mut next = (3 + records.len()) * 4;
    for record in records {
        words(&mut out, &[next as u32]);
        next += record.len();
    }
    words(&mut out, &[next as u32]);
    for record in records {
        out.extend(record);
    }
    out
}

impl Page {
    pub fn parse(data: Vec<u8>) -> Result<Self> {
        let mut r = Reader::new(&data);
        let first = r.word()?;
        let count = r.count(4096)?;
        let mut offsets = Vec::with_capacity(count + 1);
        let mut min = (count + 3) * 4;
        for _ in 0..=count {
            let p = r.count(data.len())?;
            if p < min || p % 4 != 0 {
                return Err(invalid("invalid page offset"));
            }
            offsets.push(p);
            min = p;
        }
        if min != data.len() {
            return Err(invalid("page length mismatch"));
        }
        Ok(Self {
            data,
            offsets,
            first,
        })
    }
    fn record(&self, id: u32) -> Result<(&[u8], &[u8])> {
        let idx = id
            .checked_sub(self.first)
            .ok_or_else(|| invalid("below page"))? as usize;
        if idx >= self.offsets.len() - 1 {
            return Err(invalid("above page"));
        }
        let data = &self.data[self.offsets[idx]..self.offsets[idx + 1]];
        let mut r = Reader::new(data);
        let count = r.count(65_536)?;
        Ok((r.take(count * 4)?, &data[4 + count * 4..]))
    }
    pub fn geometry(&self, id: u32) -> Result<&[u8]> {
        Ok(self.record(id)?.1)
    }
    pub fn build(&self, ids: &[u32]) -> Result<Vec<u8>> {
        if ids.len() >= self.offsets.len() {
            return Err(invalid("too many requested meshes"));
        }
        let mut visited = vec![false; self.offsets.len() - 1];
        let mut out = Vec::new();
        words(&mut out, &[ids.len() as u32]);
        for &id in ids {
            let (materials, data) = self.record(id)?;
            let flag = &mut visited[(id - self.first) as usize];
            if *flag {
                return Err(invalid("duplicate recipe request"));
            }
            *flag = true;
            merge(&mut out, id, materials, data)?;
        }
        Ok(out)
    }
}

struct Part<'a> {
    style: u16,
    n: usize,
    pos: &'a [u8],
    normal: &'a [u8],
    uv: &'a [u8],
    index: &'a [u8],
}

/// Merge by alpha policy. The table index replaces eleven repeated floats
/// of colour, roughness, atlas, emission and variant flags per vertex.
fn merge(out: &mut Vec<u8>, id: u32, materials: &[u8], data: &[u8]) -> Result<()> {
    let mut r = Reader::new(data);
    let mut buckets: [Vec<Part>; 3] = Default::default();
    let mut total = 0;
    let count = r.count(materials.len() / 4)?;
    for _ in 0..count {
        let slot = r.count(65_535)?;
        let tag = materials
            .as_chunks::<4>()
            .0
            .get(slot)
            .ok_or_else(|| invalid("missing material"))?;
        let bucket = buckets
            .get_mut(tag[3] as usize)
            .ok_or_else(|| invalid("unknown alpha policy"))?;
        let n = r.count(2_000_000)?;
        let length = r.count(12_000_000)?;
        if n == 0 || length % 3 != 0 || tag[2] != 0 {
            return Err(invalid("invalid geometry record"));
        }
        if bucket.is_empty() {
            total += 1;
        }
        bucket.push(Part {
            style: u16::from_le_bytes([tag[0], tag[1]]),
            n,
            pos: r.take(n * 12)?,
            normal: r.take(n * 12)?,
            uv: r.take(n * 8)?,
            index: r.take(length * 4)?,
        });
    }
    r.finish()?;
    words(out, &[id, total]);
    for (bucket, parts) in buckets.iter().enumerate() {
        if parts.is_empty() {
            continue;
        }
        let vertices = parts.iter().map(|p| p.n).sum::<usize>();
        let indices = parts.iter().map(|p| p.index.len() / 4).sum::<usize>();
        words(out, &[bucket as u32, vertices as u32, indices as u32]);
        out.reserve(34 * vertices + 4 * indices + 2);
        for p in parts {
            out.extend(p.pos);
        }
        for p in parts {
            out.extend(p.normal);
        }
        for p in parts {
            out.extend(p.uv);
        }
        for p in parts {
            for _ in 0..p.n {
                out.extend(p.style.to_le_bytes());
            }
        }
        if vertices % 2 == 1 {
            out.extend([0; 2]);
        }
        let mut base = 0u32;
        for p in parts {
            for word in p.index.as_chunks::<4>().0 {
                let local = u32::from_le_bytes(*word);
                if local as usize >= p.n {
                    return Err(invalid("out of range index"));
                }
                out.extend((local + base).to_le_bytes());
            }
            base += p.n as u32;
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn offsets_and_index_validation() {
        let mut body = Vec::new();
        words(&mut body, &[1, 1 << 24 | 42, 1, 0, 3, 3]);
        body.extend([0; 96]);
        words(&mut body, &[0, 1, 2]);
        let page = Page::parse(pack_page(8, &[body.clone()])).unwrap();
        assert_eq!(page.geometry(8).unwrap(), &body[8..]);
        let encoded = page.build(&[8]).unwrap();
        assert_eq!(encoded.len(), 24 + 96 + 8 + 12);
        assert_eq!(encoded[120..128], [42, 0, 42, 0, 42, 0, 0, 0]);
        assert!(page.build(&[7]).is_err());
        assert!(page.build(&[9]).is_err());
        body.pop();
        assert!(Page::parse(pack_page(8, &[body])).is_err());
    }
}
