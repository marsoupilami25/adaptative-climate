## Related issue

<!-- Every pull request comes from an open issue (CONTRIBUTING.md). The check
"PR rules" fails without it. -->

Fixes #

## Description

<!-- What changes, and why. -->

## Spec

<!-- The spec comes first: SPEC.md, CARD_SPEC.md, ARCHITECTURE.md,
CARD_ARCHITECTURE.md are updated with the code. List the rules added or
changed (e.g. ENT-HUM-3, CARD-DIAL-4), or write "none". -->

## How it was tested

- [ ] Spec and unit tests of the integration (`pytest`)
- [ ] Compatibility suite on the minimum Home Assistant (`tests/integration/compat`)
- [ ] Card tests (`npm test`, `npm run typecheck`, `scripts/compat-scan.py`)
- [ ] Manual scenarios added or updated (`tests/integration/manual`, `tests/card/manual`), and run
- [ ] Lint and format (`ruff check`, `ruff format`, `npm run lint`)

<!-- Say what else you checked by hand, and on which Home Assistant. -->

## Type of change

<!-- Set the matching label on the pull request: exactly one of these. -->

- [ ] 🐛 `bug`: fixes an issue, without breaking anything
- [ ] 🚀 `enhancement`: adds or improves a feature, without breaking anything
- [ ] 📚 `documentation`: documentation only
- [ ] ⚙️ `tech`: refactoring, dependencies, CI, tests
- [ ] ⚠️ `breaking-change`: existing behavior or configuration changes (migration provided when possible)
