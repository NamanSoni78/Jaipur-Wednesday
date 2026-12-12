use jw_geo::{encode, evaluate, Recipe};
use serde::Deserialize;

#[derive(Deserialize)]
struct Vector {
    recipe: Recipe,
    lod: u8,
    tris: usize,
    crc32: u32,
}

#[test]
fn typescript_vectors() {
    let vectors: Vec<Vector> = serde_json::from_str(include_str!("vectors.json")).unwrap();
    for (i, v) in vectors.iter().enumerate() {
        let geometry = evaluate(&v.recipe, v.lod, &f64::sin_cos).unwrap();
        assert_eq!(
            geometry
                .values()
                .map(|m| m.indices.len() / 3)
                .sum::<usize>(),
            v.tris,
            "vector {i}"
        );
        assert_eq!(
            crc32fast::hash(&encode(&geometry)),
            v.crc32,
            "vector {i}: {:?}",
            v.recipe
        );
    }
}

#[test]
fn reject_unknown_and_unbounded_ops() {
    for input in [
        r#"{"parts":[{"op":"unknown"}]}"#,
        r#"{"parts":[{"op":"sphere","seg":1e12}]}"#,
    ] {
        let recipe: Recipe = serde_json::from_str(input).unwrap();
        assert!(evaluate(&recipe, 0, &f64::sin_cos).is_err());
    }
}
