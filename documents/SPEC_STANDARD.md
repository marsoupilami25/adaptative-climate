# Specification standard

How to write the functional specification. Written for contributors and
for the agents they use. What a pull request must deliver:
[CONTRIBUTING.md](../CONTRIBUTING.md#write-the-change).

The rules come from [SPEC.md](SPEC.md) and [CARD_SPEC.md](CARD_SPEC.md),
and so do the examples. Take [CARD_SPEC.md](CARD_SPEC.md) as the model of
form: the older parts of `SPEC.md` predate the style rules
([§5](#5-style)).

Items are named `Sxx-yy`, by chapter, on two digits (`S03-09`: chapter 3,
item 9), so a review can point to them. The architecture
has its own standard: [ARCHITECTURE_STANDARD.md](ARCHITECTURE_STANDARD.md).

## Table of contents

- [1. Scope of a spec](#1-scope-of-a-spec)
- [2. Layout](#2-layout)
- [3. Rules](#3-rules)
- [4. Complex chapters](#4-complex-chapters)
- [5. Style](#5-style)
- [6. Diagrams and mock-ups](#6-diagrams-and-mock-ups)
- [7. Reactive systems](#7-reactive-systems)
- [8. Template](#8-template)
- [9. Checklist](#9-checklist)

## 1. Scope of a spec

- **S01-01** The spec says **what** the product does: what a user, a device or
  another system can observe.
- **S01-02** The spec stays high level. It holds no code organization
  (architecture), no code technique (code comment), no tool versions (dev
  docs).
- **S01-03** One spec per deliverable: `SPEC.md` for the integration,
  `CARD_SPEC.md` for the card. A spec never says what another deliverable
  does. It links to it.

  > Example: what a dashboard card sends is card behavior. It goes in
  > `CARD_SPEC.md`, never in `SPEC.md`.

## 2. Layout

- **S02-01** The document starts with, in this order:
  - the title: `# <Product> — Specification`;
  - the status: `Status: **draft** (<date>)` or
    `Status: **agreed** (<date>, after <n> reviews)`;
  - the line `This spec follows the [spec standard](SPEC_STANDARD.md).`;
  - the table of contents, with a link to every numbered heading.

  The spec repeats nothing of this standard.
- **S02-02** §0 is the glossary: a table `Term | Meaning`, grouped under bold
  titles when it is long. A second spec links to the glossary of the
  first and adds only its own terms.
- **S02-03** Headings are numbered (`#### 1.3.5 Settings management`), so
  their anchors stay stable. Order: overview, behavior (one section per
  actor or part), what the product exposes (entities, attributes, UI),
  configuration, errors and monitoring, examples, retired rules
  ([S03-10](#3-rules)).
- **S02-04** A section with no rule says so in its title:
  `## 5. Sequence examples (informative)`.
- **S02-05** The configuration gives each option its default, and the checks
  that tie it to other options (a gap that must stay above a hysteresis).

## 3. Rules

- **S03-01** A rule is what the product **must** do. Its form:

  ```markdown
  - **CARD-LOOK-2**<a id="card-look-2"></a> The device line keeps its height
    when it is empty. Another feature with nothing to show takes no space.

    > **Why:** the dial does not jump when a device starts or stops.
  ```

- **S03-02** The id is `<SCOPE>-<SECTION>-<n>` in upper case (`SRC-DATA-3`,
  `CARD-LOOK-2`). The anchor is the id in lower case. A number never
  changes, and is never reused ([S03-10](#3-rules)). A new rule takes the next free number of
  its prefix, so the numbers do not have to follow the order of the text.
  Two exceptions allow a renumbering:
  - the rules added since the spec was last agreed, until it is agreed
    again;
  - an exceptional case.
- **S03-03** One requirement per rule, in one or two short sentences. A short
  bold name at the start helps for key rules.
- **S03-04** The rationale goes apart, in a `> **Why:**` block under the rule.
  The rule is complete without it. No "because" inside the requirement.
  When the Why covers one part of the rule, its title says which:
  `> **Why kept at a restart:**`.
- **S03-05** Examples, lists of cases and tables may follow a rule. They
  illustrate it. They add no requirement.
- **S03-06** Example values are never 0, and not all 1 (gap 2, hysteresis
  0.5). Each parameter then shows in the result.
- **S03-07** What is not a rule has no number: the glossary, the notation,
  tables and diagrams with their legends, introductions that sum up a
  section with links, notes, examples, informative sections. A sequence
  example has an id of its own, which is not a rule
  ([S07-05](#7-reactive-systems)).
- **S03-08** A rule states a result that a test can check, from outside when
  possible.
- **S03-09** An undecided behavior is never written as a rule. It is an open
  point, tagged where its rule will be: `> **OPEN-<n>** — <question>`. The
  tag goes once the point is settled.
- **S03-10** A deleted rule goes to the last section,
  `Retired rules (informative)`: a table `Rule | Replaced by | Date`. The
  rule keeps its anchor there, so an old link still leads to what
  replaced it. The next free number of a prefix counts its retired
  rules.
- **S03-11** What the code and the tests cite has an id: a rule, or a
  sequence example ([S07-05](#7-reactive-systems)). They never cite a
  section ([CONTRIBUTING.md](../CONTRIBUTING.md#write-the-change)).

  > **Why:** the sections can then be reorganized. Their numbers change,
  > the ids never do.

## 4. Complex chapters

A chapter is complex when its behavior is a chain of decisions on several
notions, which the reader follows with an algorithm: the choice of a
phase, the rest of a device. Length alone does not make a chapter
complex. A chapter that groups its rules by event or by topic, under bold
sub-headings, is not complex.

- **S04-01** A complex chapter has three numbered parts, in this order:
  1. **Concepts**: the definitions (temperatures, thresholds, zones…) and
     a generic diagram;
  2. **Algorithm**, only when needed: the order of the decisions, in a
     flowchart or a state machine;
  3. **Details**: the rules, with their ids.
- **S04-02** The parts are numbered like headings and listed in the table of
  contents. Past heading level 6, a part is a bold line with its anchor:
  `**1.3.3.3.2.1 Concepts**<a id="133321-concepts"></a>`.
- **S04-03** A concept says what it is, then where it comes from, in short
  sentences. It links to the rule that details it.

  ```markdown
  - **Room temperatures** ([ENT-WANT-1](#ent-want-1)): the reference
    temperature at the entry, then the local high and low temperatures. A
    valid `temperature_sensor` gives all three. Without it, they come from
    the readings of the two phase sources.
  ```

- **S04-04** In *Details*, the rules follow the logical order: the
  definitions first, then the rules in the order of the algorithm.
- **S04-05** The concept diagram is generic: names (`t + gap`, `h + hyst`)
  instead of values, with a short legend. A concrete example with values
  ([S03-06](#3-rules)) comes apart, under it.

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

The usual fault: too many words. Check every edit against S05-01, S05-02
and S05-03 before showing it.

- **S05-01** **Simple.** Short sentences, plain words. No cascade of
  subordinate clauses. Inside a requirement, a parenthesis holds only a
  link, a name or a unit, never an explanation.
- **S05-02** **Lists as bullets.** When several things belong to one item,
  they go in bullets, nested when needed. Never a run-on list after a
  colon. Each sentence stays full: a subject, a verb, its complements.

  Bad:

  ```markdown
  - the timers and the limits; for the humidity: the humidity sensor, the
    limits, and the reference, resolved once.
  ```

  Good:

  ```markdown
  - the timers and the limits;
  - for the humidity:
    - the humidity sensor and the limits;
    - the reference, resolved once.
  ```

- **S05-03** **No redundancy.** A fact is written once. Elsewhere, a
  clickable link points to it: a rule (`[ENT-HA-3](#ent-ha-3)`), a section
  (`[§3.1.3](#313-temperature-readings)`), the glossary, another document
  (`[ENT-HA-3](SPEC.md#ent-ha-3)`). A rule already covered is not
  restated.
- **S05-04** One word per notion, with its glossary meaning. No synonym for
  variety. A new notion goes into the glossary first.
- **S05-05** A renamed notion is renamed everywhere in the same change: the
  glossary, the rules, the options, the attributes, the other documents.

  > Example: "cut" became "rest": `rest_hysteresis`, `outside_rest`, the
  > rest zone.

- **S05-06** A thing is named by what it does. No vague word with several
  meanings.

  > Example: "switch thresholds" (switch from what to what?) became "heat
  > and cool thresholds".

- **S05-07** Prose rules, never pseudo-code. A mechanism (queue, priority,
  retry) becomes numbered rules.
- **S05-08** Combinations go in a table (configuration → type → algorithm),
  not in a paragraph.
- **S05-09** A point is settled by correcting, completing or trimming the
  text. Never add a mechanism, or a new dimension of design, to fix
  wording.
- **S05-10** The spec is in English, like the code and the community files.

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

- **S06-01** Diagrams are Mermaid. A scale of values (zones, thresholds) is drawn in a `text`
  block ([S04-05](#4-complex-chapters)).
- **S06-02** Diagrams stay light. A label or a note is added when it is
  needed, and when it does not overload the diagram. A longer
  explanation goes in the text under the diagram.
- **S06-03** A transition reads `event [guard] / activity`. The events and
  the guards are defined in a list above the diagram, with links to their
  rules. When the states do different things, each state has its own
  section with its rules. When most rules apply to several states, the
  rules are grouped by topic.
- **S06-04** A UI mock-up is a wireframe in a `text` block, with numbered
  markers (①, ②) and a legend. It fixes where each part is and what it
  shows, not the drawing.

## 7. Reactive systems

For a product that reacts to events (an integration, a controller), use
this model:

- **S07-01** The behavior is described with the **actors**, the
  **events** `X=>Y_name` and the **data** `name@X` of the
  [glossary of SPEC.md](SPEC.md#0-glossary).
- **S07-02** A value obtained by a call is a request and an answer: two
  events, not data. Example: the forecast of a weather entity,
  `AC=>O_get_forecast` then `O=>AC_forecast(f)`.
- **S07-03** Per actor: its events, its state machine and its states
  ([S06-03](#6-diagrams-and-mock-ups)), then each function. Its stored
  data, with the restore and the update, has a section of its own.
- **S07-04** An algorithm that runs only in one state is a sub-machine of
  that state. Say when it starts and when it stops.
- **S07-05** Tricky cases (restart, takeover, race) get a sequence example in
  the informative section. The first paragraph of an example starts with
  its id, `SEQ-<n>`, and its anchor, as a rule does:
  `**SEQ-1**<a id="seq-1"></a> A source is off…`. The numbers follow
  [S03-02](#3-rules) and [S03-10](#3-rules), with *example* for *rule*.

## 8. Template

````markdown
# <Product> — Specification

Status: **draft** (<YYYY-MM-DD>).

This spec follows the [spec standard](SPEC_STANDARD.md).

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
- [7. Retired rules (informative)](#7-retired-rules-informative)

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

## 6. Examples (informative)

### 6.1 <Tricky case>

**SEQ-1**<a id="seq-1"></a> <The starting state, with example values.>

```mermaid
sequenceDiagram
    participant U as User
    participant A as <Actor>
    U-)A: <event>
```

## 7. Retired rules (informative)

| Rule | Replaced by | Date |
|---|---|---|
| **<SCOPE>-FUNC-3**<a id="scope-func-3"></a> | <What replaced it, with a link> | <YYYY-MM-DD> |
````

## 9. Checklist

Before showing a spec edit:

- [ ] Observable behavior only. No code, no pseudo-code, no other
      deliverable.
- [ ] Each rule holds one requirement, in short sentences.
- [ ] Things tied to one item are bullets, not a run-on list. Sentences
      are full.
- [ ] Nothing repeated: links instead. Each new term is in the glossary.
- [ ] No vague word. A renamed notion is renamed everywhere.
- [ ] Each Why is apart and not needed to understand its rule.
- [ ] A complex chapter has *Concepts*, *Algorithm* if needed, *Details*.
- [ ] Concept diagrams are generic, with a legend. Example values are
      neither 0 nor all 1.
- [ ] What the code and the tests cite has an id: rules, sequence
      examples.
- [ ] No number changed or reused: a deleted rule is in *Retired rules*.
      Anchors present, links and table of contents up to date.
- [ ] Undecided points are tagged `OPEN`, not written as rules.
