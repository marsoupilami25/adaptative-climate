# Contributing

Thanks for your interest in Adaptative Climate! Bug reports, ideas, and pull
requests are welcome.

## Ask, report, propose

- **A question** (how to set it up, which device or sensor to use):
  [Discussions, Q&A](https://github.com/marsoupilami25/adaptative-climate/discussions/categories/q-a).
- **An idea** to talk over first:
  [Discussions, Ideas](https://github.com/marsoupilami25/adaptative-climate/discussions/categories/ideas).
- **A bug**, **a feature request**, or **a task** (documentation, CI,
  cleanup): [an issue](https://github.com/marsoupilami25/adaptative-climate/issues/new/choose),
  with its form.
- **A security vulnerability**: privately, see [SECURITY.md](SECURITY.md).

Issues and discussions are in English; French is welcome too.

## The workflow

Every change goes the same way, the maintainer's included:

1. **An issue.** Each change starts from an open issue. For a change of
   behavior, agree on it in the issue before you code.
2. **A branch** named `<issue number>-<short-title>`, e.g.
   `12-auto-mode-switching`: the button *Create a branch* of the issue
   (box *Development*) makes it and links it to the issue. From a fork, use
   the same name.
3. **A pull request** to `main`, filled from its template:
   - `Fixes #<issue number>` in the description;
   - **exactly one label of type** (below). The check *PR rules* fails
     without the issue or the label.
4. **The checks** must pass: lint, tests of the integration (current and
   minimum Home Assistant), tests of the card, hassfest, HACS.
5. **Squash merge**: the title of the pull request becomes the commit on
   `main`. Write it as the line of a changelog, e.g. *Add a target humidity*.

`main` is protected: no direct push.

## Labels

| Group | Labels | Use |
|---|---|---|
| Type: exactly one on a pull request | `bug`, `enhancement`, `documentation`, `tech`, `breaking-change` | the section of the release notes |
| Scope: optional | `integration`, `card` | filter issues and pull requests |
| State | `needs-triage`, `needs-info`, `duplicate`, `wontfix`, `good first issue`, `help wanted`, `ignore-for-release` | triage; `ignore-for-release` leaves a pull request out of the notes |

New issues get `needs-triage`, removed once looked at. `needs-info`: waiting
for an answer of the author. A question opened as an issue is converted to a
discussion. `good first issue` and `help wanted`: contributions welcome. The labels are kept in
[.github/labels.yml](.github/labels.yml): change them there.

## Write the change

- **The spec comes first.** [documents/SPEC.md](documents/SPEC.md) and
  [documents/ARCHITECTURE.md](documents/ARCHITECTURE.md) (the card:
  [CARD_SPEC.md](documents/CARD_SPEC.md),
  [CARD_ARCHITECTURE.md](documents/CARD_ARCHITECTURE.md)) describe what the
  code does. A change of behavior updates them in the same pull request;
  list the rules it adds or changes in the description. How to write them:
  [SPEC_STANDARD.md](documents/SPEC_STANDARD.md) and
  [ARCHITECTURE_STANDARD.md](documents/ARCHITECTURE_STANDARD.md), also to
  give to your AI agent.
- **Tests.** Each rule of the spec has its tests: see
  [documents/TESTS.md](documents/TESTS.md) and
  [documents/CARD_TESTS.md](documents/CARD_TESTS.md). A change of behavior
  also updates the manual scenarios (`tests/integration/manual`,
  `tests/card/manual`).
- **Configuration.** From 1.0.0, a change of the configuration keeps the
  existing ones working: a migration of the config entries, the former YAML
  still accepted with a warning or a repair issue. When it cannot, it is a
  `breaking-change`, for the next major version.
- **Lint and format** as Home Assistant does: ruff for Python, ESLint and
  Prettier for the card.

The development environment, the tests, and the lint:
[dev/README.md](dev/README.md).

## Dependencies

Dependabot opens one grouped pull request per ecosystem each month (GitHub
Actions, pip, npm), labeled `tech` and `ignore-for-release`, with no issue
needed. The versions tied to Home Assistant are bumped by hand
([.github/dependabot.yml](.github/dependabot.yml)).

## Release

The maintainer releases: the version through a pull request, then a tag
`vX.Y.Z` on `main` ([dev/README.md, Release](dev/README.md#release)). Versions
follow [semantic versioning](https://semver.org/): a `breaking-change` makes a
major version.
