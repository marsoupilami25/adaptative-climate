# Architecture standard

How to write and maintain the architecture documents. Written for
contributors and for the agents they use. **The maintainer** has the
meaning of [SPEC_STANDARD.md](SPEC_STANDARD.md).

The rules come from [ARCHITECTURE.md](ARCHITECTURE.md) and
[CARD_ARCHITECTURE.md](CARD_ARCHITECTURE.md), and so do the examples.

Items are named `A-<n>`. The style rules of the spec apply here too:
[SPEC_STANDARD.md §5](SPEC_STANDARD.md#5-style) and
[§6](SPEC_STANDARD.md#6-diagrams-and-mock-ups).

## Table of contents

- [1. Scope](#1-scope)
- [2. Layout](#2-layout)
- [3. Decisions](#3-decisions)
- [4. Content](#4-content)
- [5. Patterns already chosen](#5-patterns-already-chosen)
- [6. Working with the maintainer](#6-working-with-the-maintainer)
- [7. Template](#7-template)
- [8. Checklist](#8-checklist)

## 1. Scope

- **A-1** The architecture says **where and how** the code carries out the
  spec: the components, their interfaces, what is reused, and why. It is
  written once the spec is agreed, before the code.
- **A-2** It does not restate the behavior. When it seems to disagree with
  the spec, the spec wins and the architecture is fixed.
- **A-3** It holds design decisions only. Before writing one, ask:
  1. Can a user observe it? → the spec. If the spec already covers it,
     link to it.
  2. Is it how a few lines of code do it? → a comment in the code.
  3. Otherwise, it shapes the code: it is a decision.

  > Rejected examples: "the bubbles stay readable under the row" is spec.
  > The wrap-and-clip CSS of the monitoring buttons is a code comment.

- **A-4** One architecture per spec: `ARCHITECTURE.md` for `SPEC.md`,
  `CARD_ARCHITECTURE.md` for `CARD_SPEC.md`. Where two deliverables meet
  (the integration serves the card file), one document describes it and
  the other links to it.

## 2. Layout

- **A-5** The document starts with, in this order:
  - the title: `# <Product> — Architecture`;
  - the status: `Status: **draft** (<date>), built from SPEC.md (agreed
    <date>).`;
  - one paragraph: what it covers, and that the spec wins;
  - the conventions: decisions named `ARCH-<n>` (or `<SCOPE>-ARCH-<n>`),
    `§` alone points to this document, rule ids point to the spec,
    diagrams are Mermaid;
  - the table of contents.
- **A-6** Sections, in this order. Drop those that do not apply.

  | Section | Content |
  |---|---|
  | 0. Terms | Table `Term \| Meaning \| More`. The terms taken from the spec first, with links. Then the terms of this document (core, port, adapter, view...). Each defined before its first use. |
  | 1. System context | A flowchart: the product, the platform, the external systems, the user. One paragraph on the boundaries. |
  | 2. Principles | The decisions that shape everything. |
  | 3. Components | Each component: its role, its dependencies. A dependency diagram. The allowed directions. |
  | 4… Concerns | How the model of the spec runs on the platform, the interfaces, persistence, lifecycle, configuration, platform integration points, copied code and its update, build and release. |
  | Source tree | The tree of packages and modules, one line each. |
  | Traceability | A table: spec section → components → modules. Always last. |

## 3. Decisions

- **A-7** A decision has this form:

  ```markdown
  - **ARCH-1**<a id="arch-1"></a> **Pure synchronous core.** The actors of
    the spec are plain Python: no `homeassistant` import, no `await`, no
    I/O.

    > **Why:** a step runs with no wait ([EXEC-1](SPEC.md#exec-1)). The
    > state machines can then be tested event by event.
  ```

  The older parts of `ARCHITECTURE.md` use an inline `*Why:*`. New text
  uses the block.
- **A-8** A decision is a choice that had alternatives: a component
  boundary, an interface, the direction of a dependency, what is copied or
  used as is, how the runtime runs, who owns a stored format, where a
  function of the spec lives.
- **A-9** Each decision has a Why. The Why cites the spec rules the
  decision serves, when there are some.
- **A-10** A decision fits in a few sentences. A mechanism that needs more
  gets its own section, with a diagram, and the decision links to it.
- **A-11** A new decision takes the next free number, in the section where
  it belongs. A number is never reused.

## 4. Content

- **A-12** Every element of the spec has a place in the code: each actor,
  function, event, data and timer. The document names them with the words
  of the spec.
- **A-13** An interface is described in the words of the code that
  uses it: "send
  `set_hvac_mode` to my source entity", "start a timer", "save my data".
  Platform details stay at the edge.
- **A-14** Persistence says what is stored, by whom, when it is saved, who
  owns the format and how it migrates.
- **A-15** Reused code says what is copied, from which version, where it
  lives, how it is updated and how it is changed. The criterion to copy
  or to use as is is written down.
- **A-16** The source tree follows the components. Unit tests follow the
  same tree.
- **A-17** The traceability table maps every spec section to its
  components and modules.
- **A-18** The stack (language, framework, build) is a decision. Take the
  latest major version of each tool, checked online, not remembered.

## 5. Patterns already chosen

Propose them first when they fit. They are not imposed.

- **A-19** **Pure core, ports and adapters.** The logic has no platform
  import, no wait, no I/O. It is tested with fake ports and a manual
  clock. Adapters turn the platform callbacks into the events of the spec.
- **A-20** **One stimulus at a time.** A stimulus is handled to the end
  before the next one. Outgoing calls are fire-and-forget: their error or
  effect comes back as a new stimulus.
- **A-21** **Timers decided in the core, waited by the platform.** The
  core starts and cancels. The platform calls back. The end of a timer is
  a stimulus.
- **A-22** **Platform entities are views.** They show the state of the
  core and forward the requests. Their state is written once per stimulus.
- **A-23** **Configuration frozen per load.** It is read and checked once,
  then given to the core as an immutable model. A change is a reload.
- **A-24** **UI as MVC.** The entity is the model. The card is the view and
  the controller. The card may base what it shows and does on the state
  and attributes of the entity. It never recomputes what the integration
  decides. When it needs an answer, the integration exposes it.

  > Rejected example: a card that chose by itself which target to select
  > according to the phase.

- **A-25** **Frontend: copy, not inheritance.** Elements of the platform
  frontend are not a public API: copy them, apart from our own code. Change
  a copy at the least intrusive level: from outside, then a subclass, then
  a small patch marked `// AC-PATCH: <reason>`.
- **A-26** **Structured sources and a build step.** No single hand-written
  bundle.

## 6. Working with the maintainer

- **A-27** The architecture is a step of the plan, after the spec step. At
  its end, stop. The maintainer validates and handles git.
- **A-28** Change the document only after an explicit OK. A code bug is
  fixed in the code without asking. When the code needs a decision the
  document lacks, stop and propose it, with its Why.
- **A-29** One question at a time, with a recommended answer and its reason
  in a few words ([S-54](SPEC_STANDARD.md#92-spec-in-a-plan)).
- **A-30** When a component or a module changes, the source tree and the
  traceability table change in the same edit.
- **A-31** A change of a stored format is designed in the spec first
  ([S-64](SPEC_STANDARD.md#94-compatibility)).

## 7. Template

````markdown
# <Product> — Architecture

Status: **draft** (<YYYY-MM-DD>), built from `SPEC.md` (agreed
<YYYY-MM-DD>).

This document says how the code carries out the spec. It does not restate
the behavior. When they seem to disagree, the spec wins and this document
is fixed.

Conventions:

- Design decisions are named `ARCH-<n>`. Each has a **Why** block.
- `§` alone points to this document. Rule ids point to the spec.
- Terms are defined in [§0](#0-terms). Other words have the meaning of the
  [glossary of the spec](SPEC.md#0-glossary).
- Short sentences. What is defined elsewhere is linked, not repeated.
- Diagrams are Mermaid.

## Table of contents

- [0. Terms](#0-terms)
- [1. System context](#1-system-context)
- [2. Principles](#2-principles)
- [3. Components](#3-components)
- [4. <Concern>](#4-concern)
- [5. Source tree](#5-source-tree)
- [6. Traceability](#6-traceability)

## 0. Terms

| Term | Meaning | More |
|---|---|---|
| **<Term>** | <One sentence.> | [ARCH-1](#arch-1) |

## 1. System context

```mermaid
flowchart LR
    U[User] --> P[Product]
    P --> X[External system]
```

<The boundaries, in one paragraph.>

## 2. Principles

- **ARCH-1**<a id="arch-1"></a> **<Name>.** <Decision.>

  > **Why:** <Reason, with spec rules.>

## 3. Components

## 5. Source tree

```text
<package>/
  core/        <role>
  adapters/    <role>
```

## 6. Traceability

| Spec | Components | Modules |
|---|---|---|
| [§1.2](SPEC.md#12-section) <Title> | `core/x` | `x.py` |
````

## 8. Checklist

Before showing an architecture edit:

- [ ] The maintainer gave an explicit OK for this edit.
- [ ] Each item is a decision with alternatives. No observable behavior,
      no code technique.
- [ ] Each decision has a Why that cites the spec rules it serves.
- [ ] No behavior restated: links to the spec.
- [ ] Each term is defined before its first use.
- [ ] Source tree and traceability table up to date.
- [ ] Short sentences, links, light diagrams.
