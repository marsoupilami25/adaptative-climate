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

## Project map

The repository holds two products: the integration and its dashboard card.
Each has its own spec, architecture and tests.

- **`custom_components/adaptative_climate/`**: the integration, as Home
  Assistant installs it. Its layout:
  [ARCHITECTURE.md §12](documents/ARCHITECTURE.md#12-source-tree).
- **`frontend/`**: the source of the card. Its build goes to
  `custom_components/adaptative_climate/frontend/`, not in git. Its layout:
  [CARD_ARCHITECTURE.md §8](documents/CARD_ARCHITECTURE.md#8-source-tree).
- **`documents/`**: what each product does and how it is made.
  - [SPEC.md](documents/SPEC.md), [ARCHITECTURE.md](documents/ARCHITECTURE.md)
    and [TESTS.md](documents/TESTS.md) describe the integration.
  - [CARD_SPEC.md](documents/CARD_SPEC.md),
    [CARD_ARCHITECTURE.md](documents/CARD_ARCHITECTURE.md) and
    [CARD_TESTS.md](documents/CARD_TESTS.md) describe the card.
  - [SPEC_STANDARD.md](documents/SPEC_STANDARD.md) and
    [ARCHITECTURE_STANDARD.md](documents/ARCHITECTURE_STANDARD.md) say how to
    write them.
  - `reviews/` keeps the reviews of the specs and of the architectures.
    `SPEC_REVIEW.md` and `ARCHITECTURE_REVIEW.md` are the open ones, if
    any. A closed review is archived with its number, as
    `SPEC_REVIEW_<n>.md` or `ARCHITECTURE_REVIEW_<n>.md`.
- **`tests/integration/`**: the tests of the integration.
  - [README.md](tests/integration/README.md) says how to run them.
  - [compat/README.md](tests/integration/compat/README.md) describes the
    compatibility tests, on the minimum Home Assistant.
  - [manual/README.md](tests/integration/manual/README.md) describes the
    manual tests and their Home Assistant configuration.
  - [spec/not_observable.md](tests/integration/spec/not_observable.md) lists
    the rules the spec tests cannot observe.
- **`tests/card/`**: the tests of the card.
  - [README.md](tests/card/README.md) says how to run them, the manual tests
    included.
  - [not_observable.md](tests/card/not_observable.md) lists the rules no test
    can observe.
- **`dev/`**: [README.md](dev/README.md) is the development guide: the tools,
  the dev environment, the build of the card, the lint, the release. `brand/`
  holds the script that makes the icon.
- **`.github/`**: the CI workflows, the forms of issues, the
  [template of pull requests](.github/pull_request_template.md),
  [the labels](.github/labels.yml) and
  [Dependabot](.github/dependabot.yml).
- **The root**:
  - [README.md](README.md) is the user guide.
  - [SECURITY.md](SECURITY.md) says how to report a vulnerability.
  - `hacs.json` sets the install by HACS.
  - `pyproject.toml` sets pytest, coverage and ruff.
  - `requirements_test.txt` lists the Python packages of the tests.

## Write the change

Work the way you like. The pull request is reviewed against what follows.

- **The spec comes first.** [documents/SPEC.md](documents/SPEC.md) and
  [documents/ARCHITECTURE.md](documents/ARCHITECTURE.md) (the card:
  [CARD_SPEC.md](documents/CARD_SPEC.md),
  [CARD_ARCHITECTURE.md](documents/CARD_ARCHITECTURE.md)) describe what the
  code does.
  - A change of behavior updates them, and the README, in the same pull
    request. List the rules it adds or changes in its description.
  - The code and the architecture agree with the spec. When the spec is
    unclear or contradicts itself, ask in the issue.
  - How to write them: [SPEC_STANDARD.md](documents/SPEC_STANDARD.md) and
    [ARCHITECTURE_STANDARD.md](documents/ARCHITECTURE_STANDARD.md), also to
    give to your AI agent.
- **Tests.** Each rule of the spec has its tests: see
  [documents/TESTS.md](documents/TESTS.md) and
  [documents/CARD_TESTS.md](documents/CARD_TESTS.md).
  - A new rule comes with its spec test. A changed rule updates its tests
    and its manual scenarios (`tests/integration/manual`,
    `tests/card/manual`).
  - A renumbered rule is renumbered everywhere it is cited, in the code
    comments, the test markers and the manual scenarios.
- **Cite ids, not sections.** The code, the tests and the scripts cite a
  rule or a decision by its id, an option or a term by its name. They never
  cite a section number, nor take one in a file name. A section number
  changes when a document is reorganized; an id never changes.
- **Configuration and stored data.** From 1.0.0, a change of the
  configuration or of a stored format keeps the existing setups working:
  - a migration of the config entries and of the stored data, described in
    the spec;
  - the former YAML still accepted, with a warning or a repair issue.

  When it cannot, it is a `breaking-change`, for the next major version.
  Say which in the issue.
- **Lint and format** as Home Assistant does: ruff for Python, ESLint and
  Prettier for the card.

The development environment, the tests, and the lint:
[dev/README.md](dev/README.md).

## Dependencies

Dependabot opens one grouped pull request per ecosystem each month (GitHub
Actions, pip, npm), labeled `tech` and `ignore-for-release`, with no issue
needed. The versions tied to Home Assistant are bumped by hand
([.github/dependabot.yml](.github/dependabot.yml)).

A new tool, dependency or GitHub action uses its latest major version.

## Release

The maintainer releases: the version through a pull request, then a tag
`vX.Y.Z` on `main` ([dev/README.md, Release](dev/README.md#release)). Versions
follow [semantic versioning](https://semver.org/): a `breaking-change` makes a
major version.
