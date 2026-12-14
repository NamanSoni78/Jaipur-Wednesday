//! JWPK v1. Fixed-width little-endian header, followed by a bounded payload.
//! Offsets always refer to decompressed bytes. HTTP compression is independent.
#![forbid(unsafe_code)]

use bincode::Options;
use serde::{Deserialize, Serialize};
use std::io::{Error, ErrorKind, Result};

pub const VERSION: u16 = 1;
pub const HEADER: usize = 24;
pub const MAX_BYTES: usize = 128 * 1024 * 1024;

#[derive(Clone, Copy, Debug)]
#[repr(u16)]
pub enum Kind {
    Mesh = 1,
    Chunk = 2,
    Height = 3,
    Sources = 4,
    Atlas = 5,
    Catalog = 6,
}

#[derive(Serialize, Deserialize)]
struct Header {
    magic: [u8; 4],
    version: u16,
    kind: u16,
    generation: u32,
    item: u32,
    bytes: u32,
    crc: u32,
}

pub fn invalid(message: impl Into<String>) -> Error {
    Error::new(ErrorKind::InvalidData, message.into())
}

fn codec() -> impl Options {
    bincode::DefaultOptions::new()
        .with_little_endian()
        .with_fixint_encoding()
        .with_limit(MAX_BYTES as u64)
        .reject_trailing_bytes()
}

pub fn pack(kind: Kind, generation: u32, item: u32, payload: &[u8]) -> Result<Vec<u8>> {
    if payload.len() > MAX_BYTES {
        return Err(invalid("JWPK payload too large"));
    }
    let header = Header {
        magic: *b"JWPK",
        version: VERSION,
        kind: kind as u16,
        generation,
        item,
        bytes: payload.len() as u32,
        crc: crc32fast::hash(payload),
    };
    let mut out = Vec::with_capacity(HEADER + payload.len());
    codec()
        .serialize_into(&mut out, &header)
        .map_err(|e| invalid(e.to_string()))?;
    out.extend(payload);
    Ok(out)
}

pub fn unpack(bytes: &[u8], kind: Kind, generation: u32, item: u32) -> Result<&[u8]> {
    let head = bytes
        .get(..HEADER)
        .ok_or_else(|| invalid("short JWPK header"))?;
    let h: Header = codec()
        .deserialize(head)
        .map_err(|e| invalid(e.to_string()))?;
    if h.magic != *b"JWPK"
        || h.version != VERSION
        || h.kind != kind as u16
        || h.generation != generation
        || h.item != item
    {
        return Err(invalid("wrong JWPK type, generation or id"));
    }
    let payload = &bytes[HEADER..];
    if payload.len() != h.bytes as usize
        || payload.len() > MAX_BYTES
        || h.crc != crc32fast::hash(payload)
    {
        return Err(invalid("JWPK size or checksum mismatch"));
    }
    Ok(payload)
}

/// Checked reader used for variable-length, 4-byte-aligned vertex and batch records.
/// Verify record spans before allocating any output from counts in a downloaded pack.
#[derive(Clone, Copy)]
pub struct Reader<'a>(&'a [u8]);

impl<'a> Reader<'a> {
    pub fn new(data: &'a [u8]) -> Self {
        Self(data)
    }
    pub fn take(&mut self, length: usize) -> Result<&'a [u8]> {
        if length > self.0.len() {
            return Err(invalid("truncated record"));
        }
        let (prefix, rest) = self.0.split_at(length);
        self.0 = rest;
        Ok(prefix)
    }
    pub fn word(&mut self) -> Result<u32> {
        Ok(u32::from_le_bytes(self.take(4)?.try_into().unwrap()))
    }
    pub fn count(&mut self, limit: usize) -> Result<usize> {
        let value = self.word()? as usize;
        if value > limit {
            return Err(invalid("invalid record count"));
        }
        Ok(value)
    }
    pub fn is_empty(&self) -> bool {
        self.0.is_empty()
    }
    pub fn finish(self) -> Result<()> {
        if self.0.is_empty() {
            Ok(())
        } else {
            Err(invalid("trailing bytes"))
        }
    }
}

pub fn words(out: &mut Vec<u8>, values: &[u32]) {
    for v in values {
        out.extend(v.to_le_bytes())
    }
}

pub fn floats(out: &mut Vec<u8>, values: &[f32]) {
    for v in values {
        out.extend(v.to_le_bytes())
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn corruption_and_version_skew_fail_closed() {
        let bytes = pack(Kind::Mesh, 42, 3, b"catalog").unwrap();
        assert_eq!(bytes.len(), HEADER + 7);
        assert_eq!(unpack(&bytes, Kind::Mesh, 42, 3).unwrap(), b"catalog");
        for i in 0..bytes.len() {
            let mut b = bytes.clone();
            b[i] ^= 1;
            assert!(unpack(&b, Kind::Mesh, 42, 3).is_err());
            assert!(unpack(&bytes[..i], Kind::Mesh, 42, 3).is_err());
        }
        assert!(unpack(&bytes, Kind::Chunk, 42, 3).is_err());
    }

    #[test]
    fn never_accept_short_or_extra_data() {
        let mut r = Reader::new(&[0xff; 5]);
        assert!(r.count(1000).is_err());
        assert!(r.take(2).is_err());
        assert!(r.finish().is_err());
    }
}
