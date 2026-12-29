import importlib.util
import json
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "glb-image-patch.py"
SPEC = importlib.util.spec_from_file_location("glb_image_patch", TOOL)
mod = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = mod
SPEC.loader.exec_module(mod)


def png(width=2, height=3, payload=b"pixel"):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(payload)) + chunk(b"IEND", b"")


def make_glb(image_bytes=None, view_length=None, *, views=None, images=None, accessors=None, extensions=None, unknown=None, unicode_json=False, textures=None, materials=None, extra_binary=b""):
    image_bytes = png() if image_bytes is None else image_bytes
    padded = image_bytes + bytes(max(0, (4 - len(image_bytes) % 4) % 4))
    binary = bytearray(padded + extra_binary)
    if view_length is None:
        view_length = len(image_bytes)
    if views is None:
        views = [{"buffer": 0, "byteOffset": 0, "byteLength": view_length}]
    if images is None:
        images = [{"name": "synthetic", "bufferView": 0, "mimeType": "image/png"}]
    doc = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(binary)}], "bufferViews": views, "images": images, "accessors": accessors or []}
    if textures is not None:
        doc["textures"] = textures
    if materials is not None:
        doc["materials"] = materials
    if extensions is not None:
        doc["extensions"] = extensions
    if unicode_json:
        doc["asset"]["generator"] = "工具 é"
    raw_json = json.dumps(doc, separators=(",", ":"), ensure_ascii=not unicode_json).encode()
    raw_json += b" " * ((-len(raw_json)) % 4)
    chunks = struct.pack("<I4s", len(raw_json), b"JSON") + raw_json
    chunks += struct.pack("<I4s", len(binary), b"BIN\0") + binary
    for kind, data in unknown or []:
        chunks += struct.pack("<I4s", len(data), kind) + data
    return struct.pack("<4sII", b"glTF", 2, 12 + len(chunks)) + chunks


class GlbImagePatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.source = self.root / "source.glb"
        self.source.write_bytes(make_glb())

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(TOOL), *map(str, args)], capture_output=True, text=True)

    def assert_not_ready(self, pattern, image_index=0):
        with mod.GlbFile.open(self.source) as glb:
            with self.assertRaisesRegex(ValueError, pattern):
                mod.assert_patch_ready(glb, image_index)

    def test_png_integrity_reports_dimensions_and_rejects_bad_signature(self):
        self.assertEqual(mod.validate_png(png()), (2, 3))
        with self.assertRaisesRegex(ValueError, "signature"):
            mod.validate_png(b"x" + png()[1:])

    def test_png_integrity_rejects_truncation_bad_crc_missing_or_nonfinal_iend_and_trailing_data(self):
        good = png()
        with self.assertRaises(ValueError): mod.validate_png(good[:-2])
        bad_crc = bytearray(good); bad_crc[29] ^= 1
        with self.assertRaisesRegex(ValueError, "CRC"): mod.validate_png(bytes(bad_crc))
        with self.assertRaises(ValueError): mod.validate_png(good[:-16] + good[-12:])
        with self.assertRaises(ValueError): mod.validate_png(good + b"extra")

    def test_png_rejects_bad_dimensions_and_chunk_bounds(self):
        with self.assertRaisesRegex(ValueError, "dimensions"):
            mod.validate_png(png(width=0))
        with self.assertRaisesRegex(ValueError, "chunk"):
            mod.validate_png(png()[:20] + b"\xff\xff\xff\xff" + png()[24:])

    def test_parse_glb_accepts_unknown_chunks_and_requires_aligned_json_bin_first(self):
        path = self.root / "unknown.glb"
        path.write_bytes(make_glb(unknown=[(b"JUNK", b"1234")]))
        with mod.GlbFile.open(path) as parsed:
            self.assertEqual([c.kind for c in parsed.chunks], [b"JSON", b"BIN\0", b"JUNK"])
        raw = bytearray(path.read_bytes()); struct.pack_into("<I", raw, 8, len(raw) - 1)
        path.write_bytes(raw)
        with self.assertRaises(ValueError): mod.GlbFile.open(path)

    def test_parse_glb_rejects_invalid_header_chunk_order_and_alignment(self):
        variants = []
        raw = bytearray(make_glb()); raw[:4] = b"nope"; variants.append(raw)
        raw = bytearray(make_glb()); raw[12 + 4:12 + 8] = b"BIN\0"; variants.append(raw)
        raw = bytearray(make_glb()); struct.pack_into("<I", raw, 12, 3); variants.append(raw)
        for i, raw in enumerate(variants):
            path = self.root / f"bad{i}.glb"; path.write_bytes(raw)
            with self.subTest(i=i), self.assertRaises(ValueError): mod.GlbFile.open(path)

    def test_inspect_lists_image_metadata_and_safe_patch_readiness(self):
        result = self.run_cli("inspect", self.source)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["images"][0]["index"], 0)
        self.assertEqual(report["images"][0]["mimeType"], "image/png")
        self.assertEqual(report["images"][0]["length"], len(png()))
        self.assertEqual(report["images"][0]["sha256"], __import__("hashlib").sha256(png()).hexdigest())
        self.assertTrue(report["images"][0]["patch_ready"])

    def test_inspect_marks_shared_references_not_patchable(self):
        self.source.write_bytes(make_glb(images=[{"bufferView": 0, "mimeType": "image/png"}, {"bufferView": 0, "mimeType": "image/png"}]))
        result = self.run_cli("inspect", self.source)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertFalse(report["images"][0]["patch_ready"])
        self.assertIn("other image", " ".join(report["images"][0]["reasons"]))

    def test_resolves_single_core_and_extension_texture_binding(self):
        # Structural pointer fixture; the PNG is not a conformant WebP payload.
        self.source.write_bytes(make_glb(
            textures=[{"extensions": {"EXT_texture_webp": {"source": 0}}}],
            materials=[{"extensions": {"KHR_materials_clearcoat": {
                "clearcoatTexture": {"index": 0}}}}]))
        entry = json.loads(self.run_cli("inspect", self.source).stdout)["images"][0]
        self.assertTrue(entry["patch_ready"])
        self.assertFalse(entry["shared_image"])
        self.assertEqual(entry["texture_references"], [
            {"texture_index": 0, "path": "textures/0/extensions/EXT_texture_webp/source"}])
        self.assertEqual(entry["material_references"], [
            {"texture_index": 0, "path": "materials/0/extensions/KHR_materials_clearcoat/clearcoatTexture/index"}])

    def test_refuses_shared_image_by_two_textures_and_reports_all_material_slots(self):
        self.source.write_bytes(make_glb(
            textures=[{"source": 0}, {"extensions": {"EXT_texture_webp": {"source": 0}}}],
            materials=[{"pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}},
                       {"normalTexture": {"index": 1}}]))
        entry = json.loads(self.run_cli("inspect", self.source).stdout)["images"][0]
        self.assertFalse(entry["patch_ready"])
        self.assertTrue(entry["shared_image"])
        self.assertEqual([x["texture_index"] for x in entry["texture_references"]], [0, 1])
        self.assertEqual(len(entry["material_references"]), 2)
        self.assert_not_ready("shared image")

    def test_two_slots_on_one_texture_refuse_by_default_and_explicitly_acknowledge_all(self):
        self.source.write_bytes(make_glb(textures=[{"source": 0}], materials=[
            {"normalTexture": {"index": 0}, "emissiveTexture": {"index": 0}}]))
        entry = json.loads(self.run_cli("inspect", self.source).stdout)["images"][0]
        self.assertTrue(entry["shared_image"])
        self.assertFalse(entry["patch_ready"])
        before = self.source.read_bytes()
        replacement = self.root / "replace.png"; replacement.write_bytes(png(payload=b"other"))
        target = self.root / "patched.glb"
        args = ("replace-image", self.source, "--index", 0, "--expected-old-sha256",
                mod.sha256(png()), "--png", replacement, "--output", target)
        refused = self.run_cli(*args)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("shared image", refused.stderr)
        self.assertFalse(target.exists())
        accepted = self.run_cli(*args, "--allow-shared-image")
        self.assertEqual(accepted.returncode, 0, accepted.stderr)
        receipt = json.loads(accepted.stdout)
        self.assertTrue(receipt["shared_image"])
        self.assertEqual(len(receipt["material_references"]), 2)
        self.assertEqual(self.source.read_bytes(), before)

    def test_reports_extension_direct_thumbnail_with_material_as_shared(self):
        self.source.write_bytes(make_glb(textures=[{"source": 0}], materials=[
            {"normalTexture": {"index": 0}}],
            extensions={"VRMC_vrm": {"meta": {"thumbnailImage": 0}}}))
        entry = json.loads(self.run_cli("inspect", self.source).stdout)["images"][0]
        self.assertTrue(entry["shared_image"])
        self.assertEqual(entry["direct_image_references"], ["extensions/VRMC_vrm/meta/thumbnailImage"])
        self.assert_not_ready("shared image")

    def test_same_texture_core_and_extension_source_count_as_one_consumer(self):
        self.source.write_bytes(make_glb(
            textures=[{"source": 0, "extensions": {"EXT_texture_webp": {"source": 0}}}],
            materials=[{"normalTexture": {"index": 0}, "extras": {"customTexture": {"index": 0}}}]))
        entry = json.loads(self.run_cli("inspect", self.source).stdout)["images"][0]
        self.assertFalse(entry["shared_image"])
        self.assertTrue(entry["patch_ready"])
        self.assertEqual(len(entry["texture_references"]), 2)
        self.assertEqual(len(entry["material_references"]), 1)

    def test_legacy_vrm_material_and_thumbnail_share_image(self):
        self.source.write_bytes(make_glb(textures=[{"source": 0}], extensions={
            "VRM": {"materialProperties": [{"textureProperties": {"_MainTex": 0, "_Unused": -1}}],
                    "meta": {"texture": 0}}}))
        entry = json.loads(self.run_cli("inspect", self.source).stdout)["images"][0]
        self.assertTrue(entry["shared_image"])
        self.assertEqual(entry["material_references"], [{"texture_index": 0,
            "path": "extensions/VRM/materialProperties/0/textureProperties/_MainTex"}])
        self.assertEqual(entry["extension_texture_references"], [{"texture_index": 0,
            "path": "extensions/VRM/meta/texture"}])

    def test_image_based_light_direct_references_are_independent_consumers(self):
        self.source.write_bytes(make_glb(extensions={"EXT_lights_image_based": {
            "lights": [{"specularImages": [[0, 0]]}]}}))
        entry = json.loads(self.run_cli("inspect", self.source).stdout)["images"][0]
        self.assertTrue(entry["shared_image"])
        self.assertEqual(entry["direct_image_references"], [
            "extensions/EXT_lights_image_based/lights/0/specularImages/0/0",
            "extensions/EXT_lights_image_based/lights/0/specularImages/0/1"])

    def test_shared_opt_in_never_bypasses_buffer_view_alias(self):
        self.source.write_bytes(make_glb(
            textures=[{"source": 0}, {"source": 0}],
            images=[{"bufferView": 0, "mimeType": "image/png"},
                    {"bufferView": 0, "mimeType": "image/png"}]))
        with mod.GlbFile.open(self.source) as glb:
            with self.assertRaisesRegex(ValueError, "other image"):
                mod.assert_patch_ready(glb, 0, allow_shared_image=True)

    def test_compare_reports_image_changes_by_index_counts_and_nonimage_digest_multiset(self):
        other = self.root / "other.glb"
        other.write_bytes(make_glb(image_bytes=png(payload=b"different")))
        result = self.run_cli("compare", self.source, other, "--nonimage-bufferViews")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["image_counts"]["changed"], 1)
        self.assertEqual(report["images"][0]["index"], 0)
        self.assertTrue(report["nonimage_bufferViews"]["multiset_equal"])
        self.assertIn("not semantic rig parity", report["nonimage_bufferViews"]["scope"])

    def test_compare_detects_added_and_removed_images(self):
        other = self.root / "other.glb"
        other.write_bytes(make_glb(images=[]))
        result = self.run_cli("compare", self.source, other)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["image_counts"]["removed"], 1)

    def test_compare_unreadable_images_are_never_equal_and_reasons_survive(self):
        other = self.root / "other.glb"
        unreadable = make_glb(images=[{"uri": "external.png", "mimeType": "image/png"}])
        readable = make_glb()
        for left_bytes, right_bytes in ((unreadable, unreadable),
                                        (readable, unreadable),
                                        (unreadable, readable)):
            with self.subTest(left_readable=left_bytes == readable,
                              right_readable=right_bytes == readable):
                self.source.write_bytes(left_bytes)
                other.write_bytes(right_bytes)
                result = self.run_cli("compare", self.source, other)
                self.assertEqual(result.returncode, 0, result.stderr)
                report = json.loads(result.stdout)
                self.assertEqual(report["image_counts"]["same"], 0)
                self.assertEqual(report["image_counts"]["changed"], 0)
                self.assertEqual(report["image_counts"]["uncomparable"], 1)
                entry = report["images"][0]
                self.assertEqual(entry["status"], "uncomparable")
                for side, source in (("left", left_bytes), ("right", right_bytes)):
                    if source == unreadable:
                        self.assertIsNone(entry[side + "_sha256"])
                        self.assertTrue(entry[side + "_reasons"])
                    else:
                        self.assertEqual(entry[side + "_sha256"], mod.sha256(png()))

    def test_compare_equal_known_image_digests_remain_same(self):
        other = self.root / "other.glb"
        other.write_bytes(make_glb())
        result = self.run_cli("compare", self.source, other)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["image_counts"]["same"], 1)
        self.assertEqual(report["image_counts"]["uncomparable"], 0)
        self.assertEqual(report["images"][0]["status"], "same")
        self.assertEqual(report["images"][0]["left_reasons"], [])
        self.assertEqual(report["images"][0]["right_reasons"], [])

    def test_patch_same_size_preserves_json_and_all_bytes_outside_allocation(self):
        replacement = png(payload=b"other")
        self.assertEqual(len(replacement), len(png()))
        repl = self.root / "new.png"; repl.write_bytes(replacement)
        output = self.root / "patched.glb"
        original = self.source.read_bytes()
        result = self.run_cli("replace-image", self.source, "--index", "0", "--expected-old-sha256", mod.sha256(png()), "--png", repl, "--output", output)
        self.assertEqual(result.returncode, 0, result.stderr)
        patched = output.read_bytes()
        with mod.GlbFile.open(output) as parsed, mod.GlbFile.open(self.source) as original_glb:
            self.assertEqual(parsed.json_bytes, original_glb.json_bytes)
            start = parsed.bin_data_start
            self.assertEqual(patched[start:start + len(replacement)], replacement)
        old = make_glb()
        self.assertEqual(patched[:start], original[:start])
        self.assertEqual(patched[start + len(replacement):], original[start + len(replacement):])

    def test_patch_shorter_updates_only_byte_length_token_pads_and_zeroes_retired_bytes(self):
        longer = png(payload=b"x" * 30)
        shorter = png(payload=b"y")
        self.assertLess(len(shorter), len(longer))
        self.source.write_bytes(make_glb(image_bytes=longer))
        repl = self.root / "short.png"; repl.write_bytes(shorter)
        output = self.root / "shortened.glb"
        before = self.source.read_bytes()
        with mod.GlbFile.open(self.source) as source_doc:
            source_json = source_doc.json_bytes
            source_bin_start = source_doc.bin_data_start
        result = self.run_cli("replace-image", self.source, "--index", "0", "--expected-old-sha256", mod.sha256(longer), "--png", repl, "--output", output)
        self.assertEqual(result.returncode, 0, result.stderr)
        after = output.read_bytes()
        with mod.GlbFile.open(output) as patched:
            self.assertEqual(len(after), len(before))
            self.assertEqual(patched.doc["bufferViews"][0]["byteLength"], len(shorter))
            self.assertNotEqual(patched.json_bytes, source_json)
            self.assertEqual(after[patched.bin_data_start:patched.bin_data_start + len(shorter)], shorter)
            self.assertEqual(after[patched.bin_data_start + len(shorter):patched.bin_data_start + len(longer)], bytes(len(longer) - len(shorter)))
            self.assertEqual(after[patched.bin_data_start + len(longer):], before[source_bin_start + len(longer):])

    def test_embedded_png_allows_only_exact_zero_alignment_pad(self):
        raw = next(png(payload=bytes(range(i))) for i in range(1, 50) if len(png(payload=bytes(range(i)))) % 4)
        pad = bytes((-len(raw)) % 4)
        aligned = raw + pad
        with self.assertRaises(ValueError): mod.validate_png(aligned)
        other = self.root / "donor.glb"
        other.write_bytes(make_glb(image_bytes=aligned))
        with mod.GlbFile.open(other) as donor:
            self.assertEqual(mod.assert_patch_ready(donor, 0)["width"], 2)
        for invalid in (raw + pad + b"\x00", raw + b"\x01" + pad[1:]):
            other.write_bytes(make_glb(image_bytes=invalid))
            with mod.GlbFile.open(other) as donor:
                with self.assertRaises(ValueError): mod.assert_patch_ready(donor, 0)
        other.write_bytes(make_glb(image_bytes=aligned))
        original = png(payload=bytes(range(80)))
        self.source.write_bytes(make_glb(image_bytes=original))
        output = self.root / "embedded-padding.glb"
        result = self.run_cli("replace-image", self.source, "--index", 0,
                              "--expected-old-sha256", mod.sha256(original),
                              "--source-glb", other, "--source-image-index", 0,
                              "--output", output)
        self.assertEqual(result.returncode, 0, result.stderr)
        with mod.GlbFile.open(output) as patched:
            self.assertEqual(patched.image_bytes(0), aligned)

    def test_shorter_patch_preserves_multibyte_utf8_before_byte_length(self):
        longer = png(payload=bytes(range(60)))
        shorter = png(payload=b"y")
        self.source.write_bytes(make_glb(image_bytes=longer, unicode_json=True))
        original = self.source.read_bytes()
        repl = self.root / "unicode.png"; repl.write_bytes(shorter)
        output = self.root / "unicode.glb"
        result = self.run_cli("replace-image", self.source, "--index", 0,
                              "--expected-old-sha256", mod.sha256(longer),
                              "--png", repl, "--output", output)
        self.assertEqual(result.returncode, 0, result.stderr)
        with mod.GlbFile.open(output) as patched:
            self.assertEqual(patched.doc["asset"]["generator"], "工具 é")
            self.assertEqual(patched.image_bytes(0), shorter)
        self.assertEqual(self.source.read_bytes(), original)

    def test_patch_rejects_oversize_and_old_digest_mismatch_without_output(self):
        repl = self.root / "large.png"; repl.write_bytes(png(payload=bytes(range(256))))
        out = self.root / "no.glb"
        result = self.run_cli("replace-image", self.source, "--index", "0", "--expected-old-sha256", mod.sha256(png()), "--png", repl, "--output", out)
        self.assertNotEqual(result.returncode, 0); self.assertFalse(out.exists())
        repl.write_bytes(png())
        result = self.run_cli("replace-image", self.source, "--index", "0", "--expected-old-sha256", "0" * 64, "--png", repl, "--output", out)
        self.assertNotEqual(result.returncode, 0); self.assertFalse(out.exists())

    def test_patch_requires_matching_dimensions_and_png_mime(self):
        repl = self.root / "dimensions.png"; repl.write_bytes(png(width=4, height=5))
        out = self.root / "no.glb"
        result = self.run_cli("replace-image", self.source, "--index", "0", "--expected-old-sha256", mod.sha256(png()), "--png", repl, "--output", out)
        self.assertNotEqual(result.returncode, 0); self.assertFalse(out.exists())

    def test_patch_rejects_invalid_replacement_png(self):
        repl = self.root / "invalid.png"; repl.write_bytes(png()[:-3])
        result = self.run_cli("replace-image", self.source, "--index", "0", "--expected-old-sha256", mod.sha256(png()), "--png", repl, "--output", self.root / "no.glb")
        self.assertNotEqual(result.returncode, 0)

    def test_patch_rejects_overlapping_views(self):
        self.source.write_bytes(make_glb(views=[{"buffer": 0, "byteOffset": 0, "byteLength": len(png())}, {"buffer": 0, "byteOffset": 4, "byteLength": 4}]))
        self.assert_not_ready("overlap")

    def test_patch_rejects_accessor_base_and_sparse_references(self):
        for accessors in ([{"bufferView": 0, "componentType": 5126, "count": 1, "type": "SCALAR"}], [{"componentType": 5123, "count": 1, "type": "SCALAR", "sparse": {"count": 1, "indices": {"bufferView": 0, "componentType": 5121}, "values": {"bufferView": 0}}}]):
            self.source.write_bytes(make_glb(accessors=accessors))
            with self.subTest(accessors=accessors):
                self.assert_not_ready("accessor")

    def test_meshopt_direct_compressed_source_overlap_is_refused_even_with_opt_in(self):
        image = png()
        aligned = (len(image) + 3) & ~3
        self.source.write_bytes(make_glb(
            views=[{"buffer": 0, "byteOffset": 0, "byteLength": len(image)},
                   {"buffer": 0, "byteOffset": aligned, "byteLength": 16,
                    "extensions": {"EXT_meshopt_compression": {
                        "buffer": 0, "byteLength": len(image), "byteStride": 4,
                        "count": 4, "mode": "ATTRIBUTES"}}}],
            extra_binary=bytes(16)))
        # Structural metadata fixture, not a valid decoded compressed mesh.
        self.assert_not_ready("EXT_meshopt_compression.*overlap")
        with mod.GlbFile.open(self.source) as glb:
            with self.assertRaisesRegex(ValueError, "EXT_meshopt_compression.*overlap"):
                mod.assert_patch_ready(glb, 0, allow_shared_image=True)

    def test_meshopt_on_image_view_is_not_a_raw_image_patch(self):
        image = png()
        aligned = (len(image) + 3) & ~3
        self.source.write_bytes(make_glb(
            views=[{"buffer": 0, "byteOffset": 0, "byteLength": len(image),
                    "extensions": {"EXT_meshopt_compression": {
                        "buffer": 0, "byteOffset": aligned, "byteLength": 16,
                        "byteStride": 4, "count": 4, "mode": "ATTRIBUTES"}}}],
            extra_binary=bytes(16)))
        self.assert_not_ready("EXT_meshopt_compression.*selected image bufferView")

    def test_meshopt_disjoint_source_remains_patchable_and_bad_bounds_fail(self):
        image = png()
        aligned = (len(image) + 3) & ~3
        for offset, length, ready in [(aligned + 16, 16, True),
                                      (aligned + 16, 17, False)]:
            self.source.write_bytes(make_glb(
                views=[{"buffer": 0, "byteOffset": 0, "byteLength": len(image)},
                       {"buffer": 0, "byteOffset": aligned, "byteLength": 16,
                        "extensions": {"EXT_meshopt_compression": {
                            "buffer": 0, "byteOffset": offset, "byteLength": length,
                            "byteStride": 4, "count": 4, "mode": "ATTRIBUTES"}}}],
                extra_binary=bytes(32)))
            with self.subTest(offset=offset, length=length), mod.GlbFile.open(self.source) as glb:
                if ready:
                    self.assertEqual(mod.assert_patch_ready(glb, 0)["data"], image)
                else:
                    with self.assertRaisesRegex(ValueError, "EXT_meshopt_compression.*exceeds"):
                        mod.assert_patch_ready(glb, 0)

    def test_patch_rejects_extension_buffer_view_references(self):
        self.source.write_bytes(make_glb(extensions={"VENDOR_demo": {"nested": {"bufferView": 0}}}))
        self.assert_not_ready("extension")

    def test_patch_rejects_target_referenced_by_another_image(self):
        self.source.write_bytes(make_glb(images=[{"bufferView": 0, "mimeType": "image/png"}, {"bufferView": 0, "mimeType": "image/png"}]))
        self.assert_not_ready("other image")

    def test_patch_accepts_embedded_source_png_image(self):
        source_png = png(payload=b"from glb")
        source_glb = self.root / "source-image.glb"; source_glb.write_bytes(make_glb(image_bytes=source_png))
        old_png = png(payload=b"old target allocation")
        source = self.root / "target.glb"; source.write_bytes(make_glb(image_bytes=old_png))
        output = self.root / "out.glb"
        result = self.run_cli("replace-image", source, "--index", "0", "--expected-old-sha256", mod.sha256(old_png), "--source-glb", source_glb, "--source-image-index", "0", "--output", output)
        self.assertEqual(result.returncode, 0, result.stderr)
        with mod.GlbFile.open(output) as parsed:
            self.assertEqual(parsed.image_bytes(0), source_png)

    def test_patch_rejects_existing_and_same_path_outputs(self):
        repl = self.root / "replacement.png"; repl.write_bytes(png())
        result = self.run_cli("replace-image", self.source, "--index", "0", "--expected-old-sha256", mod.sha256(png()), "--png", repl, "--output", self.source)
        self.assertNotEqual(result.returncode, 0)
        existing = self.root / "existing.glb"; existing.write_bytes(b"keep")
        result = self.run_cli("replace-image", self.source, "--index", "0", "--expected-old-sha256", mod.sha256(png()), "--png", repl, "--output", existing)
        self.assertNotEqual(result.returncode, 0); self.assertEqual(existing.read_bytes(), b"keep")

    def test_patch_preserves_unknown_chunk_and_extensions(self):
        self.source.write_bytes(make_glb(extensions={"VENDOR": {"x": [1, 2]}}, unknown=[(b"VEND", b"keep")]))
        repl = self.root / "replacement.png"; repl.write_bytes(png())
        output = self.root / "out.glb"
        result = self.run_cli("replace-image", self.source, "--index", "0", "--expected-old-sha256", mod.sha256(png()), "--png", repl, "--output", output)
        self.assertEqual(result.returncode, 0, result.stderr)
        with mod.GlbFile.open(output) as parsed:
            self.assertEqual(parsed.doc["extensions"], {"VENDOR": {"x": [1, 2]}})
            self.assertEqual(parsed.chunk_bytes(b"VEND"), b"keep")


if __name__ == "__main__":
    unittest.main()
