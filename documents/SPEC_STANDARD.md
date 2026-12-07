# Specification standard

How to write and maintain the functional specification. Written for
contributors and for the agents they use.

**The maintainer** is the person who decides on the documents: the
maintainer of the project or, for the agent of a contributor, that
contributor.

The rules come from [SPEC.md](SPEC.md) and [CARD_SPEC.md](CARD_SPEC.md),
and so do the examples. Take [CARD_SPEC.md](CARD_SPEC.md) as the model of
form: the older parts of `SPEC.md` predate the style rules
([§5](#5-style)).

Items are named `S-<n>` so the maintainer can point to them. The architecture
has its own standard: [ARCHITECTURE_STANDARD.md](ARCHITECTURE_STANDARD.md).

## Table of contents

- [1. Scope of a spec](#1-scope-of-a-spec)
- [2. Layout](#2-layout)
- [3. Rules](#3-rules)
- [4. Complex chapters](#4-complex-chapters)
- [5. Style](#5-style)
- [6. Diagrams and mock-ups](#6-diagrams-and-mock-ups)
- [7. Reactive systems](#7-reactive-systems)
- [8. Tests](#8-tests)
- [9. Working with the maintainer](#9-working-with-the-maintainer)
- [10. Template](#10-template)
- [11. Checklist](#11-checklist)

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
- **S-11** The configuration gives each option its default, and the checks
  that tie it to other options (a gap that must stay above a hysteresis).

## 3. Rules

- **S-12** A rule is what the product **must** do. Its form:

  ```markdown
  - **CARD-LOOK-2**<a id="card-look-2"></a> The device line keeps its height
    when it is empty. Another feature with nothing to show takes no space.

    > **Why:** the dial does not jump when a device starts or stops.
  ```

- **S-13** The id is `<SCOPE>-<SECTION>-<n>` in upper case (`SRC-DATA-3`,
  `CARD-LOOK-2`). The anchor is the id in lower case. Within a prefix,
  numbers go up in the order of the text. A renumbering updates every
  link of the documents in the same change. The code comments and the
  test markers that cite the rule follow with the code; the plan says so.
- **S-14** One requirement per rule, in one or two short sentences. A short
  bold name at the start helps for key rules.
- **S-15** The rationale goes apart, in a `> **Why:**` block under the rule.
  The rule is complete without it. No "because" inside the requirement.
- **S-16** Examples, lists of cases and tables may follow a rule. They
  illustrate it. They add no requirement.
- **S-17** Example values are never 0, and not all 1 (gap 2, hysteresis
  0.5). Each parameter then shows in the result.
- **S-18** What is not a rule has no number: the glossary, the notation,
  tables and diagrams with their legends, introductions that sum up a
  section with links, notes, examples, informative sections.
- **S-19** Each rule can be checked from outside. Otherwise it is listed as
  not observable ([S-45](#8-tests)).
- **S-20** An undecided behavior is never written as a rule. It is an open
  point ([S-55](#92-spec-in-a-plan)).

## 4. Complex chapters

A chapter with several notions and decisions: the choice of a phase, the
rest of a device.

- **S-21** A complex chapter has three numbered parts, in this order:
  1. **Concepts**: the definitions (temperatures, thresholds, zones…) and
     a generic diagram;
  2. **Algorithm**, only when needed: the order of the decisions, in a
     flowchart or a state machine;
  3. **Details**: the rules, with their ids. The title is *Details*, not
     *Requirements*.
- **S-22** The parts are numbered like headings and listed in the table of
  contents. Past heading level 6, a part is a bold line with its anchor:
  `**1.3.3.3.2.1 Concepts**<a id="133321-concepts"></a>`.
- **S-23** A concept says what it is, then where it comes from, in short
  sentences. It links to the rule that details it.

  ```markdown
  - **Room temperatures** ([ENT-WANT-1](#ent-want-1)): the reference
    temperature at the entry, then the local high and low temperatures. A
    valid `temperature_sensor` gives all three. Without it, they come from
    the readings of the two phase sources.
  ```

- **S-24** In *Details*, the rules follow the logical order: the
  definitions first, then the rules in the order of the algorithm.
- **S-25** The concept diagram is generic: names (`t + gap`, `h + hyst`)
  instead of values, with a short legend. A concrete example with values
  ([S-17](#3-rules)) comes apart, under it.

  ````markdown
  ```text
  Outside temperature
                     t + gap − hyst       t + gap
    ────────────────────────┼────────────────┼──────────────────▶
               RUN          │      kept      │      in zone
                                             └─── rest zone ────▶
  ```

  - `t`: the target;
  - `gap`: `outside_gap`; `hyst`: `rest_hysteresis`.

  Example, target 20, `outside_gap` 3 and `rest_hysteresis` 0.5:

  ```text
  Outside temperature
                           22.5               23
    ────────────────────────┼────────────────┼──────────────────▶
               RUN          │      kept      │      in zone
                                             └─── rest zone ────▶
  ```
  ````

## 5. Style

The usual fault: too many words. Check every edit against S-26 and
S-27 before showing it.

- **S-26** **Simple.** Short sentences, plain words. No cascade of
  subordinate clauses. No explanatory parentheses inside a requirement.
- **S-27** **No redundancy.** A fact is written once. Elsewhere, a
  clickable link points to it: a rule (`[ENT-HA-3](#ent-ha-3)`), a section
  (`[§3.1.3](#313-temperature-readings)`), the glossary, another document
  (`[ENT-HA-3](SPEC.md#ent-ha-3)`). A rule already covered is not
  restated.
- **S-28** One word per notion, with its glossary meaning. No synonym for
  variety. A new notion goes into the glossary first.
- **S-29** A renamed notion is renamed everywhere in the same change: the
  glossary, the rules, the options, the attributes, the other documents.

  > Example: "cut" became "rest": `rest_hysteresis`, `outside_rest`, the
  > rest zone.

- **S-30** A thing is named by what it does. No vague word with several
  meanings.

  > Example: "switch thresholds" (switch from what to what?) became "heat
  > and cool thresholds".

- **S-31** Prose rules, never pseudo-code. A mechanism (queue, priority,
  retry) becomes numbered rules.
- **S-32** Combinations go in a table (configuration → type → algorithm),
  not in a paragraph.
- **S-33** A point is settled by correcting, completing or trimming the
  text. Never add a mechanism, or a new dimension of design, to fix
  wording.
- **S-34** The spec is in English, like the code and the community files.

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

## 6. Diagrams and mock-ups

- **S-35** Diagrams are Mermaid: `stateDiagram-v2` for a state machine,
  `sequenceDiagram` for an example, `flowchart` for a context or an
  algorithm. A scale of values (zones, thresholds) is drawn in a `text`
  block ([S-25](#4-complex-chapters)).
- **S-36** Diagrams stay light: no extra labels or notes. A subtlety (an
  order, a delay) is explained in the text under the diagram.
- **S-37** A transition reads `event [guard] / activity`. The events and
  the guards are defined in a list above the diagram, with links to their
  rules. Each state has its own section with its rules.
- **S-38** A UI mock-up is a wireframe in a `text` block, with numbered
  markers (①, ②) and a legend. It fixes where each part is and what it
  shows, not the drawing.

## 7. Reactive systems

For a product that reacts to events (an integration, a controller), use
this model:

- **S-39** Name the **actors** (each handles its own events), the
  **events** `X=>Y_name` (always asynchronous), the **data** `name@X`
  (read-only: reading sends nothing). The end of a timer is an event.
- **S-40** Per actor: its events, its stored data (restore, update), its
  state machine, one section per state, then each function.
- **S-41** The execution model is stated once (a stimulus is handled to
  the end before the next one, order of the queues). Other rules link to
  it.
- **S-42** An algorithm that runs only in one state is a sub-machine of
  that state. Say when it starts and when it stops.
- **S-43** Tricky cases (restart, takeover, race) get a sequence example in
  the informative section.

## 8. Tests

- **S-44** Spec tests are black box. They act and observe as the outside
  world does. Each carries the rules it checks
  (`@pytest.mark.spec("SRC-STATE-3")`). Their modules follow the sections
  of the spec.
- **S-45** A coverage check fails when a rule has no test. The rules no
  test can observe are listed in `not_observable.md`, with the unit tests
  that cover them.
- **S-46** A new rule comes with its spec test. A changed rule updates its
  tests and its manual scenarios.
- **S-47** A failing spec test is never changed to fit the code.
- **S-48** Manual scenarios cite the rules they show.

## 9. Working with the maintainer

### 9.1 Decisions

- **S-49** The spec belongs to the maintainer. Change it only after an explicit
  OK ("OK", "applique", "on passe à…"). A proposal or a list of principles
  from the maintainer asks for an opinion: agree or state reservations, do not
  apply.
- **S-50** A code bug found by a test is fixed in the code, then reported.
  A change of the spec or the architecture is asked first.
- **S-51** In a design talk, answer only the question asked, then stop. No
  unasked effects, edge cases or next questions.

### 9.2 Spec in a plan

- **S-52** The dialogue that writes the spec is a step of the plan. While
  writing the plan, explore only what frames the work. List the open
  questions with the rules they touch. Ask none.
- **S-53** The first question of that step: **one shot** (dialogue, then
  write) or **by step** (edit the spec at each decision).
- **S-54** One question at a time. Each comes with a recommended answer and
  its reason in a few words.
- **S-55** By step: the integration spec first, then the card spec. An open
  point is tagged where its rule will be, `> **OPEN-<n>** — <question>`,
  and the tag is removed once settled.
- **S-56** A new document or a new form: write one sample section, let the
  maintainer validate the form, then write the rest.
- **S-57** A question outside the scope of the issue becomes a new issue:
  draft it, the maintainer creates it.
- **S-58** Before closing the step, check each question of the plan: it is
  settled, tagged `OPEN`, or moved to an issue.
- **S-59** At the end of the step, stop. Summarize the changes (files,
  rules added or changed), then wait. The maintainer validates and handles git.

### 9.3 Reviews

- **S-60** A full review goes in `documents/reviews/SPEC_REVIEW.md`, in
  French. Parts by kind: contradictions, holes, level of detail,
  references and terms, minor. Each point gives the finding, its
  consequence and the question. It takes no decision.
- **S-61** Each point has a status: ✅ treated, ⏳ open, ❌ dropped. A count
  table sits at the top. The status is updated in the same turn as the
  spec edit.
- **S-62** Before a new review, the current file is renamed
  `SPEC_REVIEW_<n>.md`. Point numbers restart: say "review 2, A1".
- **S-63** Once a review is closed, the status line of the spec says
  so: `agreed (<date>, after <n> reviews)`.

### 9.4 Compatibility

- **S-64** After the first public release, a change of the configuration
  or of a stored format either keeps old setups working (a migration,
  specified) or is flagged as a breaking change for the next major. The
  plan says which.

## 10. Template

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
- Diagrams are Mermaid. Scales of values are drawn in text.

## Table of contents

- [0. Glossary](#0-glossary)
- [1. Overview](#1-overview)
- [2. <Actor> behavior](#2-actor-behavior)
  - [2.1 Events](#21-events)
  - [2.2 Stored data](#22-stored-data)
  - [2.3 State machine](#23-state-machine)
  - [2.4 <Function>](#24-function)
    - [2.4.1 Concepts](#241-concepts)
    - [2.4.2 Algorithm](#242-algorithm)
    - [2.4.3 Details](#243-details)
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

### 2.4 <Function>

#### 2.4.1 Concepts

- **<Concept>** ([<SCOPE>-FUNC-1](#scope-func-1)): <what it is>. <Where it
  comes from.>

```text
<the scale, with names instead of values>
```

- `<name>`: <its meaning>.

Example, <option> 2 and <option> 0.5:

```text
<the same scale, with values>
```

#### 2.4.2 Algorithm

<The order of the decisions, with links to the rules.>

```mermaid
flowchart TD
    Q{"<question>?<br/>(SCOPE-FUNC-2)"} -- yes --> A[<answer>]
    Q -- no --> B[<other answer>]
```

#### 2.4.3 Details

- **<SCOPE>-FUNC-1**<a id="scope-func-1"></a> **<Concept>.** <Requirement.>
````

## 11. Checklist

Before showing a spec edit:

- [ ] The maintainer gave an explicit OK for this edit ([S-49](#91-decisions)).
- [ ] Observable behavior only. No code, no pseudo-code, no other
      deliverable.
- [ ] Each rule holds one requirement, in short sentences.
- [ ] Nothing repeated: links instead. Each new term is in the glossary.
- [ ] No vague word. A renamed notion is renamed everywhere.
- [ ] Each Why is apart and not needed to understand its rule.
- [ ] A complex chapter has *Concepts*, *Algorithm* if needed, *Details*.
- [ ] Concept diagrams are generic, with a legend. Example values are
      neither 0 nor all 1.
- [ ] Numbering in text order, anchors present, links and table of
      contents up to date.
- [ ] Undecided points are tagged `OPEN`, not written as rules.
- [ ] The summary names the spec tests and manual scenarios to update.

At the end of a spec step, also:

- [ ] Each question of the plan is settled, tagged `OPEN`, or moved to an
      issue.
