"""Synthetic, distributable glTF fixtures; no third-party assets."""
import json
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

AUDIT = Path(__file__).resolve().parents[1] / "tools" / "glb-layer-audit.py"


def asset(path, *, distinct=False, nodes=None, scenes=None):
    # Surface A in XY; B is vertical, displaced 10 units along X.
    points = [(0, 0, 0), (2, 0, 0), (0, 2, 0),
              (10.5, .5, -1), (10.5, .5, 1), (10.5, 1.5, .5)]
    bin_data = struct.pack("<18f", *(v for p in points for v in p))
    pa = {"attributes": {"POSITION": 0}, "material": 0}
    pb = {"attributes": {"POSITION": 1}, "material": 1}
    doc = {
        "asset": {"version": "2.0"}, "buffers": [{"byteLength": len(bin_data)}],
        "bufferViews": [{"buffer": 0, "byteOffset": 36*i, "byteLength": 36}
                        for i in range(2)],
        "accessors": [{"bufferView": i, "componentType": 5126,
                       "count": 3, "type": "VEC3"} for i in range(2)],
        "materials": [{"name": "Outer"}, {"name": "Lining"}],
        "meshes": [{"primitives": [pa]}, {"primitives": [pb]}] if distinct
                  else [{"primitives": [pa, pb]}],
        "nodes": nodes if nodes is not None else [
            {"mesh": 0}, {"translation": [-9, 0, 0], "children": [2]},
            {"mesh": 1 if distinct else 0, "translation": [-1, 0, 0]}],
        "scenes": scenes if scenes is not None else [{"nodes": [0, 1]}],
        "scene": 0,
    }
    raw = json.dumps(doc).encode()
    raw += b" " * (-len(raw) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28+len(raw)+len(bin_data))
                     + struct.pack("<I4s", len(raw), b"JSON") + raw
                     + struct.pack("<I4s", len(bin_data), b"BIN\0") + bin_data)


class TransformAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "fixture.glb"

    def tearDown(self):
        self.tmp.cleanup()

    def run_audit(self, *args):
        return subprocess.run([sys.executable, str(AUDIT), str(self.path),
                               "--mesh", "0", "--surface-a", "Outer",
                               "--surface-b", "Lining", *args],
                              capture_output=True, text=True)

    def test_local_compatibility(self):
        asset(self.path)
        res = self.run_audit("--fail-on-crossings")
        self.assertEqual(res.returncode, 0, res.stderr)
        result = json.loads(res.stdout)
        self.assertEqual(result["noncoplanar_crossing_pairs"], 0)
        self.assertIn("NOT applied", result["warnings"][0])

    def test_hierarchy_and_instanced_surfaces(self):
        asset(self.path)
        res = self.run_audit("--apply-node-transforms", "--node-a", "0",
                             "--node-b", "2", "--fail-on-crossings")
        self.assertEqual(res.returncode, 1, res.stderr)
        result = json.loads(res.stdout)
        self.assertEqual(result["noncoplanar_crossing_pairs"], 1)
        self.assertEqual((result["node_a"], result["node_b"]), (0, 2))
        self.assertEqual(result["coordinate_space"], "scene")

    def test_distinct_mesh_and_column_major_matrix(self):
        matrix = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -10, 0, 0, 1]
        asset(self.path, distinct=True,
              nodes=[{"mesh": 0}, {"mesh": 1, "matrix": matrix}])
        res = self.run_audit("--apply-node-transforms", "--node-b", "1")
        self.assertEqual(res.returncode, 0, res.stderr)
        result = json.loads(res.stdout)
        self.assertEqual(result["noncoplanar_crossing_pairs"], 1)
        self.assertEqual(result["mesh_b"], 1)

    def test_trs_rotation_and_negative_scale(self):
        # Rz(pi) @ negative XY scale cancels rotation then translates B.
        asset(self.path, distinct=True,
              nodes=[{"mesh": 0}, {"mesh": 1, "translation": [-10, 0, 0],
                                   "rotation": [0, 0, 1, 0], "scale": [-1, -1, 1]}])
        res = self.run_audit("--apply-node-transforms", "--node-b", "1")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(json.loads(res.stdout)["noncoplanar_crossing_pairs"], 1)

    def test_node_outside_selected_scene_rejected(self):
        asset(self.path, distinct=True, scenes=[{"nodes": [0]}])
        res = self.run_audit("--apply-node-transforms", "--node-b", "2")
        self.assertEqual(res.returncode, 2)
        self.assertIn("not in the selected scene", res.stderr.lower())

    def test_invalid_quaternion_rejected(self):
        asset(self.path, nodes=[{"mesh": 0, "rotation": [0, 0, 0, 2]}, {"mesh": 0}])
        res = self.run_audit("--apply-node-transforms", "--node-a", "0")
        self.assertEqual(res.returncode, 2)
        self.assertIn("normalized", res.stderr.lower())

    def test_ambiguous_mesh_instance_fails_closed(self):
        asset(self.path)
        res = self.run_audit("--apply-node-transforms")
        self.assertEqual(res.returncode, 2)
        self.assertIn("multiple", res.stderr.lower())

    def test_singular_transform_rejected(self):
        asset(self.path, nodes=[{"mesh": 0, "scale": [0, 1, 1]}, {"mesh": 0}])
        res = self.run_audit("--apply-node-transforms", "--node-a", "0")
        self.assertEqual(res.returncode, 2)
        self.assertIn("singular", res.stderr.lower())

    def test_duplicate_parent_rejected(self):
        asset(self.path, nodes=[{"mesh": 0, "children": [2]},
                                {"children": [2]}, {"mesh": 0}])
        res = self.run_audit("--apply-node-transforms", "--node-a", "0")
        self.assertEqual(res.returncode, 2)
        self.assertIn("multiple", res.stderr.lower())

    def test_nodes_without_opt_in_rejected(self):
        asset(self.path)
        res = self.run_audit("--node-a", "0")
        self.assertEqual(res.returncode, 2)


if __name__ == "__main__":
    unittest.main()
