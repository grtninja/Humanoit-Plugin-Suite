# Humanoit Plugin Suite

A private Forgekeeper Studios recipe repository for building on the Humanoit editor. Humanoit remains the host; plugins and external adapters extend its workflow without duplicating character assets or creating a second editor.

## Recipe contract

- Discover existing installations and versions before installing.
- Keep one canonical path per dependency and asset; reuse local GLBs.
- Pin verified versions and hashes before activating a recipe.
- Distinguish built-in dependencies, independently installed tools, optional integrations, and research-only references.
- Never equate a dependency being present with its being integrated or working.
- Preserve upstream licensing and keep model/data licenses separate from code.
- Ensure local renderer, garment layers, rig, animation and MCP behavior survive updates.

`recipes.json` is the starting inventory. Run `node tools/plan.mjs` to list modules and readiness without installing or modifying anything. The manifest specifies integration targets, not claims of live installation. Existing Toolkit adapters must be extracted and generalized before activation; no private character data or machine-specific paths belong in this repository.

## Existing work

- Humanoit upstream: https://github.com/azakhary/humanoit
- Existing neural viewport contribution: https://github.com/azakhary/humanoit/pull/195
- 4K maps, opaque cutouts, workspace identity, folder chooser: PRs 199–202.
- Existing local Avatar Toolkit modules: garment fit and source asset inspection, motion catalogs, neural viewport routes, model editing, and mod intake. Migrate the general-purpose code only.

Native editor plugin registration and live validation are not yet complete. Do not apply source patches or install packages blindly.
