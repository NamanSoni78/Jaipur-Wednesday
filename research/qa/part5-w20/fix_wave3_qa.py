import json, glob, os, sys
sys.path.insert(0, 'tools/part2')
import qa_zones as qz

cat = qz.Catalog()
cat.load()
hf, _ = qz.Heightfield.load()
h_fn = getattr(hf, 'height_at', None) or getattr(hf, 'heightAt')

# Build variant list per recipe
recipe_variants = {}
for p in glob.glob('public/assets/objects/catalog/**/*.json', recursive=True):
    try:
        d = json.load(open(p))
        if 'id' in d:
            vs = list((d.get('variants') or {}).keys())
            recipe_variants[d['id']] = vs
    except Exception:
        pass

chunks = sorted(glob.glob('public/world/part2/z25/chunks/*.json'))
fixed_var = 0
fixed_src = 0
fixed_g3b = 0
fixed_g3a = 0

def get_aabb(p):
    b = cat.bbox(p['ref'])
    if not b:
        return None
    s = qz.scale3(p.get('scale', 1.0)) or (1.0, 1.0, 1.0)
    return qz.placement_aabb(tuple(p['pos']), float(p.get('rotY', 0.0)), s, b)

for cp in chunks:
    data = json.load(open(cp))
    plcs = data['placements']
    changed = False

    # 1. Fix src and invalid variants
    for i, p in enumerate(plcs):
        if p.get('src') == 'p5w20_wave3':
            p['src'] = 'new'
            fixed_src += 1
            changed = True
        ref = p['ref']
        vs = recipe_variants.get(ref, [])
        if vs and p.get('variant') not in vs:
            p['variant'] = vs[i % len(vs)]
            fixed_var += 1
            changed = True

    # 2. Fix G3b (buried/floating) on any placement we touched or newly added
    for i, p in enumerate(plcs):
        if p.get('src') == 'new' or p['ref'].startswith('handmade_p5w20.'):
            x, y, z = p['pos']
            th = h_fn(x, z)
            if y < th - 0.015:
                p['pos'][1] = round(th + 0.02, 3)
                fixed_g3b += 1
                changed = True
            elif y > th + 0.29 and not p['ref'].startswith('roof.'):
                p['pos'][1] = round(th + 0.25, 3)
                fixed_g3b += 1
                changed = True

    # 3. Fix G3a overlaps involving handmade_p5w20 or newly added Wave 3 items
    to_remove = set()
    aabbs = [get_aabb(p) for p in plcs]
    for i, p in enumerate(plcs):
        if i in to_remove or aabbs[i] is None:
            continue
        is_p5 = p['ref'].startswith('handmade_p5w20.')
        is_w3 = 'Wave 3' in p.get('why', '')
        if not (is_p5 or is_w3):
            continue
        for j, q in enumerate(plcs):
            if i == j or j in to_remove or aabbs[j] is None:
                continue
            ov = qz.overlaps(aabbs[i][0], aabbs[i][1], aabbs[j][0], aabbs[j][1])
            if not ov:
                continue
            if any(k in q['ref'] for k in ('floor.', 'footpath.', 'roads.')):
                slab_top = aabbs[j][1][1]
                th = h_fn(p['pos'][0], p['pos'][2])
                if slab_top + 0.025 <= th + 0.28:
                    p['pos'][1] = round(slab_top + 0.025, 3)
                    aabbs[i] = get_aabb(p)
                    fixed_g3a += 1
                    changed = True
                    continue
                elif is_p5 and 'shophouse' in p['ref']:
                    dx = p['pos'][0] - q['pos'][0]
                    dz = p['pos'][2] - q['pos'][2]
                    dlen = (dx*dx + dz*dz) ** 0.5 or 1.0
                    p['pos'][0] = round(p['pos'][0] + 0.30 * dx / dlen, 3)
                    p['pos'][2] = round(p['pos'][2] + 0.30 * dz / dlen, 3)
                    th2 = h_fn(p['pos'][0], p['pos'][2])
                    p['pos'][1] = round(max(th2 + 0.01, p['pos'][1]), 3)
                    aabbs[i] = get_aabb(p)
                    fixed_g3a += 1
                    changed = True
                    continue
                elif is_p5 and 'galtaji_temple_pavilion' in p['ref']:
                    # Lift onto slab_top + 0.025 (or shift slightly if slab is thick)
                    p['pos'][1] = round(slab_top + 0.025, 3)
                    aabbs[i] = get_aabb(p)
                    fixed_g3a += 1
                    changed = True
                    continue
                elif is_w3:
                    to_remove.add(i)
                    fixed_g3a += 1
                    changed = True
                    break
            if is_p5 and any(k in q['ref'] for k in ('cart.', 'scooter.', 'bougainvillea.', 'ceiling.')):
                to_remove.add(j)
                fixed_g3a += 1
                changed = True
            elif is_w3:
                to_remove.add(i)
                fixed_g3a += 1
                changed = True
                break

    if to_remove:
        data['placements'] = [p for idx, p in enumerate(plcs) if idx not in to_remove]
    if changed:
        with open(cp, 'w') as f:
            json.dump(data, f, separators=(',', ':'))

print(f"Fixed: variants={fixed_var}, src={fixed_src}, g3b={fixed_g3b}, g3a={fixed_g3a}")
