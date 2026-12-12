# Architecture standard

How to write the architecture documents. Written for contributors and for
the agents they use. What a pull request must deliver:
[CONTRIBUTING.md](../CONTRIBUTING.md#write-the-change).

The rules come from [ARCHITECTURE.md](ARCHITECTURE.md) and
[CARD_ARCHITECTURE.md](CARD_ARCHITECTURE.md), and so do the examples.

Items are named `Axx-yy`, by chapter, on two digits (`A03-02`: chapter 3,
item 2), so a review can point to them. The style rules of
the spec apply here too: [SPEC_STANDARD.md §5](SPEC_STANDARD.md#5-style)
and [§6](SPEC_STANDARD.md#6-diagrams-and-mock-ups).

## Table of contents

- [1. Scope](#1-scope)
- [2. Layout](#2-layout)
- [3. Decisions](#3-decisions)
- [4. Content](#4-content)
- [5. Template](#5-template)
- [6. Checklist](#6-checklist)

## 1. Scope

- **A01-01** The architecture says **where and how** the code carries out the
  spec: the components, their interfaces, what is reused, and why.
- **A01-02** It does not restate the behavior. It links to the spec:
  - a rule id points to the spec;
  - a section of the spec is written "§… of the spec", or "spec §…" where
    space is short. A column titled *Spec* points to the spec;
  - `§` alone points to the architecture itself.

  When they disagree, the spec wins and the architecture is fixed.
- **A01-03** It holds design decisions only. Before writing one, ask:
  1. Can a user observe it? → the spec. If the spec already covers it,
     link to it.
  2. Is it how a few lines of code do it? → a comment in the code.
  3. Otherwise, it shapes the code: it is a decision.

  > Rejected examples: "the bubbles stay readable under the row" is spec.
  > The wrap-and-clip CSS of the monitoring buttons is a code comment.

- **A01-04** One architecture per spec: `ARCHITECTURE.md` for `SPEC.md`,
  `CARD_ARCHITECTURE.md` for `CARD_SPEC.md`. Where two deliverables meet
  (the integration serves the card file), one document describes it and
  the other links to it.

## 2. Layout

- **A02-01** The document starts with, in this order:
  - the title: `# <Product> — Architecture`;
  - the status: `Status: **draft** (<date>)` or
    `Status: **agreed** (<date>, after <n> reviews)`, then in both cases
    `, built from <spec> (agreed <date>).`, where `<spec>` is the file of
    the spec it carries out ([A01-04](#1-scope));
  - the line `This architecture follows the [architecture
    standard](ARCHITECTURE_STANDARD.md).`;
  - one paragraph: what it covers;
  - the table of contents.

  The architecture repeats nothing of this standard.
- **A02-02** Sections, in this order. Drop those that do not apply.

  | Section | Content |
  |---|---|
  | 0. Terms | Table `Term \| Meaning \| More`. The terms taken from the spec first, with links. Then the terms of this document (core, port, adapter, view...). Each defined before its first use. |
  | 1. System context | A flowchart: the product, Home Assistant, the external systems, the user. One paragraph on the boundaries. |
  | 2. Principles | The decisions that shape everything. |
  | 3. Components | Each component: its role, its dependencies. A dependency diagram. The allowed directions. |
  | 4… Concerns | How the model of the spec runs in Home Assistant, the interfaces, the stored data, the lifecycle, the configuration, the Home Assistant integration points, the copied code, the build and the release. |
  | Source tree | The tree of packages and modules, one line each. |
  | Traceability | A table: spec section → components → modules ([A04-06](#4-content)). |
  | Retired decisions | The deleted decisions ([A03-06](#3-decisions)). Always last. |

## 3. Decisions

A decision is a choice that had alternatives, such as:

- a component boundary;
- an interface;
- the direction of a dependency;
- what is copied or used as is;
- how the runtime runs;
- where a stored format is defined;
- where a function of the spec lives.

Each decision follows these rules.

- **A03-01** A decision has this form:

  ```markdown
  - **ARCH-1**<a id="arch-1"></a> **Pure synchronous core.** The actors of
    the spec are plain Python: no `homeassistant` import, no `await`, no
    I/O.

    > **Why:** a step runs with no wait ([EXEC-1](SPEC.md#exec-1)). The
    > state machines can then be tested event by event.
  ```

- **A03-02** Each decision has a Why. The Why may cite the spec rules the
  decision serves.
- **A03-03** The document names each pattern it uses, such as ports and
  adapters or MVC, and says why it is chosen.
- **A03-04** A decision fits in a few sentences. A mechanism that needs more
  gets its own section, with a diagram, and the decision links to it.
- **A03-05** A new decision takes the next free number, in the section where
  it belongs. A number is never reused ([A03-06](#3-decisions)).
- **A03-06** A deleted decision goes to the last section,
  `Retired decisions`: a table `Decision | Replaced by | Date`. The
  decision keeps its anchor there, so an old link still leads to what
  replaced it. The next free number counts the retired decisions.
- **A03-07** Everything the code cites is a decision, with its id: the
  code never cites a section
  ([CONTRIBUTING.md](../CONTRIBUTING.md#write-the-change)). A section that
  describes a mechanism belongs to a decision that links to it
  ([A03-04](#3-decisions)), and the code cites that decision.

  > **Why:** the sections can then be reorganized. Their numbers change,
  > the ids never do.

## 4. Content

- **A04-01** Every element of the spec has a place in the code: each actor,
  function, event, data and timer. The document names them with the words
  of the spec.
- **A04-02** An interface is described in the words of the code that uses
  it: "send `set_hvac_mode` to my source entity", "start a timer", "save
  my data". Its implementation holds the details of Home Assistant, such as
  the service names, the units and the versions.
- **A04-03** For each stored data, the document says:
  - what is stored, and which component stores it;
  - when it is saved;
  - where its format is defined;
  - how an older format is read.
- **A04-04** When code of another project is copied and patched, the
  document says:
  - what is copied, and from which version;
  - where the copy lives;
  - how the copy is updated;
  - how it is patched.

  It also says when an element is copied and when it is used as is.

  > Example: the card copies the dial of the Home Assistant frontend
  > ([CARD_ARCHITECTURE.md §5](CARD_ARCHITECTURE.md#5-copied-code)).

- **A04-05** The document defines what a component is, in its terms. The
  source tree follows the components.
- **A04-06** When the code follows the sections of the spec, a traceability
  table maps each section to its components and modules. The source tree
  and the table stay up to date with the code.
- **A04-07** The stack (language, framework, build) is a decision.

## 5. Template

````markdown
# <Product> — Architecture

Status: **draft** (<YYYY-MM-DD>), built from `<spec>` (agreed
<YYYY-MM-DD>).

This architecture follows the
[architecture standard](ARCHITECTURE_STANDARD.md).

This document says how the code carries out the spec: <what it covers>.

## Table of contents

- [0. Terms](#0-terms)
- [1. System context](#1-system-context)
- [2. Principles](#2-principles)
- [3. Components](#3-components)
- [4. <Concern>](#4-concern)
- [5. Source tree](#5-source-tree)
- [6. Traceability](#6-traceability)
- [7. Retired decisions](#7-retired-decisions)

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

  > **Why:** <Reason.>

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

## 7. Retired decisions

| Decision | Replaced by | Date |
|---|---|---|
| **ARCH-4**<a id="arch-4"></a> | <What replaced it, with a link> | <YYYY-MM-DD> |
````

## 6. Checklist

Before showing an architecture edit:

- [ ] Each item is a decision with alternatives. No observable behavior,
      no code technique.
- [ ] Each decision has a Why.
- [ ] Everything the code cites is a decision with an id.
- [ ] Each pattern used is named, with its Why.
- [ ] No behavior restated: links to the spec.
- [ ] Each term is defined before its first use.
- [ ] Source tree and traceability table up to date.
- [ ] No number reused: a deleted decision is in *Retired decisions*.
- [ ] Short sentences, links, light diagrams.
