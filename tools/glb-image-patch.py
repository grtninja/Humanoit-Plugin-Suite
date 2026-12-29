#!/usr/bin/env python3
"""Inspect GLB images or replace one embedded PNG without relocating GLB data."""

import argparse
import collections
import copy
import hashlib
import json
import mmap
import os
import struct
import sys
import zlib
from pathlib import Path

_HEADER = struct.Struct("<4sII")
_CHUNK = struct.Struct("<I4s")
_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
_COPY_BLOCK = 8 * 1024 * 1024


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def _object_no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key {key!r} makes the GLB ambiguous")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError(f"Invalid JSON constant {value}")


class Chunk:
    __slots__ = ("length", "kind", "header_start", "data_start", "end")

    def __init__(self, length, kind, header_start):
        self.length = length
        self.kind = kind
        self.header_start = header_start
        self.data_start = header_start + _CHUNK.size
        self.end = self.data_start + length


class GlbFile:
    def __init__(self, path, stream, mapped, chunks, doc, json_text, json_bytes, bin_chunk, file_size):
        self.path = Path(path)
        self._stream = stream
        self._mapped = mapped
        self.chunks = chunks
        self.doc = doc
        self.json_text = json_text
        self.json_bytes = json_bytes
        self.bin_chunk = bin_chunk
        self.bin_data_start = bin_chunk.data_start
        self.bin_length = bin_chunk.length
        self.buffer0_length = _integer(doc["buffers"][0]["byteLength"], "buffer 0 byteLength")
        self.file_size = file_size
        self._view_length_spans = {}

    @classmethod
    def open(cls, path):
        path = Path(path)
        stream = path.open("rb")
        mapped = None
        try:
            size = os.fstat(stream.fileno()).st_size
            if size < _HEADER.size + 2 * _CHUNK.size:
                raise ValueError("GLB is too short to contain JSON and BIN chunks")
            mapped = mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ)
            magic, version, declared = _HEADER.unpack_from(mapped, 0)
            if magic != b"glTF" or version != 2 or declared != size:
                raise ValueError("Expected a complete glTF 2.0 binary with an exact header length")
            chunks = []
            pos = _HEADER.size
            while pos < size:
                if pos % 4 or size - pos < _CHUNK.size:
                    raise ValueError("Misaligned or truncated GLB chunk header")
                length, kind = _CHUNK.unpack_from(mapped, pos)
                if length % 4:
                    raise ValueError("GLB chunk length is not four-byte aligned")
                chunk = Chunk(length, kind, pos)
                if chunk.end > size:
                    raise ValueError("GLB chunk exceeds declared file length")
                chunks.append(chunk)
                pos = chunk.end
            if pos != size or len(chunks) < 2 or chunks[0].kind != b"JSON" or chunks[1].kind != b"BIN\0":
                raise ValueError("Expected JSON then embedded BIN as the first two GLB chunks")
            if any(c.kind in (b"JSON", b"BIN\0") for c in chunks[2:]):
                raise ValueError("Duplicate JSON or BIN chunk after the required first two chunks")
            json_bytes = bytes(mapped[chunks[0].data_start:chunks[0].end])
            try:
                json_text = json_bytes.decode("utf-8", "strict")
                doc = json.loads(json_text, object_pairs_hook=_object_no_duplicates, parse_constant=_reject_constant)
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ValueError(f"Invalid UTF-8 JSON chunk: {exc}") from exc
            if not isinstance(doc, dict):
                raise ValueError("GLB JSON root must be an object")
            bin_chunk = chunks[1]
            buffers = doc.get("buffers")
            if not isinstance(buffers, list) or not buffers or not isinstance(buffers[0], dict):
                raise ValueError("GLB must declare embedded buffer 0")
            buffer0 = buffers[0]
            if "uri" in buffer0:
                raise ValueError("External buffer 0 is unsupported; use an embedded GLB buffer")
            declared_bin = _integer(buffer0.get("byteLength"), "buffer 0 byteLength")
            if declared_bin > bin_chunk.length or bin_chunk.length - declared_bin > 3:
                raise ValueError("BIN chunk length does not match embedded buffer 0 and its alignment padding")
            if any(mapped[bin_chunk.data_start + declared_bin:bin_chunk.end]):
                raise ValueError("BIN alignment padding must contain only zero bytes")
            return cls(path, stream, mapped, chunks, doc, json_text, json_bytes, bin_chunk, size)
        except Exception:
            if mapped is not None:
                mapped.close()
            stream.close()
            raise

    def close(self):
        if self._mapped is not None:
            self._mapped.close()
            self._mapped = None
        if self._stream is not None:
            self._stream.close()
            self._stream = None

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def bytes_at(self, start, length):
        return bytes(self._mapped[start:start + length])

    def chunk_bytes(self, kind):
        found = [c for c in self.chunks if c.kind == kind]
        if len(found) != 1:
            raise ValueError(f"Expected exactly one {kind!r} chunk")
        return self.bytes_at(found[0].data_start, found[0].length)

    def image_bytes(self, index):
        images = self.doc.get("images")
        if not isinstance(images, list) or type(index) is not int or not 0 <= index < len(images):
            raise ValueError("Image index is out of range")
        image = images[index]
        if not isinstance(image, dict) or "bufferView" not in image:
            raise ValueError(f"Image {index} is not embedded in a bufferView")
        view_index = _integer(image["bufferView"], f"image {index} bufferView")
        views = self.doc.get("bufferViews")
        if not isinstance(views, list) or not 0 <= view_index < len(views):
            raise ValueError(f"Image {index} bufferView is out of range")
        view = views[view_index]
        if not isinstance(view, dict) or type(view.get("buffer", 0)) is not int or view.get("buffer", 0) != 0:
            raise ValueError(f"Image {index} must use embedded buffer 0")
        offset = _integer(view.get("byteOffset", 0), f"bufferView {view_index} byteOffset")
        length = _integer(view.get("byteLength"), f"bufferView {view_index} byteLength")
        if offset + length > self.buffer0_length:
            raise ValueError(f"Image {index} bufferView exceeds BIN chunk")
        return self.bytes_at(self.bin_data_start + offset, length)


def _integer(value, label):
    if type(value) is not int or value < 0:
        raise ValueError(f"Invalid {label}: expected a nonnegative integer")
    return value


def validate_png(data, *, embedded_alignment_padding=False):
    if len(data) < 8 or data[:8] != _PNG_SIGNATURE:
        raise ValueError("PNG signature is invalid")
    pos = 8
    width = height = None
    saw_ihdr = saw_idat = saw_iend = False
    chunk_index = 0
    while pos < len(data):
        if len(data) - pos < 12:
            raise ValueError("PNG chunk header or CRC is truncated")
        length = struct.unpack_from(">I", data, pos)[0]
        kind = data[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(data):
            raise ValueError("PNG chunk exceeds image bounds")
        payload_start = pos + 8
        payload_end = payload_start + length
        expected_crc = struct.unpack_from(">I", data, payload_end)[0]
        actual_crc = zlib.crc32(data[pos + 4:payload_end]) & 0xFFFFFFFF
        if expected_crc != actual_crc:
            raise ValueError(f"PNG chunk {kind!r} CRC mismatch")
        if chunk_index == 0 and kind != b"IHDR":
            raise ValueError("PNG must begin with IHDR")
        if kind == b"IHDR":
            if saw_ihdr or chunk_index != 0 or length != 13:
                raise ValueError("PNG IHDR is malformed or duplicated")
            width, height = struct.unpack_from(">II", data, payload_start)
            if width < 1 or height < 1:
                raise ValueError("PNG dimensions must be positive")
            saw_ihdr = True
        if kind == b"IDAT":
            if not saw_ihdr or saw_iend:
                raise ValueError("PNG IDAT is outside the image data section")
            saw_idat = True
        if kind == b"IEND":
            if length != 0 or saw_iend or not saw_idat:
                raise ValueError("PNG IEND is malformed or duplicated")
            saw_iend = True
            if end != len(data):
                # Some GLB exporters include the zero padding needed to
                # align the image bufferView to four bytes. This is not
                # accepted in a raw PNG or as arbitrary trailing data.
                pad = len(data) - end
                if not (embedded_alignment_padding and pad == (-end) % 4
                        and 0 < pad <= 3 and not any(data[end:])):
                    raise ValueError("PNG has bytes after IEND")
                end = len(data)
        elif saw_iend:
            raise ValueError("PNG contains a chunk after IEND")
        pos = end
        chunk_index += 1
        if saw_iend:
            break
    if not saw_ihdr or not saw_idat or not saw_iend or pos != len(data):
        raise ValueError("PNG requires a complete IHDR, IDAT and final IEND")
    return width, height


def _views(glb):
    views = glb.doc.get("bufferViews")
    if not isinstance(views, list):
        raise ValueError("bufferViews must be an array")
    parsed = []
    for i, view in enumerate(views):
        if not isinstance(view, dict):
            raise ValueError(f"bufferView {i} must be an object")
        buffer_index = _integer(view.get("buffer", 0), f"bufferView {i} buffer")
        offset = _integer(view.get("byteOffset", 0), f"bufferView {i} byteOffset")
        length = _integer(view.get("byteLength"), f"bufferView {i} byteLength")
        buffers = glb.doc.get("buffers")
        if not isinstance(buffers, list) or buffer_index >= len(buffers):
            raise ValueError(f"bufferView {i} references an undeclared buffer")
        if buffer_index == 0 and offset + length > glb.buffer0_length:
            raise ValueError(f"bufferView {i} exceeds embedded buffer 0")
        parsed.append((buffer_index, offset, length))
    return parsed


def _reject_meshopt_aliases(glb, target_view, buffer_index, offset, length):
    # EXT_meshopt_compression overrides the parent bufferView's source
    # buffer/range. The ordinary fallback bufferView may be disjoint.
    buffers = glb.doc["buffers"]
    for i, view in enumerate(glb.doc["bufferViews"]):
        extensions = view.get("extensions", {})
        if not isinstance(extensions, dict) or "EXT_meshopt_compression" not in extensions:
            continue
        compressed = extensions["EXT_meshopt_compression"]
        label = f"bufferView {i} EXT_meshopt_compression"
        if not isinstance(compressed, dict):
            raise ValueError(f"{label} must be an object")
        source_buffer = _integer(compressed.get("buffer"), label + " buffer")
        source_offset = _integer(compressed.get("byteOffset", 0), label + " byteOffset")
        source_length = _integer(compressed.get("byteLength"), label + " byteLength")
        if source_buffer >= len(buffers):
            raise ValueError(f"{label} references an undeclared buffer")
        if not isinstance(buffers[source_buffer], dict):
            raise ValueError(f"{label} source buffer must be an object")
        source_declared = _integer(buffers[source_buffer].get("byteLength"), label + " buffer byteLength")
        if source_length == 0 or source_offset + source_length > source_declared:
            raise ValueError(f"{label} is empty or exceeds its declared buffer")
        if i == target_view:
            raise ValueError(f"{label} is on the selected image bufferView; decoded and fallback bytes are not interchangeable")
        if (source_buffer == buffer_index and
                max(offset, source_offset) < min(offset + length, source_offset + source_length)):
            raise ValueError(f"{label} source overlaps target image allocation")


def _referenced_view(value, target):
    if type(value) is int:
        return value == target
    if isinstance(value, list):
        return any(type(item) is int and item == target for item in value)
    return False


def _extension_references(value, target, in_extension=False):
    if isinstance(value, dict):
        for key, child in value.items():
            extension_scope = in_extension or key == "extensions"
            if extension_scope and "bufferview" in key.lower() and _referenced_view(child, target):
                return True
            if _extension_references(child, target, extension_scope):
                return True
    elif isinstance(value, list):
        return any(_extension_references(child, target, in_extension) for child in value)
    return False


def _array(parent, key):
    values = parent.get(key, [])
    if not isinstance(values, list):
        raise ValueError(f"{key} must be an array")
    return values


def _index_pointer(value, count, path):
    index = _integer(value, path)
    if index >= count:
        raise ValueError(f"{path} index is out of range")
    return index


def _texture_slots(value, path):
    # Core material textureInfo and extension textureInfo use an index
    # inside a named *Texture field. Do not confuse extras or the texture
    # transform's texCoord with an actual texture index.
    if isinstance(value, dict):
        for key, child in value.items():
            if key == "extras":
                continue
            child_path = f"{path}/{key}"
            if key.lower().endswith("texture") and isinstance(child, dict) and "index" in child:
                yield child_path + "/index", child["index"]
            yield from _texture_slots(child, child_path)
    elif isinstance(value, list):
        for i, child in enumerate(value):
            yield from _texture_slots(child, f"{path}/{i}")


def _extension_texture_sources(value, path):
    if isinstance(value, dict):
        for key, child in value.items():
            if key == "extras":
                continue
            child_path = f"{path}/{key}"
            if key == "source":
                yield child_path, child
            else:
                yield from _extension_texture_sources(child, child_path)


def image_bindings(doc, image_index):
    """Enumerate recognized image consumers, not arbitrary extension semantics."""
    images = _array(doc, "images")
    textures = _array(doc, "textures")
    texture_refs = []
    for i, texture in enumerate(textures):
        if not isinstance(texture, dict):
            raise ValueError(f"Texture {i} must be an object")
        path = f"textures/{i}"
        sources = []
        if "source" in texture:
            sources.append((path + "/source", texture["source"]))
        sources.extend(_extension_texture_sources(texture.get("extensions", {}), path + "/extensions"))
        for source_path, source in sources:
            if _index_pointer(source, len(images), source_path) == image_index:
                texture_refs.append({"texture_index": i, "path": source_path})
    selected_textures = {ref["texture_index"] for ref in texture_refs}
    material_refs = []
    extension_refs = []

    def collect_texture(path, value, refs, *, legacy=False):
        if legacy and type(value) is int and value == -1:
            return
        texture_index = _index_pointer(value, len(textures), path)
        if texture_index in selected_textures:
            refs.append({"texture_index": texture_index, "path": path})

    for i, material in enumerate(_array(doc, "materials")):
        if not isinstance(material, dict):
            raise ValueError(f"Material {i} must be an object")
        for path, value in _texture_slots(material, f"materials/{i}"):
            collect_texture(path, value, material_refs)

    extensions = doc.get("extensions", {})
    if not isinstance(extensions, dict):
        raise ValueError("extensions must be an object")
    vrm0 = extensions.get("VRM", {})
    if isinstance(vrm0, dict):
        for i, material in enumerate(_array(vrm0, "materialProperties")):
            if not isinstance(material, dict):
                raise ValueError("VRM materialProperties entry must be an object")
            properties = material.get("textureProperties", {})
            if not isinstance(properties, dict):
                raise ValueError("VRM textureProperties must be an object")
            for key, value in properties.items():
                collect_texture(f"extensions/VRM/materialProperties/{i}/textureProperties/{key}",
                                value, material_refs, legacy=True)
        meta = vrm0.get("meta", {})
        if isinstance(meta, dict) and "texture" in meta:
            collect_texture("extensions/VRM/meta/texture", meta["texture"],
                            extension_refs, legacy=True)

    direct_refs = []

    def collect_image(path, value):
        if _index_pointer(value, len(images), path) == image_index:
            direct_refs.append(path)

    vrm1 = extensions.get("VRMC_vrm", {})
    if isinstance(vrm1, dict):
        meta = vrm1.get("meta", {})
        if isinstance(meta, dict) and "thumbnailImage" in meta:
            collect_image("extensions/VRMC_vrm/meta/thumbnailImage", meta["thumbnailImage"])
    lights = extensions.get("EXT_lights_image_based", {})
    if isinstance(lights, dict):
        for i, light in enumerate(_array(lights, "lights")):
            if not isinstance(light, dict):
                raise ValueError("Image-based light must be an object")
            for mip, faces in enumerate(_array(light, "specularImages")):
                if not isinstance(faces, list):
                    raise ValueError("Image-based light specularImages mip must be an array")
                for face, index in enumerate(faces):
                    collect_image(f"extensions/EXT_lights_image_based/lights/{i}/specularImages/{mip}/{face}", index)

    # One texture and one material slot are a single use, not two.
    # A texture with no slot is still an image reference, and a distinct
    # direct consumer is independent of texture/material references.
    consumers = material_refs + extension_refs
    consumed_textures = {ref["texture_index"] for ref in consumers}
    uses = len(consumers) + len(selected_textures - consumed_textures) + len(direct_refs)
    return {"texture_references": texture_refs, "material_references": material_refs,
            "extension_texture_references": extension_refs,
            "direct_image_references": direct_refs, "shared_image": uses > 1}


def assert_patch_ready(glb, image_index, *, allow_shared_image=False):
    images = glb.doc.get("images")
    if not isinstance(images, list) or type(image_index) is not int or not 0 <= image_index < len(images):
        raise ValueError("Image index is out of range")
    image = images[image_index]
    for other_index, other in enumerate(images):
        if not isinstance(other, dict):
            raise ValueError(f"Image {other_index} must be an object")
        if "bufferView" in other:
            other_view = _integer(other["bufferView"], f"image {other_index} bufferView")
            if other_view >= len(glb.doc.get("bufferViews", [])):
                raise ValueError(f"Image {other_index} bufferView index is out of range")
    if not isinstance(image, dict) or image.get("mimeType") != "image/png" or "bufferView" not in image:
        raise ValueError("Target image must be an embedded image/png bufferView")
    view_index = _integer(image["bufferView"], f"image {image_index} bufferView")
    views = _views(glb)
    if view_index >= len(views):
        raise ValueError("Target image bufferView index is out of range")
    buffer_index, offset, allocated = views[view_index]
    if buffer_index != 0:
        raise ValueError("Target image bufferView must use embedded buffer 0")
    image_data = glb.image_bytes(image_index)
    width, height = validate_png(image_data, embedded_alignment_padding=True)
    for other_index, (other_buffer, other_offset, other_length) in enumerate(views):
        if other_index == view_index or other_buffer != buffer_index:
            continue
        if max(offset, other_offset) < min(offset + allocated, other_offset + other_length):
            raise ValueError(f"Target bufferView overlaps bufferView {other_index}")
    for other_index, other in enumerate(images):
        if other_index != image_index and isinstance(other, dict) and type(other.get("bufferView")) is int and other.get("bufferView") == view_index:
            raise ValueError(f"Target bufferView is referenced by other image {other_index}")
    accessors = glb.doc.get("accessors", [])
    if not isinstance(accessors, list):
        raise ValueError("accessors must be an array")
    for accessor_index, accessor in enumerate(accessors):
        if not isinstance(accessor, dict):
            raise ValueError(f"Accessor {accessor_index} must be an object")
        if "bufferView" in accessor:
            base_view = _integer(accessor["bufferView"], f"accessor {accessor_index} bufferView")
            if base_view >= len(views):
                raise ValueError(f"Accessor {accessor_index} bufferView is out of range")
            if base_view == view_index:
                raise ValueError(f"Target bufferView is referenced by accessor {accessor_index}")
        if "sparse" in accessor:
            sparse = accessor["sparse"]
            if not isinstance(sparse, dict):
                raise ValueError(f"Accessor {accessor_index} sparse must be an object")
            for part in ("indices", "values"):
                if part not in sparse or not isinstance(sparse[part], dict) or "bufferView" not in sparse[part]:
                    raise ValueError(f"Accessor {accessor_index} sparse {part} bufferView is missing")
                sparse_view = _integer(sparse[part]["bufferView"], f"accessor {accessor_index} sparse {part} bufferView")
                if sparse_view >= len(views):
                    raise ValueError(f"Accessor {accessor_index} sparse {part} bufferView is out of range")
                if sparse_view == view_index:
                    raise ValueError(f"Target bufferView is referenced by accessor {accessor_index} sparse {part}")
    _reject_meshopt_aliases(glb, view_index, buffer_index, offset, allocated)
    if _extension_references(glb.doc, view_index):
        raise ValueError("Target bufferView is referenced by an extension bufferView pointer")
    bindings = image_bindings(glb.doc, image_index)
    if bindings["shared_image"] and not allow_shared_image:
        raise ValueError("Target is a shared image; inspect its references before explicitly acknowledging all uses with --allow-shared-image")
    return {"view_index": view_index, "offset": offset, "allocated_length": allocated,
            "length": len(image_data), "width": width, "height": height, "data": image_data,
            **bindings}


def image_report(glb):
    images = glb.doc.get("images", [])
    if not isinstance(images, list):
        raise ValueError("images must be an array")
    result = []
    for index, image in enumerate(images):
        entry = {"index": index, "mimeType": image.get("mimeType") if isinstance(image, dict) else None}
        try:
            data = glb.image_bytes(index)
            entry.update({"length": len(data), "sha256": sha256(data)})
        except ValueError as exc:
            entry.update({"length": None, "sha256": None, "reasons": [str(exc)]})
        try:
            entry.update(image_bindings(glb.doc, index))
            ready = assert_patch_ready(glb, index)
            entry.update({"patch_ready": True, "reasons": [], "width": ready["width"], "height": ready["height"]})
        except ValueError as exc:
            entry["patch_ready"] = False
            entry.setdefault("reasons", []).append(str(exc))
        result.append(entry)
    return result


def _image_view_indices(doc):
    images = doc.get("images", [])
    if not isinstance(images, list):
        raise ValueError("images must be an array")
    return {image["bufferView"] for image in images if isinstance(image, dict) and type(image.get("bufferView")) is int}


def _nonimage_digests(glb):
    views = _views(glb)
    image_views = _image_view_indices(glb.doc)
    digests = []
    for index, (buffer_index, offset, length) in enumerate(views):
        if index in image_views:
            continue
        if buffer_index != 0:
            raise ValueError("Non-image digest multiset requires every compared bufferView to use embedded buffer 0")
        digests.append({"bufferView": index, "sha256": sha256(glb.bytes_at(glb.bin_data_start + offset, length)), "length": length})
    return digests


def compare(left, right, include_nonimage=False):
    a = image_report(left)
    b = image_report(right)
    changes = []
    max_count = max(len(a), len(b))
    counts = {"same": 0, "changed": 0, "added": 0, "removed": 0, "uncomparable": 0}
    for index in range(max_count):
        old = a[index] if index < len(a) else None
        new = b[index] if index < len(b) else None
        if old is None:
            status = "added"
        elif new is None:
            status = "removed"
        elif old.get("sha256") is None or new.get("sha256") is None:
            # An unavailable digest is not evidence of equality or inequality.
            status = "uncomparable"
        elif old["sha256"] == new["sha256"] and old.get("mimeType") == new.get("mimeType"):
            status = "same"
        else:
            status = "changed"
        counts[status] += 1
        changes.append({"index": index, "status": status,
                        "left_sha256": old.get("sha256") if old else None,
                        "right_sha256": new.get("sha256") if new else None,
                        "left_length": old.get("length") if old else None,
                        "right_length": new.get("length") if new else None,
                        "left_reasons": old.get("reasons", []) if old else [],
                        "right_reasons": new.get("reasons", []) if new else []})
    report = {"images": changes, "image_counts": counts}
    if include_nonimage:
        left_views, right_views = _nonimage_digests(left), _nonimage_digests(right)
        left_keys = collections.Counter((item.get("sha256"), item["length"], item.get("external", False)) for item in left_views)
        right_keys = collections.Counter((item.get("sha256"), item["length"], item.get("external", False)) for item in right_views)
        report["nonimage_bufferViews"] = {
            "scope": "Conservative digest multiset of non-image bufferViews only; not semantic rig parity.",
            "left_count": len(left_views), "right_count": len(right_views),
            "multiset_equal": left_keys == right_keys,
            "left": left_views, "right": right_views,
        }
    return report


def _parse_byte_length_span(text, target_index):
    decoder = json.JSONDecoder()
    target = None

    def parse(pos, path):
        nonlocal target
        while pos < len(text) and text[pos] in " \t\r\n":
            pos += 1
        start = pos
        if pos >= len(text):
            raise ValueError("Unexpected end of JSON while locating target bufferView")
        if text[pos] == "{":
            pos += 1
            while True:
                while pos < len(text) and text[pos] in " \t\r\n": pos += 1
                if text[pos] == "}": return {}, pos + 1
                key, key_end = decoder.raw_decode(text, pos)
                if not isinstance(key, str): raise ValueError("Invalid JSON object key")
                pos = key_end
                while text[pos] in " \t\r\n": pos += 1
                if text[pos] != ":": raise ValueError("Invalid JSON object separator")
                child_pos = pos + 1
                value_start = child_pos
                while text[value_start] in " \t\r\n": value_start += 1
                if path == ("bufferViews", target_index) and key == "byteLength":
                    number_end = value_start
                    while number_end < len(text) and text[number_end] in "0123456789": number_end += 1
                    if number_end == value_start: raise ValueError("Target byteLength is not an integer token")
                    target = (value_start, number_end)
                _, pos = parse(child_pos, path + (key,))
                while text[pos] in " \t\r\n": pos += 1
                if text[pos] == ",": pos += 1; continue
                if text[pos] == "}": return {}, pos + 1
                raise ValueError("Invalid JSON object terminator")
        if text[pos] == "[":
            pos += 1
            item = 0
            while True:
                while pos < len(text) and text[pos] in " \t\r\n": pos += 1
                if text[pos] == "]": return [], pos + 1
                _, pos = parse(pos, path + (item,))
                item += 1
                while text[pos] in " \t\r\n": pos += 1
                if text[pos] == ",": pos += 1; continue
                if text[pos] == "]": return [], pos + 1
                raise ValueError("Invalid JSON array terminator")
        value, end = decoder.raw_decode(text, pos)
        return value, end

    parse(0, ())
    if target is None:
        raise ValueError("Could not locate target bufferView byteLength in JSON")
    return target


def _read_replacement(args, capacity):
    if bool(args.png) == bool(args.source_glb):
        raise ValueError("Choose exactly one of --png or --source-glb")
    if args.png and args.source_image_index is not None:
        raise ValueError("--source-image-index is only valid with --source-glb")
    if args.png:
        with Path(args.png).open("rb") as source_file:
            data = source_file.read(capacity + 1)
        if len(data) > capacity:
            raise ValueError("Replacement PNG is larger than the target bufferView allocation")
    else:
        if args.source_image_index is None:
            raise ValueError("--source-glb requires --source-image-index")
        with GlbFile.open(args.source_glb) as source_glb:
            images = source_glb.doc.get("images", [])
            if (type(args.source_image_index) is not int or not 0 <= args.source_image_index < len(images)
                    or not isinstance(images[args.source_image_index], dict)
                    or images[args.source_image_index].get("mimeType") != "image/png"):
                raise ValueError("Source GLB image must declare image/png")
            data = source_glb.image_bytes(args.source_image_index)
            if len(data) > capacity:
                raise ValueError("Replacement PNG is larger than the target bufferView allocation")
    return data


def _ensure_distinct_new_output(source, output):
    output = Path(output)
    if output.exists():
        raise ValueError("Output path already exists; refusing to overwrite")
    if source.resolve() == output.resolve():
        raise ValueError("Output path must differ from source path")
    return output


def patch(args):
    output = None
    created = False
    created_identity = None
    try:
        with GlbFile.open(args.input) as source:
            target = assert_patch_ready(source, args.index, allow_shared_image=args.allow_shared_image)
            expected = args.expected_old_sha256.lower()
            if len(expected) != 64 or any(c not in "0123456789abcdef" for c in expected):
                raise ValueError("Expected old SHA256 must be 64 hexadecimal characters")
            old_data = target["data"]
            old_digest = sha256(old_data)
            if old_digest != expected:
                raise ValueError("Expected old image SHA256 does not match target image")
            new_data = _read_replacement(args, target["allocated_length"])
            new_width, new_height = validate_png(new_data, embedded_alignment_padding=bool(args.source_glb))
            if (new_width, new_height) != (target["width"], target["height"]):
                raise ValueError("Replacement PNG dimensions must match target image")
            if len(new_data) > target["allocated_length"]:
                raise ValueError("Replacement PNG is larger than the target bufferView allocation")
            output = _ensure_distinct_new_output(source.path, args.output)
            view_span = _parse_byte_length_span(source.json_text, target["view_index"])
            json_start = source.chunks[0].data_start
            # JSONDecoder offsets are Unicode code points, not UTF-8 bytes.
            # Convert to byte offsets so names with non-ASCII characters
            # before the token cannot shift the write into another field.
            absolute_span = tuple(json_start + len(source.json_text[:index].encode("utf-8"))
                                  for index in view_span)
            original = source._mapped
            with output.open("xb") as dst:
                created = True
                st = os.fstat(dst.fileno())
                created_identity = (st.st_dev, st.st_ino)
                pos = 0
                while pos < source.file_size:
                    end = min(source.file_size, pos + _COPY_BLOCK)
                    dst.write(original[pos:end])
                    pos = end
                if len(new_data) < len(old_data):
                    encoded = str(len(new_data)).encode("ascii")
                    start, end = absolute_span
                    if len(encoded) > end - start:
                        raise ValueError("New byteLength token unexpectedly exceeds original JSON token allocation")
                    replacement_token = encoded + b" " * ((end - start) - len(encoded))
                    dst.seek(start)
                    dst.write(replacement_token)
                data_start = source.bin_data_start + target["offset"]
                dst.seek(data_start)
                dst.write(new_data)
                if len(new_data) < len(old_data):
                    remaining = len(old_data) - len(new_data)
                    zeros = bytes(min(_COPY_BLOCK, remaining))
                    while remaining:
                        count = min(len(zeros), remaining)
                        dst.write(zeros[:count])
                        remaining -= count
                dst.flush()
                os.fsync(dst.fileno())
            with GlbFile.open(output) as verified:
                expected_doc = copy.deepcopy(source.doc)
                expected_doc["bufferViews"][target["view_index"]]["byteLength"] = len(new_data)
                if verified.doc != expected_doc:
                    raise ValueError("Post-write JSON differs from source except the target byteLength")
                if verified.image_bytes(args.index) != new_data or sha256(verified.image_bytes(args.index)) != sha256(new_data):
                    raise ValueError("Post-write target PNG bytes or digest did not verify")
                allowed = [(data_start, data_start + target["allocated_length"])]
                if len(new_data) < len(old_data):
                    allowed.append(absolute_span)
                allowed.sort()
                cursor = 0
                for start, end in allowed + [(source.file_size, source.file_size)]:
                    # Compare in bounded blocks rather than copying hundreds
                    # of MiB into memory to verify a single edited texture.
                    for pos in range(cursor, start, _COPY_BLOCK):
                        count = min(_COPY_BLOCK, start - pos)
                        if original[pos:pos + count] != verified.bytes_at(pos, count):
                            raise ValueError("Post-write bytes changed outside the allowed modified ranges")
                    cursor = end
                for pos in range(data_start + len(new_data), data_start + len(old_data), _COPY_BLOCK):
                    count = min(_COPY_BLOCK, data_start + len(old_data) - pos)
                    if any(verified.bytes_at(pos, count)):
                        raise ValueError("Post-write retired image allocation is not zero-filled")
                if len(new_data) == len(old_data) and verified.json_bytes != source.json_bytes:
                    raise ValueError("Same-size replacement changed JSON bytes")
            print(json.dumps({"output": str(output), "image_index": args.index, "old_sha256": old_digest,
                              "new_sha256": sha256(new_data), "old_length": len(old_data),
                              "new_length": len(new_data), "glb_size_preserved": True,
                              "verified_json_exception": "target bufferView byteLength only" if len(new_data) < len(old_data) else "none",
                              **{key: target[key] for key in ("texture_references", "material_references",
                                 "extension_texture_references", "direct_image_references", "shared_image")}}, indent=2))
            return 0
    except Exception:
        if created and output is not None and created_identity is not None:
            try:
                st = output.lstat()
                # Do not remove a different file or a symlink placed at the
                # output path after exclusive creation.
                if not output.is_symlink() and (st.st_dev, st.st_ino) == created_identity:
                    output.unlink()
            except OSError:
                pass
        raise


def _parser():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    inspect_cmd = commands.add_parser("inspect", help="List embedded image metadata and per-image patch readiness")
    inspect_cmd.add_argument("input", type=Path)
    compare_cmd = commands.add_parser("compare", help="Compare embedded image digests by index without modifying either file")
    compare_cmd.add_argument("left", type=Path)
    compare_cmd.add_argument("right", type=Path)
    compare_cmd.add_argument("--nonimage-bufferViews", action="store_true", help="Also compare a conservative non-image bufferView digest multiset")
    patch_cmd = commands.add_parser("replace-image", help="Write a new GLB with one embedded PNG replaced in its existing allocation")
    patch_cmd.add_argument("input", type=Path)
    patch_cmd.add_argument("--index", type=int, required=True)
    patch_cmd.add_argument("--expected-old-sha256", required=True)
    patch_cmd.add_argument("--allow-shared-image", action="store_true",
                           help="Explicitly acknowledge that all reported image consumers will change")
    source = patch_cmd.add_mutually_exclusive_group(required=True)
    source.add_argument("--png", type=Path, help="Replacement raw PNG file")
    source.add_argument("--source-glb", type=Path, help="Read replacement PNG from another GLB")
    patch_cmd.add_argument("--source-image-index", type=int, help="Image index in --source-glb")
    patch_cmd.add_argument("--output", type=Path, required=True, help="New output path; existing files are never overwritten")
    return parser


def main(argv=None):
    args = _parser().parse_args(argv)
    try:
        if args.command == "inspect":
            with GlbFile.open(args.input) as glb:
                print(json.dumps({"file_size": glb.file_size, "images": image_report(glb)}, indent=2))
            return 0
        if args.command == "compare":
            with GlbFile.open(args.left) as left, GlbFile.open(args.right) as right:
                print(json.dumps(compare(left, right, args.nonimage_bufferViews), indent=2))
            return 0
        if args.command == "replace-image":
            return patch(args)
        raise ValueError("Unknown command")
    except (OSError, ValueError, KeyError, IndexError, TypeError, OverflowError, struct.error, zlib.error) as exc:
        print(f"GLB image patch failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
