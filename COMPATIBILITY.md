# Compatibility and attribution

This is an independent community catalog, not an official Humanoit distribution or a claim that every listed tool is a native Humanoit plugin. Humanoit accepted the community extension catalog link in [PR #203](https://github.com/azakhary/humanoit/pull/203) and the reference is present in the [checked main/dev source tree](https://github.com/azakhary/humanoit/blob/959065747c8c8a414a30b73dd648870ffa357086/docs/companion.md#community-extension-recipes). That tree declares version 1.7.0; a matching GitHub tag or published release was not observed on 2026-12-31. This is not a native plugin API certification or full adapter validation. Each project is independently maintained and governed by its own license; linking does not grant redistribution rights.

- Humanoit core: use the existing local setup, documented Companion services, and MCP interfaces.
- External tools: exchange through documented formats such as GLB, VRM and garment patterns. Verify the adapter, license and compatible version individually.
- A research-only recipe is never part of a production installation.
- NvidiaWarp-GarmentCode: upstream license restricts use to non-commercial research/evaluation. GarmentCode pattern tooling is separately licensed.
- Mesh-2-Hair: distinguish source license and the bundled Studio Engine license.
- Handcraft: native Unreal plugin compatibility differs from the neutral asset formats.
- Do not download models requiring a publisher agreement as part of automated installation.

The catalog planner is dependency-free; run with Node.js 22 or newer. It does not download, execute, or install the listed software.

The five individually pinned character-research additions are reference/watch/hold entries, not installed adapters. The original landmark-residual utility uses Node.js only and accepts registered coordinate JSON, not raw portraits or models. It uses caller-supplied gates and does not certify character identity, rig validity, or native import.

The 1.7.0 source includes editable uncompressed MetaHuman body/face, eye and clothing imports, weighted garment fitting, and the articulated accessory workshop. Open PRs for compressed packages, imported-strand display/import, jacket patterns and mirrored GLB winding are not part of this verified source snapshot. The replaceable-provider issue is a proposal only; no ComfyUI provider is installed or approved. See the generated upstream workflow table for immutable evidence and separate contributor attribution.
