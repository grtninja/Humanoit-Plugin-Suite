# Humanoit Plugin Suite

A community-maintained Forgekeeper Studios toolkit and public ecosystem map for Humanoit, Blender, AI-assisted 3D character creation, game-ready rigging, animation, cloth simulation, strand hair, VRM/GLB asset validation, Unreal Engine interoperability, and Model Context Protocol (MCP). Humanoit remains the host; plugins and external adapters extend its workflow without duplicating character assets or creating a second editor.

The tooling catalog and upstream contribution table are generated from the versioned recipe manifest; use `node tools/render-catalog.mjs --check` to verify coverage and `node tools/render-catalog.mjs` to refresh the visible README after adding a reviewed source.

<!-- BEGIN GENERATED TOOL CATALOG -->
## Public ecosystem tooling catalog

**57 public repositories:** 52 checked on 2026-12-28; 5 additional repositories reviewed at the pinned commits and dates linked below. Each link goes to the project’s own repository. The table describes catalog roles, not claims that each tool is installed, compatible or integrated. License labels are repository metadata only; verify code, model, data, asset and distribution terms separately. “Verify upstream” is not an open-source license grant.

| Category | Public project | What it does | Integration status / boundary | Repository license |
|---|---|---|---|---|
| Forgekeeper integration | [Humanoit Plugin Suite](https://github.com/grtninja/Humanoit-Plugin-Suite) | Community integration recipes, inventory and validation; no second editor. | Catalog reference merged upstream (PR #203); native plugins pending | MIT |
| Character editor | [Humanoit](https://github.com/azakhary/humanoit) | Host 3D character editor: anatomy, hair, materials, clothing and animation. | Host; existing | MIT |
| Asset QA & exchange | [glTF Transform](https://github.com/donmccurdy/glTF-Transform) | Read, modify and optimize glTF/GLB assets. | Adapter candidate | MIT |
| Asset QA & exchange | [glTF Validator](https://github.com/KhronosGroup/glTF-Validator) | Validate glTF/GLB format conformance. | Adapter candidate | Apache-2.0 |
| Asset QA & exchange | [Assimp](https://github.com/assimp/assimp) | Import and exchange a variety of 3D model formats. | Adapter candidate | Verify upstream |
| Asset QA & exchange | [Trimesh](https://github.com/mikedh/trimesh) | Geometry inspection, topology and mesh processing in Python. | Adapter candidate | MIT |
| Asset QA & exchange | [Open3D](https://github.com/isl-org/Open3D) | Point cloud and mesh processing. | Adapter candidate | Verify upstream |
| Asset QA & exchange | [Manifold](https://github.com/elalish/manifold) | Robust mesh topology and Boolean geometry. | Adapter candidate | Apache-2.0 |
| Asset QA & exchange | [DirectXMesh](https://github.com/microsoft/DirectXMesh) | Mesh processing for real-time graphics. | Adapter candidate | MIT |
| Hands & expressions | [Handcraft](https://github.com/kevintngo/handcraft) | Hand motions and finger anatomy references; export via Blender/glTF. | Reference; UE plugin targets 5.9 | MIT |
| Hair & grooms | [Mesh-2-Hair](https://github.com/vibegameengine/mesh-2-hair) | Convert hair meshes to editable strand grooms. | Mixed; source and Studio licenses differ | MIT |
| Hair & grooms | [GroomLab](https://github.com/thekesslereffect/groomlab) | Groom authoring and interchange reference. | Candidate; verify adapter | Apache-2.0 |
| Hair & grooms | [AnyHair](https://github.com/baitouwuya/any-hair) | Geometry-driven Blender groom and Unreal groom workflows. | Candidate; verify adapter | Verify upstream |
| Garment patterns | [GarmentCode](https://github.com/maria-korosteleva/GarmentCode) | Parametric sewing patterns and garment design. | Adapter candidate | MIT |
| Garment patterns | [FormFabric](https://github.com/nodemode-dev/formfabric) | Local sewing patterns, draping and garment export. | Adapter candidate | Apache-2.0 |
| Garment patterns | [OpenSew2](https://github.com/MarcelloMorettoni/opensew-2) | Blender clothing and garment pattern design. | Adapter candidate | GPL-3.0 |
| Garment patterns | [Design2GarmentCode](https://github.com/Style3D/design2garmentcode-impl) | Research implementation for translating designs into parametric patterns. | Research/adapter candidate | MIT |
| Garment patterns | [GarmentCode Pattern Sampler MCP](https://github.com/wangchenxu516/garmentcode_pattern_sampler_mcp) | MCP route for sampling garment patterns. | Adapter candidate | Verify upstream |
| Cloth & simulation | [NVIDIA Warp](https://github.com/NVIDIA/warp) | GPU simulation and numerical computation framework. | Candidate; verify actual hardware path | Apache-2.0 |
| Cloth & simulation | [NeDO Blender](https://github.com/Ni-zav/nedo-blender) | Neural deformable cloth and soft-body simulation in Blender. | Research/adapter candidate | Verify upstream |
| Cloth & simulation | [NeDO Metal](https://github.com/eDeveloperOZ/NeDO-Metal) | NeDO deformation research reference. | Research reference | Apache-2.0 |
| Cloth research | [NVIDIA Warp GarmentCode](https://github.com/maria-korosteleva/NvidiaWarp-GarmentCode) | Experimental garment draping implementation. | Research only; restricted evaluation license | Verify upstream |
| Body & face | [Charbaby](https://github.com/directed-games/charbaby) | Local image-based character creation and anatomy reference. | Adapter candidate | MIT |
| Body & face | [MPFB2](https://github.com/makehumancommunity/mpfb2) | Procedural human-body generation for Blender. | Adapter candidate | Verify upstream |
| Body & face | [FaceFit MPFB](https://github.com/VGCLUB/facefit-mpfb) | Fit MPFB head geometry to reference photographs. | Adapter candidate | GPL-3.0 |
| Materials & authoring | [Material Maker](https://github.com/RodZill4/material-maker) | Procedural material and texture authoring. | Adapter candidate | MIT |
| Materials & authoring | [Blender](https://github.com/blender/blender) | General 3D modeling, rigging, materials, simulation and export. | External authoring tool | Verify upstream |
| Materials & authoring | [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | Node-based local image and model workflows. | Adapter candidate; #257 provider proposal only; workflow/model terms separate | GPL-3.0 |
| Rig & motion | [VRM specification](https://github.com/vrm-c/vrm-specification) | Avatar format and extension definitions. | Format reference | Verify upstream |
| Rig & motion | [three-vrm](https://github.com/pixiv/three-vrm) | VRM support for Three.js. | Interop candidate | MIT |
| Rig & motion | [UniVRM](https://github.com/vrm-c/UniVRM) | VRM format implementation for Unity. | Interop candidate | MIT |
| Rig & motion | [gVRM](https://github.com/naruya/gvrm) | Gaussian-avatar format and related interoperability. | Research/interop reference | MIT |
| Rig & motion | [WolvenKit](https://github.com/WolvenKit/WolvenKit) | REDengine asset tools; use only authorized source assets. | Interop reference | GPL-3.0 |
| Rig & motion | [Humanoit ARDY provider](https://github.com/koblavi/humanoit-ardy) | Humanoit motion-provider adapter for NVIDIA ARDY. | External adapter; weights not included | MIT |
| Rig & motion | [NVIDIA ARDY](https://github.com/nv-tlabs/ardy) | Interactive human-motion generation research and inference. | Research reference; verify model terms | Apache-2.0 |
| Editor foundations | [Three.js](https://github.com/mrdoob/three.js) | Browser 3D rendering and asset presentation. | Upstream-documented foundation | MIT |
| Editor foundations | [three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh) | Accelerated spatial queries and raycasts for Three.js meshes. | Upstream-documented foundation | MIT |
| Editor foundations | [meshoptimizer](https://github.com/zeux/meshoptimizer) | Mesh optimization and compression. | Upstream-documented foundation | MIT |
| Editor foundations | [MediaPipe](https://github.com/google-ai-edge/mediapipe) | Media perception and pose-related processing. | Upstream-documented foundation | Apache-2.0 |
| Editor foundations | [Momentum](https://github.com/facebookresearch/momentum) | Kinematic motion and numerical optimization. | Upstream-documented foundation | MIT |
| Editor foundations | [PyTorch](https://github.com/pytorch/pytorch) | Tensor computation and machine learning. | Upstream-documented foundation | Verify upstream |
| Editor foundations | [Zig](https://github.com/ziglang/zig) | Systems-language tooling; GitHub repository directs visitors to Codeberg. | Upstream-documented reference | MIT |
| Editor foundations | [MCP TypeScript SDK](https://github.com/modelcontextprotocol/typescript-sdk) | Model Context Protocol clients and servers. | Upstream-documented foundation | Verify upstream |
| Related projects | [Humanoit Character Studio](https://github.com/PopeyeP1ay/Humanoit-Character-Studio) | Independent related character editor and motion capture workflow. | Reference; not a dependency | MIT |
| Related projects | [Humanoit Windows Launcher](https://github.com/K0KU20/Humanoit-Windows-Launcher) | Independent Windows launch workflow. | Reference; not a dependency | MIT |
| Related projects | [humanoit-rs](https://github.com/Skbindas/humanoit-rs) | Independent Rust character-engine and motion-interop implementation. | Reference; not a dependency | Verify upstream |
| Related projects | [Google GNM](https://github.com/google/GNM) | Parametric head modeling and facial-perception research. | Research/interop reference | Apache-2.0 |
| Related projects | [Workbench](https://github.com/directed-games/Workbench) | Independent agent-assisted game and character authoring workflows. | Reference; not a dependency | GPL-3.0 |
| Blender agent tools | [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | Third-party MCP integration for controlling an existing Blender session. | External reference | GPL-3.0 |
| Blender agent tools | [Blender Skills](https://github.com/EL4CTEO/blender-skills) | Agent workflow skills for modeling, UVs, rigging, materials, export and QA. | External reference | MIT |
| Rig & motion | [GameRig](https://github.com/Arminando/GameRig) | Rigify-based Blender game skeleton authoring and clean deform-bone exports. | Compatibility candidate | GPL-2.0 |
| Rig & motion | [Kimodo](https://github.com/nv-tlabs/kimodo) | Text- and constraint-driven human or humanoid motion generation. | Research reference; model terms separate | Apache-2.0 |
| Rig & motion | [Kimodo Rust](https://github.com/Skbindas/kimodo-rs) | Experimental motion parsing, kinematic demo and GLB bake. | Hold; no LICENSE file, invalid hierarchy and no skin in tested auto-rig bake ([reviewed 2026-12-29 @ a01ddd7](https://github.com/Skbindas/kimodo-rs/tree/a01ddd7757b002b70f76c390f1b1b8a26de53f9f)) | Verify upstream |
| Character research | [Humanoit GNM experimental engine](https://github.com/MiniDraco/humanoit-gnm) | GNM body, identity and rig implementation; independent engine experiment. | Reference only; CI failed at checked head; engine and export parity unverified ([reviewed 2026-12-29 @ e621f01](https://github.com/MiniDraco/humanoit-gnm/tree/e621f01d2296ecd0ea199cdaf387ded1ba2e8e44)) | MIT |
| Character research | [Game Human Characters](https://github.com/yacaeh/game-human-characters) | Agent workflow for NPC face recipes, multi-view fitting and groom diagnostics. | Workflow reference; not an installed or hero-character pipeline ([reviewed 2026-12-29 @ 07da2a7](https://github.com/yacaeh/game-human-characters/tree/07da2a7a3e51363ef0b877644cfd61e46b5287ab)) | MIT |
| Character research | [ComfyUI MeRiTA](https://github.com/Burgstall-labs/ComfyUI-MeRiTA) | Experimental sheet-to-character generation and motion-driven rigging. | External research; static unrigged input only; model rights and VRAM separate ([reviewed 2026-12-29 @ e8ee98d](https://github.com/Burgstall-labs/ComfyUI-MeRiTA/tree/e8ee98d9e7de230e966d42ba50244e18dddc598a)) | AGPL-3.0 |
| Deployment & printing | [Kasm Humanoit](https://github.com/sullyschoice/kasm-humanoit) | Browser-hosted deployment and print workflow. | Watch; image CI and synthetic print checks only; no detected license ([reviewed 2026-12-29 @ d30d047](https://github.com/sullyschoice/kasm-humanoit/tree/d30d04715ebc6df9cbef55013a6095dcb0547bb3)) | Verify upstream |

<!-- END GENERATED TOOL CATALOG -->

### Reviewed character research candidates

These five source reviews identify narrow opportunities for original, model-free validation; none changes the current character engine, rig, assets or installation.

- **Humanoit GNM:** the independent engine experiment ships a GNM body and identity modes, but its [checked CI run failed](https://github.com/MiniDraco/humanoit-gnm/actions/runs/52485151440), and face/hair and game-ready export parity are not established. [Upstream GNM PR #150](https://github.com/azakhary/humanoit/pull/150) closed without merge. Keep the existing rig and validate semantic joint and foot-contact measurements independently.
- **Game Human Characters:** 24/24 published roster recipes were deterministic in a model-free source check. This is an NPC workflow reference, not a validated hero asset pipeline. Useful concepts include registered multi-view landmark residuals and groom-tip recovery measurements; do not copy its automated editor mutations or replace existing facial topology.
- **MeRiTA:** [v0.2.0](https://github.com/Burgstall-labs/ComfyUI-MeRiTA/releases/tag/v0.2.0) is external image-to-character research, licensed AGPL-3.0-or-later for its software. The model-free character-folder test rejected existing rigged input as designed; no inference or native import was validated. Model rights and author-reported GPU memory demands (27 GB generation, higher for some head operations) are independent gates. Foot-contact, garment-clearance and hand-stability tests are useful ideas, without copying the implementation.
- **Kasm Humanoit:** watch, rather than integrate. [CI at the checked head](https://github.com/sullyschoice/kasm-humanoit/actions/runs/52545810796) built two deployment images and exercised synthetic print workflow checks. No local deployment, actual print or detected license was established.
- **Kimodo Rust:** hold production integration. Its Cargo/README metadata declares Apache-2.0 but the checked tree lacks a LICENSE file. An offline CLI bake of a valid tiny nested GLB reported a rig while producing zero skins and a duplicate parent; MCP motion generation is a kinematic demo. Require hierarchy, actual skin binding, rest-basis retargeting and contact validation before any use on a character.

## Recipe contract

- Discover existing installations and versions before installing.
- Keep one canonical path per dependency and asset; reuse local GLBs.
- Pin verified versions and hashes before activating a recipe.
- Distinguish built-in dependencies, independently installed tools, optional integrations, and research-only references.
- Never equate a dependency being present with its being integrated or working.
- Preserve upstream licensing and keep model/data licenses separate from code.
- Ensure local renderer, garment layers, rig, animation and MCP behavior survive updates.

`recipes.json` is the starting inventory. Run `node tools/plan.mjs` to list modules and readiness without installing or modifying anything. The manifest specifies integration targets, not claims of live installation. External adapters must be independently verified before activation. No character assets, proprietary model weights or machine-specific paths are distributed here.

## Forgekeeper Studios tools

These are original utility surfaces in this repository, separate from the upstream projects listed above.

| Tool | Role | Run | Status |
|---|---|---|---|
| [GLB Embedded PNG Patch](tools/glb-image-patch.py) | Read-only image inspection/comparison and guarded local replacement within existing GLB allocation | `python tools/glb-image-patch.py --help` | Implemented; synthetic replacement and read-only asset comparison |
| [GLB Layer Audit](tools/glb-layer-audit.py) | Read-only triangle crossing audit for two authored GLB material surfaces, in mesh-local or node-aware scene space | `python tools/glb-layer-audit.py --help` | Implemented; local geometry verification |
| [Multi-view Landmark Residual](tools/landmark-residual.mjs) | Read-only registered 2D landmark error reporting, per-view RMS/max gates and signed offsets | `node tools/landmark-residual.mjs tests/landmark-residual-fixture.json` | Implemented; synthetic validation only |
| [Recipe Planner](tools/plan.mjs) | Validate and enumerate the modular integration contract without installing dependencies | `node tools/plan.mjs` | Implemented |
| [Catalog Renderer and Coverage Checker](tools/render-catalog.mjs) | Generate this README table and verify exact manifest coverage without duplicate projects | `node tools/render-catalog.mjs --check` | Implemented |

### GLB Embedded PNG Image Patch

`tools/glb-image-patch.py` is a standard-library-only, offline GLB 2 utility. It inspects embedded image indices, MIME types, SHA256 digests and lengths, and reports whether each image can be replaced safely, including recognized texture, material-slot and direct extension references. `compare` reports image digest changes by index; if either present image has no readable digest, it reports `uncomparable` rather than asserting equality or inequality, with per-side inspection reasons. Added or removed indices remain explicit. The optional non-image bufferView digest multiset is a conservative byte comparison, **not semantic rig parity**.

```sh
python tools/glb-image-patch.py inspect model.glb
python tools/glb-image-patch.py compare before.glb after.glb --nonimage-bufferViews
python tools/glb-image-patch.py replace-image model.glb --index 0 \
  --expected-old-sha256 OLD_IMAGE_SHA256 --png replacement.png --output model-patched.glb
```

For a PNG already embedded in another GLB, use `--source-glb donor.glb --source-image-index 2` instead of `--png`. Replacement requires an exact expected old-image digest, valid PNG structure and CRCs, matching dimensions, and a replacement no larger than the existing allocation. An embedded PNG may include only the exact zero-byte alignment padding (up to three bytes) needed to reach a four-byte boundary; standalone PNGs remain strict. The image digest covers the full declared bufferView, including any retained padding. This is not a complete pixel-decoding or Khronos conformance check. The output must be a new path. JSON and BIN chunk positions and GLB size stay fixed; a shorter image updates only its bufferView `byteLength` and zeroes the retired allocation tail. Shared, overlapping or accessor/extension-referenced bufferViews are always refused. Declared EXT_meshopt_compression source ranges are independently checked; an overlapping compressed source or a compressed target view is also refused. An image used by multiple texture objects, material slots or recognized extension consumers is also refused by default even when its binary allocation is exclusive. Inspect the listed paths first; use `--allow-shared-image` only when every listed use should intentionally receive the same image. This opt-in never bypasses bufferView checks. The reference scan covers core texture sources, texture extension source pointers, material `*Texture.index` fields (including extensions), VRM 0 texture properties/thumbnail, VRM 1 thumbnail and image-based light specular images. It does not interpret arbitrary custom extension or extras semantics; consult their contracts before patching. Unknown chunks and JSON extensions are preserved. This is a byte-level image utility, not a geometry, rig, animation or runtime validator.

### GLB Layer Audit

The optional audit uses Python and NumPy; it does not install packages or modify the GLB. It checks noncoplanar interior triangle crossings in two named material surfaces of the same mesh-local coordinate space.

```sh
python tools/glb-layer-audit.py model.glb --mesh 0 --surface-a Outer --surface-b Lining --fail-on-crossings
```

Replace the mesh index and material names with those from your own asset. Optional inclusive accessor-row ranges can isolate exact garment components. The default preserves mesh-local auditing: both surfaces are from the same mesh, before node transforms.

For independently placed garments, instanced meshes, or layers stored on separate mesh nodes, opt into scene-space geometry:

```sh
python tools/glb-layer-audit.py model.glb --mesh 0 --surface-a Outer --surface-b Lining --apply-node-transforms --node-a 2 --node-b 5 --fail-on-crossings
```

Here node 2 references mesh 0; node 5 may reference another mesh. With no node selectors, the unique instance of mesh 0 is used for both. Select `--scene` when needed; the tool refuses ambiguously instanced mesh selection, invalid hierarchies, non-affine matrices and singular selected transforms. It composes authored glTF matrix/TRS transforms through the parent hierarchy, not animated transforms. JSON discloses coordinate space, scene, both meshes and nodes, candidate pairs and crossing triangles. Exit 1 means crossings when requested; exit 2 means invalid input or exhausted budget. This tool does **not** evaluate skinning, morph targets, coplanar overlap, cloth deformation over time or runtime asset acceptance. It is one diagnostic in a larger fit QA workflow, not a substitute for visual and motion validation. See `--help` for options.

Run the self-contained synthetic regression fixtures (NumPy required; no external assets):

```sh
python -m unittest discover -s tests -v
```

### Multi-view Landmark Residual

Use matched, explicitly registered reference/candidate image coordinates from at least two views. Supply identical semantic landmark IDs per view, image dimensions, an independent reference scale in pixels, and caller-defined normalized RMS/max thresholds. The scale should be measured from a known reference feature, never fitted to the candidate. See the [synthetic input](tests/landmark-residual-fixture.json) for the schema. No portraits, detector models or private data are bundled.

```sh
node tools/landmark-residual.mjs tests/landmark-residual-fixture.json
node --test tests/*.test.mjs
```

The report includes per-landmark signed pixel differences, normalized Euclidean error, per-view RMS and maximum, and aggregate counts and error. Every view must pass both gates. Exit 0 means all configured gates passed, 1 means a threshold exceeded, and 2 means invalid input. This is an original offline metric, not camera registration, face recognition, identity scoring, 3D reconstruction or native export acceptance. The fixture's thresholds and coordinates are synthetic examples, not production standards. Match cameras, framing, pose, expressions and landmark definitions before comparing real renders; inspect the actual image and rig independently.

<!-- BEGIN GENERATED UPSTREAM CONTRIBUTIONS -->
### Upstream catalog and contributions

The community extension recipe reference was accepted in [PR #203](https://github.com/azakhary/humanoit/pull/203). Read the [upstream Companion documentation at the checked main commit](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/docs/companion.md#community-extension-recipes) and its [immutable merge commit](https://github.com/azakhary/humanoit/commit/fab8f7542dc567d73100a110dbc273713ee184bd). This is acknowledgment of the independent catalog, not certification of every listed tool as an installed plugin.

**2026-12-31 upstream snapshot:** [main 9590657](https://github.com/azakhary/humanoit/commit/959065747c8c8a414a30b73dd648870ffa357086) and [dev 9590657](https://github.com/azakhary/humanoit/commit/959065747c8c8a414a30b73dd648870ffa357086) declare source version **1.7.0**. Matching GitHub version tag: not observed; published release record: not observed. The original recipe compatibility baseline remains 1.4.0; the source version observation is not a compatibility or installed-build claim.

**17 merged, 0 open** contributions at this snapshot. Merged rows were verified in both checked branches; open rows link to their exact PR heads.

| Contribution | Upstream PR | State / immutable commit | Scope / evidence |
|---|---|---|---|
| Add opt-in synthetic viewport comparison and lifecycle checks | [#195](https://github.com/azakhary/humanoit/pull/195) | Merged · [8ada2c9](https://github.com/azakhary/humanoit/commit/8ada2c9063d1731d3ee03f2b4f0e2e6fa10dfaf3) | Synthetic-only deterministic viewport comparison; no model reader, vendor runtime or loading route. |
| Preserve imported garment textures up to 4K | [#199](https://github.com/azakhary/humanoit/pull/199) | Merged · [00ad3f1](https://github.com/azakhary/humanoit/commit/00ad3f138d25b0ae46daadfc6268d9c0ee87cc57) | 4K map fidelity, pixel-only metadata handling and total decoded texture budget; maintainer reported 44 focused tests on the 1.5.0 tree with local character packages installed; broader clothing suite not rerun. ([upstream review](https://github.com/azakhary/humanoit/pull/199#issuecomment-8189912129)) |
| Preserve depth for opaque garment cutouts | [#200](https://github.com/azakhary/humanoit/pull/200) | Merged · [0542d0e](https://github.com/azakhary/humanoit/commit/0542d0ea63474457881508e02052fca707b237d9) | Opaque garment depth and cutout coverage. |
| Restore the workspace belonging to each editor tab | [#201](https://github.com/azakhary/humanoit/pull/201) | Merged · [8d02571](https://github.com/azakhary/humanoit/commit/8d02571a5ff92b5e138495585e49c43026e0047c) | Per-tab workspace identity. |
| Keep one active native folder picker per editor context | [#202](https://github.com/azakhary/humanoit/pull/202) | Merged · [aa6558c](https://github.com/azakhary/humanoit/commit/aa6558cbf17915c1c55fb71573314e0fd5c4d5a8) | Native folder-picker ownership. |
| Document community Humanoit extension recipes | [#203](https://github.com/azakhary/humanoit/pull/203) | Merged · [fab8f75](https://github.com/azakhary/humanoit/commit/fab8f7542dc567d73100a110dbc273713ee184bd) | Independent community catalog documentation only; not a native plugin loader. |
| Keep strand shadows when clothing adds a jewelry mask | [#204](https://github.com/azakhary/humanoit/pull/204) | Merged · [e19bfef](https://github.com/azakhary/humanoit/commit/e19bfef7bdfdd4fdcf5b7374bf6eddbea12f73a7) | Strand shadows with clothed skin and makeup. |
| Add local two-point piercing fit and jewelry clearance checks | [#205](https://github.com/azakhary/humanoit/pull/205) | Merged · [23e0eec](https://github.com/azakhary/humanoit/commit/23e0eec0c039604e78a6aab9fe24ea3725db7ee1) | Local two-point jewelry piercing fit. |
| Add regional fit recipes to public build validation | [#206](https://github.com/azakhary/humanoit/pull/206) | Merged · [113c41d](https://github.com/azakhary/humanoit/commit/113c41d567c603d2d7699b1ba068c011ddf38929) | Regional fit recipes and public CI coverage. |
| Preserve collar alpha coverage during mip filtering | [#212](https://github.com/azakhary/humanoit/pull/212) | Merged · [87f7e9d](https://github.com/azakhary/humanoit/commit/87f7e9ddb824d185d4e0f401857536dd79988109) | Masked collar pigment across mip filtering. |
| Preserve layered depth precision in distant perspective views | [#213](https://github.com/azakhary/humanoit/pull/213) | Merged · [a4b80c7](https://github.com/azakhary/humanoit/commit/a4b80c74e5023cc324a4b94186b3ced8ff6533e2) | Layered depth precision at distance. |
| Register raised fingernail plates to actual nail-bed contours | [#214](https://github.com/azakhary/humanoit/pull/214) | Merged · [b1a6deb](https://github.com/azakhary/humanoit/commit/b1a6deb1a5431eb3060644afab9a97ac8977c24b) | Raised fingernail plate alignment. |
| Preserve source shape for opt-in rigid project props and footwear | [#221](https://github.com/azakhary/humanoit/pull/221) | Merged · [d11f653](https://github.com/azakhary/humanoit/commit/d11f65392867c16f296e7dc2309ccde8dfc7e8a6) | Opt-in source shape for project props and footwear. ([issue #180](https://github.com/azakhary/humanoit/issues/180)) |
| Preserve fitted scalp groom Alembic export parity | [#225](https://github.com/azakhary/humanoit/pull/225) | Merged · [90b2b29](https://github.com/azakhary/humanoit/commit/90b2b29597e0904216ee8c29e2a9937d0fddf53e) | Fitted scalp groom Alembic parity; receiving Unreal importer not verified. |
| Minimize photo metadata in Hair Studio cloud references | [#227](https://github.com/azakhary/humanoit/pull/227) | Merged · [6cf1cbe](https://github.com/azakhary/humanoit/commit/6cf1cbe8920435e230d05302aa8eb84afb35f0b0) | Hair Studio explicit cloud metadata minimization; wizard storage and direct provider API outside scope. |
| Articulated accessory workshop | [#239](https://github.com/azakhary/humanoit/pull/239) | Merged · [6763d01](https://github.com/azakhary/humanoit/commit/6763d01de61d1c5ca6876953ad1dca1e498eab7c) | Rigid pieces, joint chains and branching skins attached to existing character bones; saves and exports authored rig weights. Existing geometry-only export boundary preserved; separate weighted project garment path belongs to upstream #235. |
| Add lightweight issue and pull request triage labels | [#240](https://github.com/azakhary/humanoit/pull/240) | Merged · [fceff15](https://github.com/azakhary/humanoit/commit/fceff150020df89bfe08a197641feb477886e73e) | Issue-form defaults and contributor triage guidance; no new CI job, credentials, or changed review/merge rules. |

#### Relevant upstream workflows from other contributors

These are separately attributed host capabilities and proposals, not Forgekeeper contributions or installed adapters. Open PR heads and proposal issues are reference-only; merged entries were checked in both branches.

| Workflow | Contributor | Upstream | State / evidence | Boundary |
|---|---|---|---|---|
| GNM body integration | [@kangig94](https://github.com/kangig94) | [#150](https://github.com/azakhary/humanoit/pull/150) | Closed, not merged – [285976b](https://github.com/azakhary/humanoit/pull/150/commits/285976bde881c7ed7f43393cf6bb69b3fb923edd) | Closed without merge; independent GNM reference is not a native host body. |
| Layered short-crop hairline | [@JS190-prog](https://github.com/JS190-prog) | [#222](https://github.com/azakhary/humanoit/pull/222) | Merged – [5b46596](https://github.com/azakhary/humanoit/commit/5b465960246ea40d736e2c3441a30f6b61ed5c64) | Native hairstyle refinement. |
| Crown, lower-face and ear controls | [@JS190-prog](https://github.com/JS190-prog) | [#223](https://github.com/azakhary/humanoit/pull/223) | Merged – [8ca8265](https://github.com/azakhary/humanoit/commit/8ca8265374dff841d2e7efe54efb9f19a3e025b2) | Native anatomy controls; not an external body provider. |
| Outer-eye liner wing | [@JS190-prog](https://github.com/JS190-prog) | [#224](https://github.com/azakhary/humanoit/pull/224) | Merged – [18c8c26](https://github.com/azakhary/humanoit/commit/18c8c26129e055e84cb43b0dd045ad2d0be954fc) | Native makeup authoring. |
| Local MetaHuman body and face import | [@8Maverik8](https://github.com/8Maverik8) | [#230](https://github.com/azakhary/humanoit/pull/230) | Merged – [d092722](https://github.com/azakhary/humanoit/commit/d092722de35e9a84beb468b3a38eacb3d9edfa48) | Editable uncompressed packages, source notices retained on export; separately licensed input assets remain user-supplied. |
| Face/body specular maps | [@8Maverik8](https://github.com/8Maverik8) | [#231](https://github.com/azakhary/humanoit/pull/231) | Merged – [0bb6bca](https://github.com/azakhary/humanoit/commit/0bb6bca87f38038d6ebdc0eb5ccf31fea0e36ba5) | Native viewport specular texture controls and project persistence. |
| Reopen projects from local store after refresh | [@8Maverik8](https://github.com/8Maverik8) | [#233](https://github.com/azakhary/humanoit/pull/233) | Merged – [f907477](https://github.com/azakhary/humanoit/commit/f90747775f0cddc3e8f74a2ca77a414596584d6a) | Local project lifecycle fix. |
| Partial folder-import recovery | [@sep-zxy](https://github.com/sep-zxy) | [#234](https://github.com/azakhary/humanoit/pull/234) | Merged – [41dfb5b](https://github.com/azakhary/humanoit/commit/41dfb5b76e154da1bc4a1664037605a73f37cb11) | Retain readable projects when one selected file disappears. |
| Weighted project garments | [@8Maverik8](https://github.com/8Maverik8) | [#235](https://github.com/azakhary/humanoit/pull/235) | Merged – [c02a580](https://github.com/azakhary/humanoit/commit/c02a580433086d64fa4853edddc3edfd753a1d24) | Compatible wearer fitting and pose following via imported bone weights; not a generic cloth simulation engine. |
| Sewn dress shirt | [@santoshtanugula](https://github.com/santoshtanugula) | [#238](https://github.com/azakhary/humanoit/pull/238) | Merged – [3f98cd5](https://github.com/azakhary/humanoit/commit/3f98cd58b620a40e998f9b0f997b1009ac7da999) | Native editable garment pattern fitted to wearer; jacket is separately proposed in #263. |
| Larger local MetaHuman packages | [@8Maverik8](https://github.com/8Maverik8) | [#241](https://github.com/azakhary/humanoit/pull/241) | Merged – [7762eb8](https://github.com/azakhary/humanoit/commit/7762eb8d147371b0b7caaaab0433fcde723051fc) | Up to 1 GB on devices reporting sufficient memory; conservative limit when memory is unknown. |
| MetaHuman clothing/material import | [@8Maverik8](https://github.com/8Maverik8) | [#242](https://github.com/azakhary/humanoit/pull/242) | Merged – [99b136d](https://github.com/azakhary/humanoit/commit/99b136d374e144a4aca68ae03f646bcbfd996063) | Fitted weighted clothing and material maps from user-supplied packages; not a bundled asset library. |
| MetaHuman editable eye settings | [@8Maverik8](https://github.com/8Maverik8) | [#248](https://github.com/azakhary/humanoit/pull/248) | Merged – [8dbd9c0](https://github.com/azakhary/humanoit/commit/8dbd9c001422017521ab984e82b2dcb525542ede) | Native eye settings carried through import. |
| HDRI backgrounds and environment lighting | [@Leviathan2439](https://github.com/Leviathan2439) | [#250](https://github.com/azakhary/humanoit/pull/250) | Merged – [0cfe4e3](https://github.com/azakhary/humanoit/commit/0cfe4e3f982107d11c1cf6ecc2593abebb2540a9) | Native scene backgrounds/environment lighting; verify third-party HDRI rights. |
| Humanoit 1.7.0 source release | [@azakhary](https://github.com/azakhary) | [#251](https://github.com/azakhary/humanoit/pull/251) | Merged – [9590657](https://github.com/azakhary/humanoit/commit/959065747c8c8a414a30b73dd648870ffa357086) | Maintainer reports public suite 1,097 passed/7 skipped and platform builds plus audits. No matching GitHub version tag or published release record observed; not a local runtime acceptance. |
| MetaHuman notice through partial fits | [@8Maverik8](https://github.com/8Maverik8) | [#252](https://github.com/azakhary/humanoit/pull/252) | Open PR – [75380d6](https://github.com/azakhary/humanoit/pull/252/commits/75380d672b7f6bba28f516f313b0b65f5784636c) | Proposed retention of original source notice where imported shape survives a partial fit. |
| Compressed MetaHuman package support | [@8Maverik8](https://github.com/8Maverik8) | [#253](https://github.com/azakhary/humanoit/pull/253) | Open PR – [981c7e2](https://github.com/azakhary/humanoit/pull/253/commits/981c7e2111492373ed3ea375e59bca5b194a8810) | Proposes user-selected, exact verified Oodle library from local Unreal installation; not redistributed, downloaded, installed or merged. |
| Replaceable image and mesh providers | [@ianscrivener](https://github.com/ianscrivener) | [#257](https://github.com/azakhary/humanoit/issues/257) | Proposal (open issue; no implementation commit) | Separate image and resumable mesh contracts; ComfyUI GLB pipeline discussed, no approved adapter implementation. Await upstream maintainer decision. Existing providers remain unchanged. |
| Display and save imported strands | [@8Maverik8](https://github.com/8Maverik8) | [#258](https://github.com/azakhary/humanoit/pull/258) | Open PR – [ba21226](https://github.com/azakhary/humanoit/pull/258/commits/ba212260674ed4f81967862671c953de5654360c) | Display, fit and save strands only; by itself no user import path. No strand export; visible imported strands block model export unless hidden/covered, as described in PR. |
| MetaHuman hairstyle importer | [@8Maverik8](https://github.com/8Maverik8) | [#259](https://github.com/azakhary/humanoit/pull/259) | Open PR – [da64c03](https://github.com/azakhary/humanoit/pull/259/commits/da64c03b32c9d9d6e6c088c45a3af3a6039cc295) | Stacked on #258; imports and fits the worn hairstyle from uncompressed package. Compressed packages need #253. Missing/ambiguous variants remain skipped; no actual strand export. |
| Sewn two-button suit jacket | [@santoshtanugula](https://github.com/santoshtanugula) | [#263](https://github.com/azakhary/humanoit/pull/263) | Open PR – [54dce88](https://github.com/azakhary/humanoit/pull/263/commits/54dce8880fcc68a6e69dc9cf44607c8316cb03d4) | Editable notched lapels, collar, vent and two-piece sleeves; pattern fit settings. Proposed successor to merged dress shirt #238, not a shipped library item. |
| Mirrored GLB front-face winding | [@cangen185-sudo](https://github.com/cangen185-sudo) | [#264](https://github.com/azakhary/humanoit/pull/264) | Open PR – [9f0c5d3](https://github.com/azakhary/humanoit/pull/264/commits/9f0c5d38f8ffdce660c663d0955f75e7838be3db) | Proposed negative world determinant winding correction before texture index copying. Synthetic reflection regressions; joint-space reflections outside scope. Not a merged GLB importer fix. |

Merged means accepted upstream, not proof of a distributed package, local deployment or runtime compatibility. The original catalog verification date remains 2026-12-28; later reviewed additions carry individual dated pins. Tool maturity and licensing are independent of contribution status.

<!-- END GENERATED UPSTREAM CONTRIBUTIONS -->

## Contribute and discover

Help keep this a useful, attributable resource: add or correct a project using its canonical repository URL, purpose, license metadata, and **verified integration boundary**. See [CONTRIBUTING.md](CONTRIBUTING.md). Discover relevant projects through the linked table, official upstream documentation and community roundups, including [this 12-project character tooling roundup](https://x.com/alucardiox/status/2137607969303048631). Each external project retains its own authorship and license.

Native editor plugin registration and comprehensive live validation remain in development. Do not install packages or apply source patches blindly. No character assets, private paths or restricted model weights are distributed.

## License

The original tools, catalog and documentation in this repository are available under the [MIT License](LICENSE). Linked third-party projects, models, data and assets are not relicensed; each retains its own terms.
