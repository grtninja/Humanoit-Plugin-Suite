#!/usr/bin/env python3
"""Local read-only, mesh-local authored GLB garment layer crossing audit.

This is a geometric QA utility, not a renderer, skinning evaluator, or cloth
solver. Requires NumPy. No assets, network access, model weights or installs.
"""
import argparse
import itertools
import json
import struct
import sys
from pathlib import Path

import numpy as np


def load_glb(path):
    with Path(path).open("rb") as f:
        magic, version, size = struct.unpack("<4sII", f.read(12))
        if magic != b"glTF" or version != 2 or size != Path(path).stat().st_size:
            raise ValueError("Expected a complete glTF 2.0 binary (GLB) file")
        n, kind = struct.unpack("<I4s", f.read(8))
        if kind != b"JSON" or n > size - 20:
            raise ValueError("Invalid GLB JSON chunk")
        doc = json.loads(f.read(n))
        n, kind = struct.unpack("<I4s", f.read(8))
        if kind != b"BIN\0" or n > size - f.tell():
            raise ValueError("Expected the embedded GLB BIN chunk")
        binary = f.read(n)
    if doc.get("buffers", [{}])[0].get("uri"):
        raise ValueError("External buffers are not supported; use embedded GLB")
    return doc, binary


def accessor(doc, binary, index, role):
    a = doc["accessors"][index]
    if "sparse" in a or "bufferView" not in a:
        raise ValueError("Sparse or missing bufferView accessors are unsupported")
    v = doc["bufferViews"][a["bufferView"]]
    if v.get("buffer", 0) != 0:
        raise ValueError("Only embedded buffer 0 is supported")
    component = a["componentType"]
    kind = a["type"]
    if role == "position" and (component != 5126 or kind != "VEC3"):
        raise ValueError("POSITION must be float VEC3")
    if role == "index" and (component not in (5121, 5123, 5125) or kind != "SCALAR"):
        raise ValueError("Indices must be unsigned scalar")
    dtype = np.dtype({5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[component])
    width = 3 if role == "position" else 1
    row_bytes = dtype.itemsize * width
    stride = int(v.get("byteStride", row_bytes))
    count = int(a["count"])
    view_start = int(v.get("byteOffset", 0))
    offset = view_start + int(a.get("byteOffset", 0))
    limit = view_start + int(v["byteLength"])
    if count < 0 or stride < row_bytes or offset < view_start or limit > len(binary):
        raise ValueError("Invalid accessor layout")
    if count and offset + (count-1)*stride + row_bytes > limit:
        raise ValueError("Accessor exceeds its bufferView")
    return np.ndarray((count, width), dtype=dtype, buffer=binary,
                      offset=offset, strides=(stride, dtype.itemsize))


def selected_triangles(doc, binary, mesh, material, row_range):
    out = []
    for p in doc["meshes"][mesh]["primitives"]:
        mat_index = p.get("material")
        if mat_index is None or doc["materials"][mat_index].get("name") != material:
            continue
        if p.get("mode", 4) != 4:
            raise ValueError("Selected material must use TRIANGLES primitives")
        pos = accessor(doc, binary, p["attributes"]["POSITION"], "position")
        ids = (accessor(doc, binary, p["indices"], "index").reshape(-1)
               if "indices" in p else np.arange(len(pos), dtype=np.int64))
        if len(ids) % 3 or (len(ids) and ids.max() >= len(pos)):
            raise ValueError("Invalid triangle index array")
        faces = ids.reshape(-1, 3)
        if row_range:
            start, stop = row_range
            faces = faces[((faces >= start) & (faces <= stop)).all(axis=1)]
        if len(faces):
            out.append(pos[faces].astype(np.float64))
    if not out:
        raise ValueError(f"No selected triangles for material {material!r}")
    triangles = np.concatenate(out)
    if not np.isfinite(triangles).all():
        raise ValueError("Non-finite geometry")
    return triangles


def interior_crossings(a, b, epsilon=1e-6):
    """Noncoplanar segment/triangle intersections, excluding shared boundaries."""
    hit = np.zeros(len(a), dtype=bool)
    for q, r in ((a, b), (b, a)):
        e1, e2 = r[:, 1]-r[:, 0], r[:, 2]-r[:, 0]
        for edge in range(3):
            p = q[:, edge]
            d = q[:, (edge+1) % 3]-p
            h = np.cross(d, e2)
            det = np.einsum("ij,ij->i", e1, h)
            # Scale-aware determinant rejection for different mesh units.
            scale = np.linalg.norm(d, axis=1)*np.linalg.norm(e1, axis=1)*np.linalg.norm(e2, axis=1)
            valid = np.abs(det) > np.maximum(1e-30, scale*1e-10)
            inv = np.divide(1, det, out=np.zeros_like(det), where=valid)
            s = p-r[:, 0]
            u = np.einsum("ij,ij->i", s, h)*inv
            qv = np.cross(s, e1)
            v = np.einsum("ij,ij->i", d, qv)*inv
            t = np.einsum("ij,ij->i", e2, qv)*inv
            hit |= valid & (u > epsilon) & (v > epsilon) & (u+v < 1-epsilon) & (t > epsilon) & (t < 1-epsilon)
    return hit


def audit(a, b, cell, pair_limit, bin_limit):
    lo, hi = b.min(1), b.max(1)
    alo, ahi = a.min(1), a.max(1)
    origin = np.minimum(alo.min(0), lo.min(0))
    bins = {}
    bin_entries = 0
    def cells(l, u):
        l = np.floor((l-origin)/cell).astype(np.int64)
        u = np.floor((u-origin)/cell).astype(np.int64)
        count = int(u[0]-l[0]+1)*int(u[1]-l[1]+1)*int(u[2]-l[2]+1)
        if count > bin_limit:
            raise ValueError("Triangle spans too many cells; increase --cell-size")
        return itertools.product(*(range(int(x), int(y)+1) for x, y in zip(l, u)))
    for i,(l,u) in enumerate(zip(lo,hi)):
        for k in cells(l,u):
            bin_entries += 1
            if bin_entries > bin_limit:
                raise ValueError("Grid budget exceeded; increase --cell-size")
            bins.setdefault(k,[]).append(i)
    pa,pb=[],[]
    result_a,result_b=set(),set()
    crossings=0
    tested=0
    def flush():
        nonlocal crossings
        if not pa:return
        aa,bb=np.asarray(pa),np.asarray(pb)
        hit=interior_crossings(a[aa],b[bb]); aa,bb=aa[hit],bb[hit]
        crossings+=len(aa);result_a.update(aa.tolist());result_b.update(bb.tolist())
        pa.clear();pb.clear()
    for i,(l,u) in enumerate(zip(alo,ahi)):
        c=set()
        for k in cells(l,u):c.update(bins.get(k,()))
        if not c:continue
        c=np.fromiter(c,np.int64)
        c=c[(lo[c]<=u).all(1)&(hi[c]>=l).all(1)]
        tested+=len(c)
        if tested>pair_limit:raise ValueError("Candidate pair budget exceeded; no partial result")
        pa.extend([i]*len(c));pb.extend(c.tolist())
        if len(pa)>50_000:flush()
    flush()
    return {"candidate_triangle_pairs":tested,"noncoplanar_crossing_pairs":crossings,
            "surface_a_crossing_triangles":len(result_a),"surface_b_crossing_triangles":len(result_b)}


def parse_range(s):
    try:
        a,b=map(int,s.split(":"))
        if a<0 or b<a:raise ValueError()
        return a,b
    except ValueError:
        raise argparse.ArgumentTypeError("Expected inclusive START:END POSITION accessor rows")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("glb",type=Path)
    ap.add_argument("--mesh",type=int,required=True,help="glTF mesh index; both surfaces share mesh-local coordinates")
    ap.add_argument("--surface-a",required=True,help="Exact glTF material name")
    ap.add_argument("--surface-b",required=True,help="Exact glTF material name")
    ap.add_argument("--surface-a-rows",type=parse_range)
    ap.add_argument("--surface-b-rows",type=parse_range)
    ap.add_argument("--cell-size",type=float,help="Spatial grid size in mesh-local units; auto if omitted")
    ap.add_argument("--max-pairs",type=int,default=10_000_000)
    ap.add_argument("--max-grid-entries",type=int,default=2_000_000)
    ap.add_argument("--fail-on-crossings",action="store_true",help="Exit 1 when any crossing is reported")
    args=ap.parse_args()
    try:
        if args.mesh<0 or args.surface_a==args.surface_b or args.max_pairs<1 or args.max_grid_entries<1:
            raise ValueError("Choose distinct material surfaces, valid mesh index and positive budgets")
        doc,binary=load_glb(args.glb)
        a=selected_triangles(doc,binary,args.mesh,args.surface_a,args.surface_a_rows)
        b=selected_triangles(doc,binary,args.mesh,args.surface_b,args.surface_b_rows)
        span=np.maximum(a.max((0,1)),b.max((0,1)))-np.minimum(a.min((0,1)),b.min((0,1)))
        cell=args.cell_size if args.cell_size is not None else float(span.max()/40)
        if not np.isfinite(cell) or cell<=0:raise ValueError("Cell size must be finite and positive")
        if not np.isfinite(span/cell).all() or float((span/cell).max())>1e8:raise ValueError("Grid size is unsafe for geometry bounds")
        result=audit(a,b,cell,args.max_pairs,args.max_grid_entries)
        print(json.dumps({"scope":"authored mesh-local geometry; no skinning, transforms, coplanar overlap or runtime simulation",
            "mesh":args.mesh,"surface_a":args.surface_a,"surface_b":args.surface_b,
            "surface_a_rows":args.surface_a_rows,"surface_b_rows":args.surface_b_rows,
            "surface_a_triangles":len(a),"surface_b_triangles":len(b),"cell_size":cell,**result},indent=2))
        return 1 if args.fail_on_crossings and result["noncoplanar_crossing_pairs"] else 0
    except (OSError,ValueError,KeyError,IndexError,struct.error) as exc:
        print(f"Audit failed: {exc}",file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())