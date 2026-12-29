# Contributing to the public tooling catalog

This is the Forgekeeper Studios community catalog and local utility collection for character creation, Humanoit and related 3D workflows. It is independent of the upstream projects.

## Add or update a project

1. Confirm its canonical public repository, purpose, licensing and current maintenance status from the original project. A link is not permission to redistribute its assets, source or weights.
2. Add the canonical repository ID to the relevant module in `recipes.json`, and add the corresponding entry in `catalog` with a concise original description and honest integration boundary. Set uncertain licensing metadata to `NOASSERTION`.
3. Regenerate the README and run the checks:

```sh
node tools/render-catalog.mjs
node tools/render-catalog.mjs --check
node tools/plan.mjs
node --test tests/catalog-render.test.mjs
```

4. Submit a focused pull request describing the source, compatibility evidence, and whether the change is documentation, a candidate adapter or verified integration. Do not describe source-only checks as live application acceptance.

## Refresh upstream contribution provenance

Keep the repository-wide catalog verification date separate from the host source snapshot. Before changing the latter, verify both current upstream branch heads, the declared source version, and matching GitHub tag/release records. Record each contribution's actual state and immutable merge commit (merged) or PR head (open) in the manifest; confirm claimed merges in both checked branches. Link independent test reports without presenting them as your own tests or a blanket compatibility claim. Regenerate and check the README with the commands above.

## Add a utility

Keep utilities locally runnable and narrowly scoped. Document inputs, outputs, dependencies, supported formats, failure behavior and limitations. Validate against authorized assets without committing those assets, proprietary model weights, private paths, credentials or personal data. A reproducible public fixture may be added only when its redistribution terms permit it.

The catalog links independent projects. Preserve attribution. Original contributions to this repository are provided under the [MIT License](LICENSE). Linked projects and their assets, data, models and weights retain their own terms; public visibility is not permission to redistribute them.
