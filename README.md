# Humanoit Plugin Suite

A community-maintained Forgekeeper Studios toolkit and public ecosystem map for Humanoit, Blender, AI-assisted 3D character creation, game-ready rigging, animation, cloth simulation, strand hair, VRM/GLB asset validation, Unreal Engine interoperability, and Model Context Protocol (MCP). Humanoit remains the host; plugins and external adapters extend its workflow without duplicating character assets or creating a second editor.

The table is generated from the versioned recipe manifest; use `node tools/render-catalog.mjs --check` to verify coverage and `node tools/render-catalog.mjs` to refresh the visible README after adding a reviewed source.

<!-- BEGIN GENERATED TOOL CATALOG -->
## Public ecosystem tooling catalog

**52 public repositories** checked on 2026-12-28. Each link goes to the project’s own repository. The table describes catalog roles, not claims that each tool is installed, compatible or integrated. License labels are repository metadata only; verify code, model, data, asset and distribution terms separately. “Verify upstream” is not an open-source license grant.

| Category | Public project | What it does | Integration status / boundary | Repository license |
|---|---|---|---|---|
| Forgekeeper integration | [Humanoit Plugin Suite](https://github.com/grtninja/Humanoit-Plugin-Suite) | Community integration recipes, inventory and validation; no second editor. | Catalog documented upstream (PR #203); native plugins pending | MIT |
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
| Materials & authoring | [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | Node-based local image and model workflows. | Adapter candidate; workflow/model terms separate | GPL-3.0 |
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

<!-- END GENERATED TOOL CATALOG -->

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
| [GLB Layer Audit](tools/glb-layer-audit.py) | Read-only triangle crossing audit for two authored GLB material surfaces, in mesh-local or node-aware scene space | `python tools/glb-layer-audit.py --help` | Implemented; local geometry verification |
| [Recipe Planner](tools/plan.mjs) | Validate and enumerate the modular integration contract without installing dependencies | `node tools/plan.mjs` | Implemented |
| [Catalog Renderer and Coverage Checker](tools/render-catalog.mjs) | Generate this README table and verify exact manifest coverage without duplicate projects | `node tools/render-catalog.mjs --check` | Implemented |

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

### Upstream catalog and contributions

On 2026-12-29, Humanoit accepted the community extension recipe reference in [PR #203](https://github.com/azakhary/humanoit/pull/203). Read the [upstream Companion documentation](https://github.com/azakhary/humanoit/blob/dev/docs/companion.md) or its [immutable merge commit](https://github.com/azakhary/humanoit/commit/fab8f7542dc567d73100a110dbc273713ee184bd). This is upstream acknowledgment of the community catalog, not certification of every listed tool as an installed plugin.

| Contribution | Upstream PR | State on 2026-12-29 |
|---|---|---|
| Optional local neural viewport comparison | [#195](https://github.com/azakhary/humanoit/pull/195) | Open; synthetic comparison and model use are distinct |
| Preserve imported 4K garment textures | [#199](https://github.com/azakhary/humanoit/pull/199) | Open; privacy and decoded-memory follow-up |
| Preserve opaque garment cutout depth | [#200](https://github.com/azakhary/humanoit/pull/200) | Merged into dev |
| Restore per-tab workspace identity | [#201](https://github.com/azakhary/humanoit/pull/201) | Merged into dev |
| Avoid duplicate folder-picker requests | [#202](https://github.com/azakhary/humanoit/pull/202) | Merged into dev |
| Document community extension recipes | [#203](https://github.com/azakhary/humanoit/pull/203) | Merged into dev |
| Preserve strand shadows with accessory masks | [#204](https://github.com/azakhary/humanoit/pull/204) | Merged into dev |
| Two-point piercing fit and jewelry clearance | [#205](https://github.com/azakhary/humanoit/pull/205) | Merged into dev |
| Regional fit recipes and build validation | [#206](https://github.com/azakhary/humanoit/pull/206) | Merged into dev |
| Collar alpha coverage during mip filtering | [#212](https://github.com/azakhary/humanoit/pull/212) | Merged into dev |
| Layered depth in distant perspective views | [#213](https://github.com/azakhary/humanoit/pull/213) | Merged into dev |
| Fingernail plate registration to nail beds | [#214](https://github.com/azakhary/humanoit/pull/214) | Merged into dev |
| Opt-in rigid source proportions for props and footwear | [#221](https://github.com/azakhary/humanoit/pull/221) | Open; responds to [#180](https://github.com/azakhary/humanoit/issues/180) |
| Fitted scalp groom Alembic export parity | [#225](https://github.com/azakhary/humanoit/pull/225) | Open; focused synthetic export regression |

Merged into dev means accepted into the upstream development branch; it does not establish release availability, live deployment, or runtime compatibility. The catalog's last full 52-repository verification remains December 28. We keep individual tool maturity and licensing boundaries separate from upstream contribution status.

## Contribute and discover

Help keep this a useful, attributable resource: add or correct a project using its canonical repository URL, purpose, license metadata, and **verified integration boundary**. See [CONTRIBUTING.md](CONTRIBUTING.md). Discover relevant projects through the linked table, official upstream documentation and community roundups, including [this 12-project character tooling roundup](https://x.com/alucardiox/status/2137607969303048631). Each external project retains its own authorship and license.

Native editor plugin registration and comprehensive live validation remain in development. Do not install packages or apply source patches blindly. No character assets, private paths or restricted model weights are distributed.

## License

The original tools, catalog and documentation in this repository are available under the [MIT License](LICENSE). Linked third-party projects, models, data and assets are not relicensed; each retains its own terms.
