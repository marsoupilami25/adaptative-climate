# Specification standard

How to write and maintain the functional specification. Written for
contributors and for the agents they use.

**The maintainer** is the person who decides on the documents: the
maintainer of the project or, for the agent of a contributor, that
contributor.

The rules come from [SPEC.md](SPEC.md) and [CARD_SPEC.md](CARD_SPEC.md),
and so do the examples. Take [CARD_SPEC.md](CARD_SPEC.md) and
[SPEC §1.3.3](SPEC.md#133-mode-management) as models of form: the older
parts of `SPEC.md` predate the style rules ([§4](#4-style)).

Items are named `S-<n>` so the maintainer can point to them. The architecture
has its own standard: [ARCHITECTURE_STANDARD.md](ARCHITECTURE_STANDARD.md).

## Table of contents

- [1. Scope of a spec](#1-scope-of-a-spec)
- [2. Layout](#2-layout)
- [3. Rules](#3-rules)
- [4. Style](#4-style)
- [5. Diagrams and mock-ups](#5-diagrams-and-mock-ups)
- [6. Reactive systems](#6-reactive-systems)
- [7. Tests](#7-tests)
- [8. Working with the maintainer](#8-working-with-the-maintainer)
- [9. Template](#9-template)
- [10. Checklist](#10-checklist)

## 1. Scope of a spec

- **S-1** The spec says **what** the product does: what a user, a device or
  another system can observe. Code and tests are written from it.
- **S-2** The spec wins. When the code disagrees, fix the code. When the
  spec is unclear or contradicts itself, stop and ask the maintainer.
- **S-3** A change of behavior starts in the spec. Then come the
  architecture, the code, the tests, the manual scenarios and the user
  docs. Never take the existing code as the baseline.
- **S-4** The spec stays high level. It holds no code organization
  (architecture), no code technique (code comment), no tool versions (dev
  docs).
- **S-5** One spec per deliverable: `SPEC.md` for the integration,
  `CARD_SPEC.md` for the card. A spec never says what another deliverable
  does. It links to it.

  > Example: what a dashboard card sends is card behavior. It goes in
  > `CARD_SPEC.md`, never in `SPEC.md`.

- **S-6** Each spec has its architecture and its tests document next to
  it, in `documents/`: `SPEC.md`, `ARCHITECTURE.md`, `TESTS.md`.

## 2. Layout

- **S-7** The document starts with, in this order:
  - the title: `# <Product> — Specification`;
  - the status: `Status: **draft** (<date>)` or
    `Status: **agreed** (<date>, after <n> reviews)`;
  - the conventions: how rules are named, what a rule is, the glossary,
    the diagrams;
  - the table of contents, with a link to every numbered heading.
- **S-8** §0 is the glossary: a table `Term | Meaning`, grouped under bold
  titles when it is long. A second spec links to the glossary of the
  first and adds only its own terms.
- **S-9** Headings are numbered (`#### 1.3.5 Settings management`), so
  their anchors stay stable. Order: overview, behavior (one section per
  actor or part), what the product exposes (entities, attributes, UI),
  configuration, errors and monitoring, examples.
- **S-10** A section with no rule says so in its title:
  `## 5. Sequence examples (informative)`.

## 3. Rules

- **S-11** A rule is what the product **must** do. Its form:

  ```markdown
  - **ENT-CUT-4**<a id="ent-cut-4"></a> **No outside temperature.** While
    the outside temperature has no value, no source is cut. A cut source
    is turned back on.

    > **Why:** without a value, nothing shows that the source is useless.
    > Comfort comes first.
  ```

- **S-12** The id is `<SCOPE>-<SECTION>-<n>` in upper case (`SRC-DATA-3`,
  `CARD-LOOK-2`). The anchor is the id in lower case. Within a prefix,
  numbers go up in the order of the text. A renumbering updates every
  link and every test marker in the same change.
- **S-13** One requirement per rule, in one or two short sentences. A short
  bold name at the start helps for key rules.
- **S-14** The rationale goes apart, in a `> **Why:**` block under the rule.
  The rule is complete without it. No "because" inside the requirement.
- **S-15** Examples, lists of cases and tables may follow a rule. They
  illustrate it. They add no requirement.
- **S-16** What is not a rule has no number: the glossary, the notation,
  tables and diagrams with their legends, introductions that sum up a
  section with links, notes, examples, informative sections.
- **S-17** Each rule can be checked from outside. Otherwise it is listed as
  not observable ([S-36](#7-tests)).
- **S-18** An undecided behavior is never written as a rule. It is an open
  point ([S-46](#82-spec-in-a-plan)).

## 4. Style

The usual fault: too many words. Check every edit against S-19 and
S-20 before showing it.

- **S-19** **Simple.** Short sentences, plain words. No cascade of
  subordinate clauses. No explanatory parentheses inside a requirement.
- **S-20** **No redundancy.** A fact is written once. Elsewhere, a
  clickable link points to it: a rule (`[ENT-HA-3](#ent-ha-3)`), a section
  (`[§3.1.3](#313-temperature-readings)`), the glossary, another document
  (`[ENT-HA-3](SPEC.md#ent-ha-3)`). A rule already covered is not
  restated.
- **S-21** One word per notion, with its glossary meaning. No synonym for
  variety. A new notion goes into the glossary first.
- **S-22** Prose rules, never pseudo-code. A mechanism (queue, priority,
  retry) becomes numbered rules.
- **S-23** Combinations go in a table (configuration → type → algorithm),
  not in a paragraph.
- **S-24** A point is settled by correcting, completing or trimming the
  text. Never add a mechanism, or a new dimension of design, to fix
  wording.
- **S-25** The spec is in English, like the code and the community files.

Bad:

> When the user changes the target directly on the active source (for
> instance with the remote of the device, which counts as a takeover), the
> entity adopts the new value even if it is outside of its own limits,
> because the source is the master, and it must not send back a clamped
> value since that would undo the choice of the user.

Good:

```markdown
- **ENT-TGT-n**<a id="ent-tgt-n"></a> A target set on the active source is
  kept as is, even outside `min_temp` and `max_temp`. The entity sends
  nothing back.

  > **Why:** the user took over on the device on purpose.
```

## 5. Diagrams and mock-ups

- **S-26** Diagrams are Mermaid: `stateDiagram-v2` for a state machine,
  `sequenceDiagram` for an example, `flowchart` for a context.
- **S-27** Diagrams stay light: no extra labels or notes. A subtlety (an
  order, a delay) is explained in the text under the diagram.
- **S-28** A transition reads `event [guard] / activity`. The events and
  the guards are defined in a list above the diagram, with links to their
  rules. Each state has its own section with its rules.
- **S-29** A UI mock-up is a wireframe in a `text` block, with numbered
  markers (①, ②) and a legend. It fixes where each part is and what it
  shows, not the drawing.

## 6. Reactive systems

For a product that reacts to events (an integration, a controller), use
this model:

- **S-30** Name the **actors** (each handles its own events), the
  **events** `X=>Y_name` (always asynchronous), the **data** `name@X`
  (read-only: reading sends nothing). The end of a timer is an event.
- **S-31** Per actor: its events, its stored data (restore, update), its
  state machine, one section per state, then each function.
- **S-32** The execution model is stated once (a stimulus is handled to
  the end before the next one, order of the queues). Other rules link to
  it.
- **S-33** An algorithm that runs only in one state is a sub-machine of
  that state. Say when it starts and when it stops.
- **S-34** Tricky cases (restart, takeover, race) get a sequence example in
  the informative section.

## 7. Tests

- **S-35** Spec tests are black box. They act and observe as the outside
  world does. Each carries the rules it checks
  (`@pytest.mark.spec("SRC-STATE-3")`). Their modules follow the sections
  of the spec.
- **S-36** A coverage check fails when a rule has no test. The rules no
  test can observe are listed in `not_observable.md`, with the unit tests
  that cover them.
- **S-37** A new rule comes with its spec test. A changed rule updates its
  tests and its manual scenarios.
- **S-38** A failing spec test is never changed to fit the code.
- **S-39** Manual scenarios cite the rules they show.

## 8. Working with the maintainer

### 8.1 Decisions

- **S-40** The spec belongs to the maintainer. Change it only after an explicit
  OK ("OK", "applique", "on passe à…"). A proposal or a list of principles
  from the maintainer asks for an opinion: agree or state reservations, do not
  apply.
- **S-41** A code bug found by a test is fixed in the code, then reported.
  A change of the spec or the architecture is asked first.
- **S-42** In a design talk, answer only the question asked, then stop. No
  unasked effects, edge cases or next questions.

### 8.2 Spec in a plan

- **S-43** The dialogue that writes the spec is a step of the plan. While
  writing the plan, explore only what frames the work. List the open
  questions with the rules they touch. Ask none.
- **S-44** The first question of that step: **one shot** (dialogue, then
  write) or **by step** (edit the spec at each decision).
- **S-45** One question at a time. Each comes with a recommended answer and
  its reason in a few words.
- **S-46** By step: the integration spec first, then the card spec. An open
  point is tagged where its rule will be, `> **OPEN-<n>** — <question>`,
  and the tag is removed once settled.
- **S-47** A new document or a new form: write one sample section, let the
  maintainer validate the form, then write the rest.
- **S-48** At the end of the step, stop. Summarize the changes (files,
  rules added or changed), then wait. The maintainer validates and handles git.

### 8.3 Reviews

- **S-49** A full review goes in `documents/reviews/SPEC_REVIEW.md`, in
  French. Parts by kind: contradictions, holes, level of detail,
  references and terms, minor. Each point gives the finding, its
  consequence and the question. It takes no decision.
- **S-50** Each point has a status: ✅ treated, ⏳ open, ❌ dropped. A count
  table sits at the top. The status is updated in the same turn as the
  spec edit.
- **S-51** Before a new review, the current file is renamed
  `SPEC_REVIEW_<n>.md`. Point numbers restart: say "review 2, A1".
- **S-52** Once a review is closed, the status line of the spec says
  so: `agreed (<date>, after <n> reviews)`.

### 8.4 Compatibility

- **S-53** After the first public release, a change of the configuration
  or of a stored format either keeps old setups working (a migration,
  specified) or is flagged as a breaking change for the next major. The
  plan says which.

## 9. Template

````markdown
# <Product> — Specification

Status: **draft** (<YYYY-MM-DD>).

Conventions:

- Rules are named `<SCOPE>-<SECTION>-<n>`. A rule is what <product>
  **must** do. Within a prefix, the numbers go up in the order of the text.
- A rule states one requirement in one or two sentences. Its rationale,
  when useful, follows in a **Why** block. The rule is complete without it.
- What is not a rule has no number: the glossary, the notation, tables and
  diagrams with their legends, introductions, notes, examples, informative
  sections.
- Words have the meaning of the glossary ([§0](#0-glossary)), one word per
  notion.
- What is defined elsewhere is not repeated: a link points to it.
- Diagrams are Mermaid.

## Table of contents

- [0. Glossary](#0-glossary)
- [1. Overview](#1-overview)
- [2. <Actor> behavior](#2-actor-behavior)
  - [2.1 Events](#21-events)
  - [2.2 Stored data](#22-stored-data)
  - [2.3 State machine](#23-state-machine)
- [3. Entities and attributes](#3-entities-and-attributes)
- [4. Configuration](#4-configuration)
- [5. Errors and monitoring](#5-errors-and-monitoring)
- [6. Examples (informative)](#6-examples-informative)

## 0. Glossary

| Term | Meaning |
|---|---|
| **<Term>** | <One sentence> ([§1](#1-overview)). |

## 1. Overview

<What the product is, its actors, a context diagram. No rule.>

## 2. <Actor> behavior

### 2.1 Events

| Event | From | Meaning |
|---|---|---|

### 2.3 State machine

<Events and guards, with links. Then the diagram.>

```mermaid
stateDiagram-v2
    [*] --> OFF
    OFF --> ON : X=>Y_on [guard] / activity
```

- **<SCOPE>-STATE-1**<a id="scope-state-1"></a> <Requirement.>

  > **Why:** <Rationale.>
````

## 10. Checklist

Before showing a spec edit:

- [ ] The maintainer gave an explicit OK for this edit ([S-40](#81-decisions)).
- [ ] Observable behavior only. No code, no pseudo-code, no other
      deliverable.
- [ ] Each rule holds one requirement, in short sentences.
- [ ] Nothing repeated: links instead. Each new term is in the glossary.
- [ ] Each Why is apart and not needed to understand its rule.
- [ ] Numbering in text order, anchors present, links and table of
      contents up to date.
- [ ] Undecided points are tagged `OPEN`, not written as rules.
- [ ] The summary names the spec tests and manual scenarios to update.
