# Adaptative Climate — Architecture

Status: **draft** (2026-12-09), built from `SPEC.md` (agreed 2026-12-12).

This architecture follows the
[architecture standard](ARCHITECTURE_STANDARD.md).

This document says how the code carries out the spec: the components, how
the execution model of the spec runs inside Home Assistant, where each
function of the spec lives, and how the Python package is split.

## Table of contents

- [0. Terms](#0-terms)
- [1. System context](#1-system-context)
- [2. Principles](#2-principles)
- [3. Components](#3-components)
- [4. Inside the actors](#4-inside-the-actors)
  - [4.1 Source](#41-source)
  - [4.2 AC entity](#42-ac-entity)
  - [4.3 Monitoring](#43-monitoring)
- [5. Runtime: one stimulus](#5-runtime-one-stimulus)
- [6. Ports and adapters](#6-ports-and-adapters)
- [7. Persistence](#7-persistence)
- [8. Entry lifecycle](#8-entry-lifecycle)
- [9. Configuration](#9-configuration)
- [10. Home Assistant integration points](#10-home-assistant-integration-points)
- [11. Card and release](#11-card-and-release)
- [12. Source tree](#12-source-tree)
- [13. Traceability](#13-traceability)

## 0. Terms

The first group comes from the [glossary of the spec](SPEC.md#0-glossary).
The second is proper to this document. Events and data are named as in
the spec (`S=>AC_on(m)`, `state@S`). "§... of the spec" (or "spec §..."
where space is short) and the columns titled "Spec" point to the spec.

**Execution (from the spec)**

| Term | Meaning | More |
|---|---|---|
| **Event** | A message `X=>Y_name` sent by `X` to `Y`, which triggers something in `Y`. Always asynchronous: the sender never waits ([EVT-1](SPEC.md#evt-1)). The end of a timer is an event too. | [§1.1.2](SPEC.md#112-events-and-data) of the spec, [§5](#5-runtime-one-stimulus) |
| **Data** | A value `name@X` that `X` makes readable (`state@S`). Read when needed: reading sends no event ([EVT-3](SPEC.md#evt-3)). | [ARCH-6](#arch-6) |
| **Actor** | What handles its own events, one step at a time, with its own queues: the AC entity, each source, the monitoring ([EXEC-1](SPEC.md#exec-1)). | [§4](#4-inside-the-actors) |
| **Function** | A part of an actor, with its own state machine: `Sdsm`, `Sstm`, `Smrc`, `Ssrm` in a source; `ACstm`, `ACmom`, `ACcam`, `ACsem` in the entity. The monitoring has none. | [§4](#4-inside-the-actors) |
| **State machine** | States and transitions, as drawn in the spec (`event [guard] / activity`): one per function; in the monitoring, one per problem. | [§4](#4-inside-the-actors) |
| **Queue** | First in, first out. Each actor has an **external queue** (events from outside it); the entity and each source also have an **internal queue** (events between their functions). | [§4](#4-inside-the-actors), [§5](#5-runtime-one-stimulus) |
| **Stimulus** | What comes from outside the entry: its start, its unload, a state change of an entity it watches, a service call on the AC entity, the end of a timer. Handled to the end before the next one ([EXEC-3](SPEC.md#exec-3)). | [ARCH-3](#arch-3), [§5](#5-runtime-one-stimulus) |
| **Step** | One actor handles one event of its external queue, then empties its internal queue ([EXEC-1](SPEC.md#exec-1)). | [§4.1](#41-source), [§5](#5-runtime-one-stimulus) |

**Code (this document)**

| Term | Meaning | More |
|---|---|---|
| **Core** | The code that carries out the actors of the spec, pure Python (package `core`). | [ARCH-1](#arch-1), [§3](#3-components) |
| **Runtime** | The part of the core that runs one entry: the stimulus queue, the queues of the actors, the steps. One per entry. | [ARCH-3](#arch-3), [§5](#5-runtime-one-stimulus) |
| **Stimulus queue** | The queue of the stimuli of an entry, separate from the queues of the actors. | [ARCH-3](#arch-3) |
| **Hook** | What the runtime calls when both queues of an actor are empty, at the end of a step: the send of the entity, the problems told to the monitoring. | [ARCH-5](#arch-5) |
| **Port** | What the core needs from outside, said in its own words: "send `set_hvac_mode` to my source entity", "start a timer", "save my data". | [ARCH-2](#arch-2), [§6](#6-ports-and-adapters) |
| **Adapter** | The implementation of a port with Home Assistant. | [ARCH-2](#arch-2), [§6](#6-ports-and-adapters) |
| **Runtime host** | The Home Assistant side of a runtime: turns the callbacks of Home Assistant into stimuli, launches the outgoing calls, writes the views and the store. | [§3](#3-components) |
| **View** | A Home Assistant entity of the integration (`climate`, monitoring binary sensors) that only shows the state of the core. | [ARCH-8](#arch-8) |
| **Package**, **component**, **module** | The three levels of the code: a directory under the integration (`core`, `ha`, `config`), a directory of a package (`core/source`, `ha/adapters`), a Python file of a component (`core/source/state.py`). A component can group its modules in one directory per function ([ARCH-18](#arch-18)). | [§3](#3-components), [§12](#12-source-tree) |
| **Interface module** | A module at the root that Home Assistant requires there, with no logic: it calls a component. | [ARCH-20](#arch-20), [§12](#12-source-tree) |
| **Dependency** | `A` imports `B` and uses what it defines. Not a call. | [§3](#3-components) |

## 1. System context

```mermaid
flowchart LR
    U["User<br/>card, services, automations"]
    subgraph HA["Home Assistant"]
        SE["Source entities<br/>climate.*"]
        T["Temperature sensor<br/>sensor.*"]
        O["Outside temperature sensor<br/>sensor.* / weather.*"]
        XS["External sensor entities<br/>number.* / input_number.*"]
        ST[("Storage<br/>.storage/")]
        RP["Repairs"]
        BUS["Event bus<br/>adaptative_climate_problem"]
        LOG["Logs"]
        subgraph INT["Adaptative Climate"]
            E1["Config entry 'Living room'<br/>runtime + entities"]
            E2["Config entry 'Bedroom'<br/>runtime + entities"]
        end
    end
    YAML["configuration.yaml"]
    U -- "climate services" --> INT
    INT -- "climate.set_* calls" --> SE
    SE -- "state changes" --> INT
    T -- "state changes" --> INT
    O -- "state changes" --> INT
    INT -- "weather.get_forecasts" --> O
    INT -- "number.set_value" --> XS
    INT <--> ST
    INT --> RP & BUS & LOG
    YAML -- "import" --> INT
```

Each config entry is independent: its own runtime, actors, stored data and
entities. Two entries that share a source entity each have their own
source for it ([§0](SPEC.md#0-glossary) of the spec: a source is local to its entry); they only meet on the
source entity itself, as the spec accepts ([CFG-SENS-5](SPEC.md#cfg-sens-5)).

## 2. Principles

- **ARCH-1**<a id="arch-1"></a> **Pure synchronous core.** The actors of the spec (the AC
  entity, the sources, the monitoring) and their functions are plain
  Python: no `homeassistant` import, no `await`, no I/O.

  > **Why:** a step runs with no wait ([EXEC-1](SPEC.md#exec-1)), and the state machines of the
  > spec can then be tested event by event, without Home Assistant.

- **ARCH-2**<a id="arch-2"></a> **Ports and adapters.** Everything outside the entry is reached
  through ports, implemented by adapters on the Home Assistant side:
  service calls, reads of other entities, state writes, storage, timers,
  Repairs, events, logs. The adapters turn what happens in Home Assistant
  into the events of the spec (`SE=>S_*`, `T=>AC_temperature`, `O=>AC_*`,
  `XS=>AC_*`, `U=>AC_*`, `HA=>X_start`, `HA=>X_unload`).

  > **Why:** the core speaks only the language of the spec; Home Assistant
  > details (versions, units, service names) stay at the edge ([ENT-HA-1](SPEC.md#ent-ha-1)).

- **ARCH-3**<a id="arch-3"></a> **One runtime per entry, one stimulus at a time.** Each entry
  has its own runtime, with two levels of queues:
  - the **stimulus queue**, first in, first out: the host turns each Home
    Assistant callback into one stimulus and puts it there;
  - the **queues of the actors**, external and internal ([EXEC-1](SPEC.md#exec-1)): they
    hold only the events of the stimulus being handled, never those of
    the next one.

  The runtime takes the next stimulus only when the current one has
  ended ([§5](#5-runtime-one-stimulus)).

  > **Why:** [EXEC-3](SPEC.md#exec-3) requires each stimulus to be handled to the end before
  > the next one; a queue of stimuli separate from the queues of the actors
  > makes it hold even when Home Assistant calls back synchronously.

- **ARCH-4**<a id="arch-4"></a> **Outgoing calls are fire-and-forget.** The core does not wait
  for a call to an entity outside the entry: it hands the call to the
  runtime host and goes on at once. Nothing comes back to the sender as a
  return value: the result of the call comes back later as a new stimulus
  ([§5](#5-runtime-one-stimulus)).

  > **Why:** a step never waits ([EXEC-1](SPEC.md#exec-1)), every event is asynchronous with
  > any answer as another event ([EVT-1](SPEC.md#evt-1)), and the result of a call is a new
  > stimulus ([EXEC-3](SPEC.md#exec-3)).

- **ARCH-5**<a id="arch-5"></a> **End-of-step hooks.** When the two queues of an actor are empty,
  the runtime calls its hook: for the entity, the send of the difference
  between `expected(S)` and `sent(S)` ([ENT-SEND-3](SPEC.md#ent-send-3)); for the entity and each
  source, the diff of the problems told to the monitoring ([MON-SEND-1](SPEC.md#mon-send-1)).

  > **Why:** the spec decides there, and only the final value counts
  > ([ENT-SEND-3](SPEC.md#ent-send-3)).

- **ARCH-6**<a id="arch-6"></a> **Data are read-only queries.** `state@S`, `capabilities@S`,
  `temperature@S`, `action@S`, `settings@S` are read-only accessors of the
  source; `temperature@T`, `temperature@O` and `attributes@XS` are read
  through a port.
  Reading changes nothing and sends nothing.

  > **Why:** [EVT-3](SPEC.md#evt-3).

- **ARCH-7**<a id="arch-7"></a> **Timers: decided in the core, waited by Home Assistant.** A
  timer of the spec has two sides:
  - **the decision**, in the core: the function that names the timer
    (`Smrc` for `Smrc_confirm_timeout`, `Sdsm` for
    `Sdsm_removal_timeout`...) decides when it starts, restarts or is
    cancelled, knows whether it runs, and handles its end;
  - **the wait**, in Home Assistant: the core asks the timer port to
    start or cancel the timer ([§6](#6-ports-and-adapters)). The core never waits, and reads the
    time only through the clock port.

  > **Why:** the core stays pure ([ARCH-1](#arch-1)) and testable with a fake clock,
  > with no real wait; the end of a timer is an event of its function ([§1.2.1](SPEC.md#121-events), [§1.3.1](SPEC.md#131-events),
  > [§4.4](SPEC.md#44-problem-lifecycle-logs-and-events) of the spec).

- **ARCH-8**<a id="arch-8"></a> **Home Assistant entities are views.** The `climate` entity,
  the two monitoring binary sensors and the outside control switch only
  show the state of the core and forward the user requests to the
  runtime. Their state is written once
  per stimulus, after it, when it changed, and after a user request whose
  temperature targets were not kept as asked, even unchanged ([ENT-TGT-7](SPEC.md#ent-tgt-7)).
  The switch keeps no state of its own: its state is the outside control,
  stored by the entity ([§1.3.6](SPEC.md#136-stored-data)), not restored by Home Assistant.

  > **Why:** the behavior lives in one place; the card sees a consistent state
  > ([ENT-CAP-7](SPEC.md#ent-cap-7): "the entity writes its state in Home Assistant"). A state
  > restored by Home Assistant would be a second truth, saved only every
  > 15 min and at stop, where the store of the entry saves at each stimulus
  > ([ARCH-9](#arch-9)).

- **ARCH-9**<a id="arch-9"></a> **Stored data saved per stimulus.** Each actor marks its stored
  data changed (`save` in the spec); the runtime writes them after the
  stimulus. The data of the entity and of each source are validated and
  restored independently.

  > **Why:** the stored data are saved at each change ([END-1](SPEC.md#end-1)); a loss on one
  > side changes nothing on the other ([SRC-DATA-5](SPEC.md#src-data-5), [ENT-DATA-2](SPEC.md#ent-data-2)).

- **ARCH-10**<a id="arch-10"></a> **The configuration is frozen per load.** The configuration is
  read once when the entry is set up, checked, and turned into an
  immutable model given to the core (modes configured, mono-/bi-source,
  served modes and options per source entity). A change of configuration
  is a reload.

  > **Why:** [ENT-TYPE-1](SPEC.md#ent-type-1), [ENT-INIT-4](SPEC.md#ent-init-4).

- **ARCH-11**<a id="arch-11"></a> **Loop guard.** The queues have no maximum size: by the spec, a
  stimulus always ends ([§5](#5-runtime-one-stimulus)). As a guard against a bug (two
  functions that keep triggering each other), the runtime counts the
  steps of each stimulus. Beyond a wide limit (1000 steps), it logs an
  error with the last events handled, drops the events left in the
  queues, and ends the stimulus. The entry keeps running: the next
  stimulus is handled as usual. The state may be inconsistent until then;
  the log points to a bug to fix, not to a behavior.

  > **Why:** a loop would block the event loop of Home Assistant, and every
  > integration with it. With the guard, the bug shows in the logs and the
  > entry keeps running.

- **ARCH-26**<a id="arch-26"></a> **Python and Home Assistant only.** The integration is
  written in Python, in the version Home Assistant requires: 3.14 for the
  oldest version declared ([ENT-HA-3](SPEC.md#ent-ha-3)). It has no `requirements`: it uses
  only the standard library and what Home Assistant ships (`voluptuous`).
  The card has its own stack ([CARD-ARCH-26](CARD_ARCHITECTURE.md#card-arch-26)).

  > **Why:** the integration runs inside Home Assistant: its language and
  > its version are those of Home Assistant. With no requirement of its
  > own, nothing is installed with it, and nothing can conflict with the
  > packages of Home Assistant or of other integrations. The core needs
  > none ([ARCH-1](#arch-1)).

## 3. Components

The code has three levels, package, component and module
([§0](#0-terms)), the same in this document and in the tree of the code
([§12](#12-source-tree)).

- **ARCH-18**<a id="arch-18"></a> **One directory per function of the entity.** `core/entity` has
  one directory per function, named as in the spec: `acstm`, `acmom`,
  `accam`, `acsem`. What several functions share stays at its root:
  - the actor (`entity.py`);
  - `expected` / `sent` (`sending.py`);
  - the stored data (`stored.py`).

  > **Why:** the entity has four functions and about fifteen modules;
  > `ACsem` alone has seven. The tree then follows the spec ([§1.3.2](SPEC.md#132-state-management) to
  > [§1.3.5](SPEC.md#135-settings-management)), and a module is found from the name of its function. The
  > source has one module per function: it needs no directory.

- **ARCH-20**<a id="arch-20"></a> **Interface modules hold no logic.** At the root of the
  integration, the **interface modules** are only the entry points Home
  Assistant requires there: `__init__.py`, `config_flow.py`, `climate.py`,
  `binary_sensor.py`, `switch.py`.
  - Each one imports a component and calls it. `config_flow.py` exposes
    the config flow class of `config/flows`, which Home Assistant looks
    for there.
  - `const.py` is the only other module at the root. It holds the domain
    name, imports nothing, and every package can import it.

  > **Why:** Home Assistant sets their names and their place. The logic
  > stays in the packages, whose tree follows the components
  > ([§12](#12-source-tree)).

How Home Assistant sees the integration through the interface modules:
[§10](#10-home-assistant-integration-points).

```mermaid
flowchart TB
    subgraph ROOT["Interface modules (root, no logic)"]
        R1["__init__.py"]
        R2["config_flow.py"]
        R3["climate.py"]
        R4["binary_sensor.py"]
        R5["switch.py"]
    end
    subgraph HAP["Package ha: Home Assistant side"]
        ENT["entry<br/>lifecycle, runtime host"]
        VIEW["views<br/>climate, monitoring sensors,<br/>outside switch"]
        ADP["adapters<br/>source entity, sensors, timers,<br/>store, Repairs, notify"]
    end
    subgraph CFG["Package config: configuration"]
        OPT["options<br/>schema, checks, model builder"]
        FLW["flows<br/>config flow, options flow"]
        YML["yaml_import"]
    end
    subgraph CORE["Package core: pure (ARCH-1)"]
        RT["runtime<br/>stimulus queue, actor frame, steps"]
        SRC["source<br/>Sdsm, Sstm, Smrc, Ssrm"]
        ACE["entity<br/>ACstm, ACmom, ACcam, ACsem"]
        MON["monitoring"]
        MOD["model<br/>events, values, entry config,<br/>ports, problems"]
    end

    R1 --> ENT & YML
    R2 --> FLW
    R3 & R4 & R5 --> VIEW
    VIEW --> ENT
    ENT --> ADP
    FLW & YML --> OPT
    SRC & ACE & MON --> RT
    RT --> MOD
    HAP --> CFG
    HAP --> CORE
    CFG --> CORE
```

An arrow `A → B` is a **dependency**: `A` imports `B` and uses what it
defines. It is not a call: at run time, calls also go against the
arrows. The runtime calls the actors through the frame of `runtime`,
which `source`, `entity` and `monitoring` depend on; the core calls the
adapters through the ports of `model`, which `ha/adapters` implements. An
arrow to a package stands for arrows to its components.

| Package | Component | Role | Spec |
|---|---|---|---|
| `core` | `runtime` | Stimulus queue, frame of an actor (external and internal queues, steps, end-of-step hooks), start order, loop guard. | [§1.1.3](SPEC.md#113-execution-model), [ARCH-3](#arch-3), [ARCH-5](#arch-5), [ARCH-11](#arch-11) |
| | `source` | The source actor: its four functions, its data `@S`, its problems. | [§1.2](SPEC.md#12-source-behavior) |
| | `entity` | The AC entity actor: its four functions, `expected` / `sent`, its problems. | [§1.3](SPEC.md#13-ac-entity-behavior) |
| | `monitoring` | The monitoring actor: one state machine per problem, the delays. | [§4](SPEC.md#4-monitoring) |
| | `model` | Events, values (modes and their order, settings, capabilities, comparison of values), configuration model, ports, problem types. | [§0](SPEC.md#0-glossary), [§1.1.2](SPEC.md#112-events-and-data), [ARCH-2](#arch-2), [ARCH-10](#arch-10) |
| `ha` | `entry` | Lifecycle of an entry (setup, unload, reload, delete), and the runtime host: subscribes to the entities watched, turns callbacks into stimuli, launches the outgoing calls, writes the views and the store after each stimulus. | [§1.1.4](SPEC.md#114-end-of-an-entry), [ARCH-3](#arch-3), [ARCH-4](#arch-4), [ARCH-8](#arch-8), [ARCH-9](#arch-9) |
| | `views` | The `climate` entity, the two monitoring binary sensors and the outside control switch, as views of the core. | [§2](SPEC.md#2-entities-and-attributes), [ARCH-8](#arch-8) |
| | `adapters` | The ports of the core implemented with Home Assistant ([§6](#6-ports-and-adapters)). | [ARCH-2](#arch-2) |
| `config` | `options` | The options and their schema, the checks shared by the UI and the YAML, the builder of the configuration model. | [§3.1](SPEC.md#31-configuration-parameters), [§3.3](SPEC.md#33-checks), [ARCH-10](#arch-10) |
| | `flows` | Config flow and options flow (UI). | [§3](SPEC.md#3-configuration), [CFG-YAML-4](SPEC.md#cfg-yaml-4) |
| | `yaml_import` | Import and sync of the YAML entries. | [§3.2](SPEC.md#32-yaml) |

Dependency rules:

- between packages: `ha` → `config` → `core`, and `ha` → `core`. The core
  imports nothing from the other packages, nor from `homeassistant`
  ([ARCH-1](#arch-1)). The interface modules import only the components they call;
- inside `core`: every component uses `model`; `source`, `entity` and
  `monitoring` use the actor frame of `runtime`. The runtime knows actors
  only through that frame: the actors are built by `ha/entry` and given to
  it;
- inside `ha`: `views` forward the user requests to `entry`, which owns
  the runtime; `entry` builds the `adapters` and gives them to the core as
  its ports.

## 4. Inside the actors

Terms used here (actor, function, state machine, queue, step): [§0](#0-terms).

The AC entity and each source have the same frame, given by the runtime:
an external queue, an internal queue, their four functions, and an
end-of-step hook ([EXEC-1](SPEC.md#exec-1)). A function handles the events its state
machine knows, ignores the others, and sends events to the other
functions of its actor (internal queue) or to other actors (their
external queue, through the runtime). The monitoring is the exception:
an external queue only, no functions ([§4.3](#43-monitoring)).

- **ARCH-21**<a id="arch-21"></a> **A fixed order of the functions.** The external event of a
  step is given to the functions of an actor in a fixed order:
  - in a source: `Sdsm`, `Sstm`, `Smrc`, `Ssrm`;
  - in the AC entity: `ACstm`, `ACmom`, `ACcam`, `ACsem`, the order of
    [§1.3](SPEC.md#13-ac-entity-behavior) of the spec.

  > **Why:** the spec fixes only `Sdsm` first ([EXEC-1](SPEC.md#exec-1)). A fixed order
  > makes a step deterministic: the same events give the same result, in
  > the tests too.

### 4.1 Source

```mermaid
flowchart LR
    EXT["external queue<br/>HA=>S_*, SE=>S_*, AC=>S_*, timers"]
    subgraph SRC["Source"]
        DSM["Sdsm<br/>data storage"]
        STM["Sstm<br/>state"]
        MRC["Smrc<br/>mode request confirmation"]
        SRM["Ssrm<br/>setting request"]
        INQ["internal queue"]
        J["problems<br/>(hook)"]
        D["data @S"]
    end
    EXT -- "1st" --> DSM
    EXT --> STM & MRC & SRM
    DSM & STM & MRC <--> INQ
    INQ --> SRM
    STM & SRM -- "S=>AC_*" --> AC["AC entity"]
    MRC & SRM -- "S=>SE_*" --> SE["Source entity"]
    J -- "S=>M_up / S=>M_down" --> M["Monitoring"]
    MRC -.->|"state, read by the guard [followed]"| STM
    D -.->|"read by the entity"| AC
```

Arrows of [§4.1](#41-source) and [§4.2](#42-ac-entity): a **solid** arrow is a flow of events (who
sends events to whom); a **dotted** arrow is a flow of data, read or
written with no event ([EVT-3](SPEC.md#evt-3)). Only the data flows the text discusses are
drawn. Neither kind is a dependency between modules ([§3](#3-components)).

- A step of the source has two phases ([EXEC-1](SPEC.md#exec-1)):
  1. the external event is given to the four functions, in their order
     ([ARCH-21](#arch-21)). The internal events they send
     (`Sdsm=>Sstm_*`, `Sstm=>Smrc_send`, `Sstm=>Ssrm_*`,
     `Smrc=>Ssrm_confirmed`) wait in the internal queue;
  2. once the four functions have had it, the internal queue is emptied,
     in the order of sending; the internal events sent meanwhile are
     added at its end.

  So each function judges the external event in the state it was in
  when the event arrived, never after a reaction to that same event.
  Example: on `SE=>S_on(cool)` in `CONFIRMING(cool)`, `Ssrm` gets the
  event in `HOLD` and ignores it; only then does it get
  `Smrc=>Ssrm_confirmed(cool)` and enter `SETTLE` ([SEQ-1](SPEC.md#seq-1)). The
  same holds for the entity ([§4.2](#42-ac-entity)).
- In `CONFIRMING(r)`, a change of the source entity that does not show `r`
  is not followed by `Sstm` ([SRC-STATE-5](SPEC.md#src-state-5), [SRC-REQ-1](SPEC.md#src-req-1)). `Sstm` gets every
  external event like the other functions; its transitions on a change of
  the source entity carry the guard `[followed]` ([§1.2.3.1](SPEC.md#1231-state-machine) of the spec),
  which reads the state of `Smrc`: a read of data, not an event. `Sstm`
  gets the event before `Smrc`, so it reads the state of `Smrc` as it was
  when the event arrived ([EXEC-1](SPEC.md#exec-1)).
- The source keeps the last snapshot of its source entity given by the
  adapter (state and attributes). `settings@S`, `temperature@S`,
  `humidity@S` and `action@S` are read from it; `Sdsm` reads it on each change
  ([SRC-DATA-6](SPEC.md#src-data-6)).
- `Sdsm` also keeps the provisional capabilities ([SRC-DATA-13](SPEC.md#src-data-13)) read from
  that snapshot, and the held ones of a mode just discovered (with a
  timer each, as the removal confirmations). `capabilities@S` gives them with the stored ones; the
  entity uses them only to show and to accept settings, never to decide
  what to send ([ENT-CAP-5](SPEC.md#ent-cap-5)).
- The removal confirmations ([SRC-DATA-10](SPEC.md#src-data-10)) are timers of `Sdsm`, one per
  value or item no longer shown.
- `Sdsm` stores the humidity capabilities once per source, beside the
  mode capabilities, and reads them on every change, whatever the mode
  ([SRC-DATA-14](SPEC.md#src-data-14)). Their removal confirmations are not
  cancelled when the source entity leaves its mode.
- The target humidity is one more setting of `Ssrm`, handled as the
  others: kept, sent, compared ([SRC-SET-4](SPEC.md#src-set-4)) and followed. Only
  `core/model/values.py` knows how it is compared.
- The problem hook judges source not discovered (from `Sstm`), out of
  sync (from `Smrc`, [SRC-REQ-9](SPEC.md#src-req-9)) and setting not applied (from `Ssrm`,
  [SRC-SET-9](SPEC.md#src-set-9)).

### 4.2 AC entity

```mermaid
flowchart LR
    EXT["external queue<br/>HA=>AC_*, U=>AC_*, T=>AC_*, O=>AC_*, H=>AC_*,<br/>S=>AC_*, XS=>AC_*, timers"]
    subgraph ACE["AC entity"]
        STM["ACstm<br/>state"]
        MOM["ACmom<br/>mode, phase"]
        CAM["ACcam<br/>capabilities"]
        SEM["ACsem<br/>settings"]
        INQ["internal queue"]
        SND["expected / sent<br/>(hook)"]
        J["problems<br/>(hook)"]
    end
    EXT --> STM & MOM & CAM & SEM
    STM & CAM & SEM <--> INQ
    INQ --> MOM & SEM
    STM & MOM & SEM -.->|"write expected(S)"| SND
    SND -- "AC=>S_request, AC=>S_settings" --> S["Sources"]
    SEM -- "AC=>XS_set_value (at once)" --> XS["External sensors"]
    SEM -- "AC=>O_get_forecast (at once)" --> O["Outside temperature sensor"]
    J -- "AC=>M_up / AC=>M_down" --> M["Monitoring"]
```

- A step of the AC entity has the same two phases as a step of a source
  ([§4.1](#41-source)): the external event is given to the four functions, in their
  order ([ARCH-21](#arch-21)), then the internal queue is emptied.
- `AC.apply(m)`, `AC.apply(off)`, `AC.follow(S)` ([§1.3.2.1](SPEC.md#1321-state-machine) of the spec),
  `AC.run`, `AC.rest` ([ENT-TYPE-6](SPEC.md#ent-type-6)) and `AC.apply(p)` ([§1.3.3.3.1](SPEC.md#13331-state-machine) of the spec)
  only change `expected(S)` ([ENT-SEND-1](SPEC.md#ent-send-1)). The
  hook sends the difference with `sent(S)`, request first, then one
  `AC=>S_settings` ([ENT-SEND-3](SPEC.md#ent-send-3)), and nothing to an `UNDISCOVERED` source.
- **ARCH-17**<a id="arch-17"></a> **One module per algorithm.** `ACmom` (`mode.py`) starts the
  algorithm of `m` on `ACstm=>ACmom_entered(takeover)`, gives it the
  events, and stops it on `ACstm=>ACmom_left` ([ENT-TYPE-7](SPEC.md#ent-type-7)). The
  mono-source algorithm is in `mono.py`, the bi-source one in `bi.py`.
  Both have the same interface: start (with `takeover`), handle an event,
  stop. They read the temperatures and the targets as data, and act on
  `expected(S)` with `AC.run`, `AC.rest` and `AC.apply(p)`.

  > **Why:** one algorithm runs at a time, as a sub-machine of `ON(m)`
  > ([ENT-TYPE-7](SPEC.md#ent-type-7)). The mono-source and the bi-source modes are independent
  > in the spec ([§1.3.3.2](SPEC.md#1332-mono-source-mode), [§1.3.3.3](SPEC.md#1333-bi-source-mode)): each module is tested alone.
- The writes to the external sensor entities and the forecast requests
  are the exceptions: sent at once, not by the hook ([ENT-EXT-1](SPEC.md#ent-ext-1),
  [ENT-OUT-2](SPEC.md#ent-out-2)).
- `ACsem` gathers six parts, each in its own module of `core/entity/acsem`
  ([§1.3.5.1](SPEC.md#1351-reference-temperature) to [§1.3.5.6](SPEC.md#1356-outside-temperature) of the spec):
  - the reference temperature;
  - the external sensors;
  - the temperature targets;
  - the fan/swing values and memories;
  - the humidity;
  - the outside temperature.
- **ARCH-16**<a id="arch-16"></a> **Humidity split like the temperature.**
  `ACcam` computes the feature `TARGET_HUMIDITY`, the range of the target
  humidity and its humidity step ([ENT-HUM-5](SPEC.md#ent-hum-5) to [ENT-HUM-7](SPEC.md#ent-hum-7)), with the other capabilities
  of the entity. The humidity part of `ACsem` (`humidity.py`) holds the
  reference humidity and the target humidity ([ENT-HUM-1](SPEC.md#ent-hum-1) to [ENT-HUM-4](SPEC.md#ent-hum-4),
  [ENT-HUM-8](SPEC.md#ent-hum-8) to [ENT-HUM-14](SPEC.md#ent-hum-14)). It puts the target humidity in the settings
  of the active source (`expected(S)`), so the sending is the one of the
  other settings ([ENT-SEND-3](SPEC.md#ent-send-3)).

  > **Why:** one place builds what the entity offers, one place what it
  > keeps. A change of the humidity capabilities reaches `ACsem` through
  > `ACcam=>ACsem_capabilities_changed`, as for the temperature.
- **ARCH-19**<a id="arch-19"></a> **The outside temperature is a part of `ACsem`.**
  `acsem/outside.py` keeps the last forecast received. It computes the
  outside temperature and whether it is usable ([ENT-OUT-1](SPEC.md#ent-out-1) to [ENT-OUT-4](SPEC.md#ent-out-4)),
  and decides the forecast requests and the forecast timer. The
  algorithms of `ACmom` read the outside temperature as data. The
  interpolation in the forecast is done in the core, with the time read
  through the clock port.

  > **Why:** the spec puts the outside temperature in the settings
  > management, with its timer ([§1.3.5.6](SPEC.md#1356-outside-temperature)), and the entity shows it
  > whatever the mode. The interpolation is tested with a manual clock;
  > the adapter only converts ([ARCH-2](#arch-2)).
- The problem hook judges source unusable ([MON-SRC-1](SPEC.md#mon-src-1), from the stored
  mode, the state and the phase) and the temperature problems ([MON-TEMP-5](SPEC.md#mon-temp-5),
  from `temperature@T` and `temperature@S`; [MON-TEMP-6](SPEC.md#mon-temp-6), from `temperature@O`).
- Repairs issues ([ENT-HVAC-5](SPEC.md#ent-hvac-5), [ENT-FAN-7](SPEC.md#ent-fan-7), [ENT-FAN-8](SPEC.md#ent-fan-8)) are raised and cleared
  through the Repairs port, at once: they are not monitoring problems.

### 4.3 Monitoring

An actor with an external queue only: no functions, so no internal queue
([EXEC-1](SPEC.md#exec-1)). Instead of functions, it keeps one state machine per problem
(`Seen` / `Reported`, [§4.4](SPEC.md#44-problem-lifecycle-logs-and-events) of the spec), created on `X=>M_up(p)` and
removed when the problem ends, each with its delay timer. It writes the state of
the two binary sensors, logs, and fires `adaptative_climate_problem`
through the notify port. It reads no data of the other actors and sends
them nothing ([MON-ROLE-1](SPEC.md#mon-role-1)).

## 5. Runtime: one stimulus

Three levels, one inside the other (terms: [§0](#0-terms)), with when each begins and
ends:

| Level | What it is | Begins | Ends |
|---|---|---|---|
| **Stimulus** | What comes from outside the entry ([EXEC-3](SPEC.md#exec-3)), as one Home Assistant callback. | Taken from the stimulus queue: its initial events are put in the external queues of the actors ([ARCH-3](#arch-3)). | Every queue of every actor is empty, hooks included. |
| **Step** | One actor handles one event of its external queue, then empties its internal queue ([EXEC-1](SPEC.md#exec-1)). | The actor takes the event. | Its internal queue is empty. |
| **Event** | A message `X=>Y_name` ([§0](#0-terms)). | Sent. | Handled. |

An event in an external queue is either an **initial event** of the
stimulus, or an event **caused** by it. Its sender tells which, always the
same way; nothing needs to mark it:

| Initial events: sender outside the entry | Caused events: sender in the entry |
|---|---|
| `HA=>X_start`, `HA=>X_unload` | `S=>AC_*` |
| `U=>AC_set_mode`, `U=>AC_set_settings`, `U=>AC_set_outside_control` | `AC=>S_request`, `AC=>S_settings` |
| `T=>AC_temperature`, `O=>AC_temperature`, `O=>AC_forecast` | `S=>M_up/down`, `AC=>M_up/down` |
| `SE=>S_*`, `SE=>S_call_failed` included | every event of an internal queue |
| `XS=>AC_usable`, `XS=>AC_call_failed` | |
| the ends of timers (`Smrc_confirm_timeout`, `M_delay_timeout`...) | |

Most stimuli have one initial event (`SE=>S_on(m)` to a source, a timer
end to the actor that owns the timer); the start and the unload have one
per actor: at the start, `HA=>AC_start` comes before the `HA=>S_start` of the
sources and `HA=>M_start` ([EXEC-4](SPEC.md#exec-4)). Only the runtime takes a stimulus from
the stimulus queue; an actor can only send an event inside the current
stimulus.

The stimulus queue is most of the time empty: a handling is synchronous
([ARCH-1](#arch-1)), so Home Assistant runs no other callback meanwhile, and the next
stimulus arrives after the end. It fills only when Home Assistant calls
back the entry synchronously during a handling, such as a state written
by the entry.

Example: a source entity changes, the source follows it (takeover), and
the entity turns another source off.

```mermaid
sequenceDiagram
    participant HA as Home Assistant
    participant H as Runtime host
    participant RT as Entry runtime
    participant S as Source S
    participant AC as AC entity
    participant M as Monitoring

    HA->>H: state change of S's source entity
    rect rgba(127, 127, 127, 0.12)
        Note over H,M: one stimulus: one synchronous call, nothing awaited
        H->>RT: stimulus SE=>S_on(m) with snapshot
        RT->>S: step
        Note over S: Sdsm, Sstm, Smrc, Ssrm<br/>internal queue emptied<br/>hook: problems
        S-)AC: S=>AC_on(m), S=>AC_settings(s)
        RT->>AC: step (one per external event)
        Note over AC: ACstm: AC.follow(S)<br/>queues empty, hook: expected vs sent
        AC-)S: AC=>S_request(off) to the other source
        RT->>S: step of the other source
        RT->>M: steps for X=>M_up / X=>M_down
        RT-->>H: stimulus handled
    end
    H->>HA: write views, save store, launch the service calls
    Note over HA: the calls run later, their results<br/>come back as new stimuli
```

- The grey box is the stimulus, from the moment the runtime takes it to
  "stimulus handled". It is one synchronous call: nothing is awaited
  inside it ([ARCH-1](#arch-1)). What follows the box (views written, store saved,
  calls launched) is after the stimulus ([ARCH-4](#arch-4), [ARCH-8](#arch-8), [ARCH-9](#arch-9)).
- The runtime keeps the order of each sender ([EXEC-2](SPEC.md#exec-2)): an actor's
  events to another one are delivered in the order they were sent. The
  order between senders is the order of sending in the entry.
- User requests (`U=>AC_set_mode`, `U=>AC_set_settings`,
  `U=>AC_set_outside_control`) are stimuli too. The runtime returns the outcome of the stimulus to the climate
  view, which turns a refusal ([ENT-STATE-4](SPEC.md#ent-state-4), [ENT-FAN-4](SPEC.md#ent-fan-4)) into a service
  error.

**Outgoing calls** ([ARCH-4](#arch-4)):

- the calls are the service calls to a source entity (`S=>SE_*`), to an
  external sensor entity (`AC=>XS_set_value`) and to the outside
  temperature sensor (`AC=>O_get_forecast`);
- the host launches each one as an asynchronous Home Assistant task, in
  the order it was sent. The call runs after the end of the stimulus,
  since the stimulus never yields ([ARCH-1](#arch-1));
- the error of a call comes back as a new stimulus
  (`SE=>S_call_failed(c)`, `XS=>AC_call_failed`), and its effect as a
  state change of the entity called;
- the one call with an answer, the forecast of a weather entity, comes
  back the same way: a new stimulus `O=>AC_forecast(f)`, empty when the
  call fails ([ENT-OUT-2](SPEC.md#ent-out-2)).

**Bounds of the queues.** By the spec, the handling of a stimulus is short
and always ends:

- a source never answers a request of the entity ([SRC-STATE-3](SPEC.md#src-state-3),
  [SRC-SET-2](SPEC.md#src-set-2));
- the entity does not send back what a source reported ([ENT-SEND-2](SPEC.md#ent-send-2));
- the monitoring sends nothing ([MON-ROLE-1](SPEC.md#mon-role-1)).

A bug that loops is stopped by a guard ([ARCH-11](#arch-11)). The longest
chain in a stimulus is: source entity change → source → entity → hook →
other sources → monitoring. Orders of magnitude per stimulus:

| Queue | At most, per stimulus |
|---|---|
| External queue of the entity | about 5: one update of a source can give `S=>AC_capabilities`, `S=>AC_off` / `S=>AC_on(m)`, `S=>AC_settings`, `S=>AC_temperature`, `S=>AC_action` |
| External queue of a source | the event of the stimulus, then `AC=>S_request` and `AC=>S_settings` |
| External queue of the monitoring | the problems that change in the stimulus |
| Internal queues | a few events in a chain (`Sdsm` → `Sstm` → `Smrc` → `Ssrm`, `ACcam` → `ACsem` → `ACmom`) |

Between two stimuli, every queue of the actors is empty ([EXEC-3](SPEC.md#exec-3)): a
steady stream of stimuli waits in the stimulus queue ([ARCH-3](#arch-3)), never piles
up events in the queues of the actors, and never delays a hook.

## 6. Ports and adapters

The core declares the ports (`core/model/ports.py`); the component
`ha/adapters` implements them with Home Assistant.

| Port | Used by | Does | Adapter (`ha/adapters/`) |
|---|---|---|---|
| Source entity | source | `S=>SE_set_hvac_mode`, `S=>SE_set_*` (launched, not awaited, [ARCH-4](#arch-4)); reads the snapshot at start ([SRC-DATA-4](SPEC.md#src-data-4)). | `source_entity.py`: also turns state changes into `SE=>S_off`, `SE=>S_on(m)`, `SE=>S_unavailable`, `SE=>S_unknown`, `SE=>S_attributes` with the snapshot, and call errors into `SE=>S_call_failed(c)`. |
| Temperature sensor | entity | `temperature@T`: value converted to the unit of Home Assistant, `None` when not valid ([CFG-SENS-6](SPEC.md#cfg-sens-6)). | `sensors.py`: also turns changes into `T=>AC_temperature(t)`. |
| Outside temperature sensor | entity | `temperature@O`: for a sensor, as `temperature@T`; for a weather entity, its attribute `temperature`, converted from its `temperature_unit`. `AC=>O_get_forecast` (launched, not awaited, [ARCH-4](#arch-4)). | `sensors.py`: also turns changes into `O=>AC_temperature(t)`, and the answer of `weather.get_forecasts` into `O=>AC_forecast(f)`, its points converted, empty on an error. |
| Humidity sensor | entity | `humidity@H`: value in %, `None` when not valid ([CFG-HUM-1](SPEC.md#cfg-hum-1)). | `sensors.py`: also turns changes into `H=>AC_humidity(h)`. |
| External sensor | entity | `attributes@XS`; `AC=>XS_set_value(v)`. | `sensors.py`: also gives `XS=>AC_usable`, `XS=>AC_call_failed`. |
| Timers | every actor | start, restart, cancel a named timer. | `timers.py`: Home Assistant scheduled callbacks, each end a stimulus; all cancelled at unload ([ARCH-7](#arch-7)). |
| Store | every actor | restore at start; mark changed. | `store.py` ([§7](#7-persistence)). |
| Repairs | entity | raise, clear an issue. | `repairs.py`. |
| Notify | monitoring, every actor | log at a level; fire `adaptative_climate_problem`. | `notify.py`. |
| Clock | monitoring, entity | now (`since`, spec [§4.4](SPEC.md#44-problem-lifecycle-logs-and-events); the forecast, [ARCH-19](#arch-19)). | `timers.py`: Home Assistant time. |

- **ARCH-25**<a id="arch-25"></a> **Units at the edge, offsets in the core.** Units and versions
  stay in the adapters: the core works in the unit of Home Assistant
  ([CFG-UNIT-1](SPEC.md#cfg-unit-1)), and the climate view provides both the `native_*` and the
  former property names ([ENT-HA-1](SPEC.md#ent-ha-1)). Offsets are applied by the AC entity,
  not by the adapters ([CFG-SENS-1](SPEC.md#cfg-sens-1)).

  > **Why:** units and versions are details of Home Assistant
  > ([ARCH-2](#arch-2)). The offset is a rule of the spec: it lives with the
  > other rules, in the core, and is tested with them.

**Timers** ([ARCH-7](#arch-7)). The adapter schedules a Home Assistant callback
(`async_call_later`) and keeps its cancel function. At the end, Home
Assistant calls the adapter back, which puts the end of the timer
(`Smrc_confirm_timeout` for the source `S`) in the stimulus queue
([ARCH-3](#arch-3)): a stimulus like the others. Each start carries a number; an
end whose timer was cancelled or restarted since is ignored. At unload,
every timer is cancelled ([END-1](SPEC.md#end-1)).

```mermaid
sequenceDiagram
    participant C as Core (Smrc)
    participant P as Timer adapter
    participant L as HA event loop
    participant R as Runtime

    C->>P: start confirm timer (30 s)
    P->>L: async_call_later(30 s, callback)
    Note over C,R: the stimulus ends, the core returns<br/>nothing runs in the core during the 30 s
    L->>P: callback, 30 s later
    P->>R: stimulus Smrc_confirm_timeout (source S)
    R->>C: step of S, Smrc gets the event
```

## 7. Persistence

- **ARCH-22**<a id="arch-22"></a> **One store per entry, one part per actor.** Each entry has
  one Home Assistant `Store`, keyed by the entry id. It has one part for
  the AC entity and one per source entity configured.

  > **Why:** an entry is independent of the others, and its store goes
  > with it ([END-3](SPEC.md#end-3)). Each actor restores its own part
  > ([ARCH-9](#arch-9)).

| Part | Content | Spec |
|---|---|---|
| Entity | mode, last used mode, phase, temperature targets, target humidity, outside control, `forced`, fan/swing memory; plus the configuration fingerprint, an internal value ([§8](#8-entry-lifecycle)) | [§1.3.6](SPEC.md#136-stored-data) |
| Source (one per source entity) | state, `hvac_modes`, mode capabilities and `low_high_seen` per mode, humidity capabilities, kept settings | [§1.2.2.1](SPEC.md#1221-stored-data) |

- **Restore** (`HA=>AC_start`, `HA=>S_start`): each part, and each value in
  it, is validated alone; a missing or invalid value is handled as the
  spec says ([SRC-DATA-4](SPEC.md#src-data-4), [SRC-DATA-5](SPEC.md#src-data-5), [ENT-DATA-1](SPEC.md#ent-data-1), [ENT-DATA-2](SPEC.md#ent-data-2)). A part of a
  source entity no longer configured is dropped ([SRC-DATA-9](SPEC.md#src-data-9)); the memory
  of a mode no longer configured is dropped ([ENT-DATA-1](SPEC.md#ent-data-1)).
- **Upgrade**: a new stored value is added to its part. Missing in the
  data of an older version, it takes its default at restore ([ENT-DATA-1](SPEC.md#ent-data-1)):
  no new version of the store, no migration. Example: the outside
  control and `forced`, added after 1.0.0.
- **Save**: after each stimulus that changed a stored value ([ARCH-9](#arch-9)). The
  `Store` object is kept by the integration across reloads, so that a
  write still pending is not lost when the entry reloads; Home Assistant
  writes the pending data when it stops.
- **Delete**: the store of the entry is removed ([END-3](SPEC.md#end-3)).

## 8. Entry lifecycle

```mermaid
stateDiagram-v2
    direction LR
    state "Loaded<br/>runtime running" as L
    state "Not loaded<br/>store kept" as N
    [*] --> L : setup / check, build model and runtime, start stimulus
    L --> N : unload / stop at once (END-1)
    N --> L : setup (restart, reload, config change)
    N --> [*] : delete / remove store (END-3)
```

- **ARCH-24**<a id="arch-24"></a> **Setup order.** `ha/entry` sets up an entry in this order:
  1. the configuration is read and turned into the model
     ([ARCH-10](#arch-10));
  2. the store is loaded;
  3. the runtime, the actors and the adapters are built;
  4. the host subscribes to the source entities and to the sensors:
     temperature, outside temperature, humidity, external sensor
     entities;
  5. the views are added to Home Assistant;
  6. the start stimulus runs: `HA=>AC_start`, `HA=>S_start`,
     `HA=>M_start` ([EXEC-4](SPEC.md#exec-4)).

  > **Why:** the views exist when the start stimulus ends, so their first
  > state is written then ([ARCH-8](#arch-8)).

- **Invalid YAML entry**: an imported entry whose YAML entry is invalid is
  not set up. Its setup fails with the error, which Home Assistant shows
  on the entry. Nothing is built, and its store is kept
  ([CFG-YAML-5](SPEC.md#cfg-yaml-5)).
- **Unload** ([END-1](SPEC.md#end-1)): the host unsubscribes, every timer is cancelled, the
  stimuli waiting in the stimulus queue are dropped, the Repairs issues of the entry are
  removed. Nothing is sent to the source entities and no event is fired.
  Calls already launched are left to end; their results find no runtime
  and are ignored.
- **Reload on a change of configuration**: an options flow saved, or a
  YAML entry changed, reloads the entry: unload then setup. The spec then
  wants the AC entity in `OFF` ([ENT-INIT-4](SPEC.md#ent-init-4)), while a reload or a
  restart without change resumes the stored mode ([ARCH-23](#arch-23)).
- **ARCH-23**<a id="arch-23"></a> **A fingerprint of the configuration.** The AC entity
  remembers which configuration it last ran with:
  - the configuration model carries a **fingerprint**, a digest of the
    configuration of the entry (`core/model/entry_config.py`, computed by
    `config/options/builder.py`);
  - the entity stores the fingerprint it ran with, beside its stored data
    ([§7](#7-persistence)). It is an internal value, not data of the spec;
  - at `HA=>AC_start`, the entity compares the stored fingerprint with the
    one of the model (`core/entity/stored.py`). Different: the
    configuration changed, the stored mode becomes `off` and the phase is
    forgotten ([ENT-INIT-4](SPEC.md#ent-init-4)). The same: a restart, the stored mode is
    resumed. Then it stores the new fingerprint.

  The fingerprint is computed on the data of the entry as saved: a new
  option is written there only when the user saves the configuration. So
  an upgrade that adds options keeps the fingerprint, and the stored mode
  is resumed.

  > **Why:** the setup cannot tell a change of configuration from a
  > restart by itself: a YAML entry can change while Home Assistant is
  > stopped, and is then updated before the entry is set up. One rule
  > covers the options flow, the YAML changed while running, and the YAML
  > changed while Home Assistant was stopped.

- **Delete** ([END-3](SPEC.md#end-3)): after the unload, the store is removed. Home
  Assistant removes the entities.

## 9. Configuration

The package `config` ([§3](#3-components)), plus the configuration model of `core/model`.

- **Schema** (`config/options/schema.py`): the options of [§3.1](SPEC.md#31-configuration-parameters) of the spec with their types,
  ranges and defaults, in the unit of Home Assistant ([CFG-UNIT-1](SPEC.md#cfg-unit-1)).
- **Checks** (`config/options/checks.py`): one function judges a configuration
  for the UI and the YAML alike ([CFG-YAML-5](SPEC.md#cfg-yaml-5)), and gives the errors of
  [CFG-CHECK-1](SPEC.md#cfg-check-1). It reads Home Assistant for what depends on it: the
  `hvac_modes` shown by the source entities ([CFG-MODE-5](SPEC.md#cfg-mode-5)), the unit of the
  temperature sensors ([CFG-SENS-6](SPEC.md#cfg-sens-6)) and of the humidity sensor ([CFG-HUM-1](SPEC.md#cfg-hum-1)), the
  hourly forecast of a weather entity ([CFG-SENS-7](SPEC.md#cfg-sens-7)), the AC entities ([CFG-MODE-2](SPEC.md#cfg-mode-2)), the other
  entries ([CFG-NAME-1](SPEC.md#cfg-name-1), [CFG-SENS-5](SPEC.md#cfg-sens-5)). At a start with an unchanged
  configuration, nothing is refused ([CFG-MODE-5](SPEC.md#cfg-mode-5), [CFG-CHECK-1](SPEC.md#cfg-check-1)).
- **Config flow and options flow** (`config/flows/`): the UI; the options
  flow saves the whole configuration at once ([CFG-YAML-4](SPEC.md#cfg-yaml-4)). An imported
  entry has no options flow ([CFG-YAML-3](SPEC.md#cfg-yaml-3)).
- **YAML import** (`config/yaml_import/`): at Home Assistant start, the
  YAML entries are matched to the imported entries by `name`; an entry is
  created, updated or deleted to match the YAML ([CFG-YAML-1](SPEC.md#cfg-yaml-1) to
  [CFG-YAML-3](SPEC.md#cfg-yaml-3)). An invalid entry is an error: it is not imported, the
  error is logged, and an imported entry of that name is kept but not
  loaded ([CFG-YAML-5](SPEC.md#cfg-yaml-5)): the import notes its error, and the setup of the
  entry fails with it ([§8](#8-entry-lifecycle)).
- **Configuration model** (`core/model/entry_config.py`, built by
  `config/options/builder.py`): built from a checked
  configuration, immutable ([ARCH-10](#arch-10)). It gives the core what it derives
  from the configuration:
  - the modes configured, in mode order;
  - whether `heat_cool` is bi-source ([CFG-MODE-3](SPEC.md#cfg-mode-3));
  - one source per source entity, with its served modes, its offset and
    its external sensor ([CFG-SENS-3](SPEC.md#cfg-sens-3), [CFG-SENS-4](SPEC.md#cfg-sens-4));
  - the external sensor entities, each kept once ([ENT-EXT-1](SPEC.md#ent-ext-1));
  - the timers and the limits;
  - for the humidity:
    - the humidity sensor and the limits;
    - the reference, `mean` or the source of the mode chosen, resolved
      once ([CFG-HUM-2](SPEC.md#cfg-hum-2));
  - for the outside temperature:
    - the sensor, and whether it is a weather entity, from the domain of
      its entity id;
    - `outside_forecast` and the rest options ([§3.1.3](SPEC.md#313-temperature-readings)).

## 10. Home Assistant integration points

The other perspective on [§3](#3-components): what Home Assistant sees of the integration,
and which component answers. Home Assistant enters through the interface
modules at the root, or through the callbacks and calls the components
register themselves.

| Integration point | Entered through | Component | Spec |
|---|---|---|---|
| Setup, unload, removal of a config entry | `__init__.py` | `ha/entry` | [§1.1.4](SPEC.md#114-end-of-an-entry) |
| YAML (`adaptative_climate:` in `configuration.yaml`) | `__init__.py` | `config/yaml_import` | [§3.2](SPEC.md#32-yaml) |
| Config flow, options flow | `config_flow.py` | `config/flows` | [§3](SPEC.md#3-configuration) |
| `climate.<name>`: state, attributes, features, `available` false in `INIT` and `NO_SOURCE`; `set_hvac_mode`, `turn_on`, `turn_off`, `set_temperature`, `set_humidity`, `set_fan_mode`, `set_swing_mode`, `set_swing_horizontal_mode` | `climate.py` | `ha/views` | [§1.3.2](SPEC.md#132-state-management), [§1.3.4](SPEC.md#134-capabilities-management), [§2.1](SPEC.md#21-entities-created), [§2.2](SPEC.md#22-attributes-of-the-ac-entity), [ENT-HA-1](SPEC.md#ent-ha-1) |
| `binary_sensor.<name>_monitoring_sources`, `..._monitoring_temperatures`: device class problem, never `unavailable` while loaded, attributes `problems`, `max_gap` | `binary_sensor.py` | `ha/views` | [§4.1](SPEC.md#41-monitoring-sensors), [MON-SENS-4](SPEC.md#mon-sens-4) |
| `switch.<name>_outside_control`: state, `turn_on`, `turn_off`; only with `outside_temperature_sensor` and `rest_management` on | `switch.py` | `ha/views` | [§2.1](SPEC.md#21-entities-created), [ENT-OUT-3](SPEC.md#ent-out-3) |
| State changes of the source entities, the temperature sensor, the outside temperature sensor, the humidity sensor, the external sensor entities | callbacks registered at setup | `ha/entry`, `ha/adapters` | [§1.1.2](SPEC.md#112-events-and-data), [§1.1.3](SPEC.md#113-execution-model) |
| `weather.get_forecasts`, with its answer | task of the outgoing call | `ha/adapters` | [ENT-OUT-2](SPEC.md#ent-out-2), [ARCH-4](#arch-4) |
| Scheduled callbacks (timers), tasks of the outgoing calls | callbacks and tasks | `ha/adapters`, `ha/entry` | [ARCH-4](#arch-4), [ARCH-7](#arch-7) |
| Storage | `Store` | `ha/adapters` | [§1.2.2.1](SPEC.md#1221-stored-data), [§1.3.6](SPEC.md#136-stored-data) |
| Repairs issues | Repairs API | `ha/adapters` | [ENT-HVAC-5](SPEC.md#ent-hvac-5), [ENT-FAN-7](SPEC.md#ent-fan-7), [ENT-FAN-8](SPEC.md#ent-fan-8) |
| Event `adaptative_climate_problem`, logs | event bus, logger | `ha/adapters` | [MON-LIFE-2](SPEC.md#mon-life-2), [MON-LIFE-3](SPEC.md#mon-life-3) |
| The card file, served and declared to the frontend ([§11](#11-card-and-release)) | `__init__.py` (`async_setup`) | `ha/frontend` | [ENT-CARD-1](SPEC.md#ent-card-1) |

## 11. Card and release

The card has its own documents: [CARD_SPEC.md](CARD_SPEC.md) and
[CARD_ARCHITECTURE.md](CARD_ARCHITECTURE.md). This section says how the
integration provides it ([ENT-CARD-1](SPEC.md#ent-card-1)), and how a release is built.

- **ARCH-12**<a id="arch-12"></a> **The integration serves the card.** In
  `async_setup`, once per Home Assistant instance, `ha/frontend/card.py`:
  - serves the folder `custom_components/adaptative_climate/frontend/` at
    `/adaptative_climate/frontend/`
    (`hass.http.async_register_static_paths`);
  - declares `/adaptative_climate/frontend/adaptative-climate-card.js?v=<version>`
    to the frontend (`frontend.add_extra_js_url`).

  > **Why:** installing the integration is enough. The version in the URL
  > makes the browser load a new card after an update.

- **ARCH-13**<a id="arch-13"></a> **Declared only when the frontend is
  loaded.** `http` is a dependency (`repairs` needs it too): the file is
  always served. `frontend` is in `after_dependencies`: the file is declared
  only when `frontend` is loaded. When the file is missing (not built), the
  integration logs a warning, and neither serves nor declares it.

  > **Why:** the tests run without the frontend package (117 MB). The
  > integration keeps working without the card.

- **ARCH-14**<a id="arch-14"></a> **One version.** The tag `vX.Y.Z`, the
  `version` of `manifest.json` and the `version` of `frontend/package.json`
  are the same. The release workflow checks it.

  > **Why:** the card is shipped inside the integration
  > ([ARCH-12](#arch-12)): one number names both. Home Assistant shows the
  > version of `manifest.json`, HACS the tag: they must agree.

- **ARCH-15**<a id="arch-15"></a> **The release is a zip.** On a tag
  `vX.Y.Z`, the CI builds the card, then zips the content of
  `custom_components/adaptative_climate/`, card file included. The zip is
  attached to the GitHub release. HACS installs it (`zip_release` and
  `filename` in `hacs.json`).

  > **Why:** the card file is not in git. Every install gets a card built by
  > the CI.

**Testability of [ENT-CARD-1](SPEC.md#ent-card-1).** The spec tests load `http` but not
`frontend`. They check that the card file is served at its URL. The
declaration to the frontend is checked by a unit test of `card.py`, and by
the manual tests (the card is listed in "Add card").

## 12. Source tree

The tree follows the levels of [§3](#3-components): package / component / module. Each
component directory is a Python package (`__init__.py`, not shown).

```text
custom_components/adaptative_climate/
  __init__.py                interface: setup, unload, remove → ha/entry;
                             YAML at start → config/yaml_import
  config_flow.py             interface: exposes the flows of config/flows
  climate.py                 interface: platform setup → ha/views
  binary_sensor.py           interface: platform setup → ha/views
  switch.py                  interface: platform setup → ha/views
  const.py                   the domain name, shared by every package
  manifest.json, strings.json, translations/
  brand/                     icon of the integration, served by Home Assistant
                             (icon.png, icon@2x.png, dark_*; made by dev/brand/make_icon.py)
  frontend/                  the card file, built from <repo>/frontend (§11), not in git

  core/                      package: pure Python, no homeassistant import (ARCH-1)
    runtime/
      stimulus_queue.py      stimulus queue (ARCH-3)
      actor.py               frame of an actor: queues, steps, hooks (EXEC-1, ARCH-5)
      runtime.py             entry runtime: start order, stimulus handling,
                             loop guard (EXEC-3, EXEC-4, ARCH-11)
    model/
      events.py              the events of spec §1.1.2, §1.2.1, §1.3.1, §4.4
      values.py              modes and their order, settings, capabilities,
                             comparison of values (SRC-SET-4)
      entry_config.py        configuration model and its fingerprint (ARCH-10, §8)
      ports.py               the ports of §6
      problems.py            problem types, diff of the problems told (MON-SEND)
    source/
      source.py              source actor, data @S, problems of the source
      storage.py             Sdsm: stored data, restore, update,
                             removal confirmation (spec §1.2.2)
      state.py               Sstm (spec §1.2.3)
      confirmation.py        Smrc (spec §1.2.4)
      settings.py            Ssrm (spec §1.2.5)
    entity/                  one directory per function (ARCH-18)
      entity.py              AC entity actor, problems of the entity
      sending.py             expected / sent (ENT-SEND)
      stored.py              stored data of the entity (spec §1.3.6),
                             fingerprint check at start (§8)
      acstm/                 ACstm, state management (spec §1.3.2)
        state.py             AC.apply, AC.follow
      acmom/                 ACmom, mode management (spec §1.3.3, ARCH-17)
        mode.py              starts and stops the algorithm of the mode
        mono.py              mono-source algorithm (spec §1.3.3.2)
        bi.py                bi-source algorithm, wanted phase (spec §1.3.3.3)
      accam/                 ACcam, capabilities management (spec §1.3.4)
        capabilities.py      capabilities of the entity
      acsem/                 ACsem, settings management (spec §1.3.5)
        settings.py          entry point of the six parts below
        reference.py         reference temperature (spec §1.3.5.1)
        external_sensors.py  external sensors (spec §1.3.5.2)
        targets.py           temperature targets (spec §1.3.5.3)
        fan_swing.py         fan/swing values and memories (spec §1.3.5.4)
        humidity.py          reference humidity, target humidity (spec §1.3.5.5, ARCH-16)
        outside.py           outside temperature, forecast (spec §1.3.5.6, ARCH-19)
    monitoring/
      monitoring.py          monitoring actor (§4.3, spec §4)
      problem_lifecycle.py   Seen / Reported state machine of one problem (spec §4.4)

  ha/                        package: Home Assistant side
    entry/
      lifecycle.py           setup, unload, reload, delete of an entry (§8)
      host.py                runtime host: listeners, stimuli, tasks, view writes,
                             store saves (ARCH-3, ARCH-4, ARCH-8, ARCH-9)
    views/
      climate_view.py        the climate entity (ARCH-8, ENT-HA-1)
      monitoring_sensors.py  the two monitoring binary sensors (spec §4.1)
      outside_switch.py      the outside control switch (ENT-OUT-3)
    adapters/
      source_entity.py       source entity port
      sensors.py             temperature sensor, outside temperature sensor,
                             humidity sensor and external sensor ports
      timers.py              timer and clock ports (ARCH-7)
      store.py               store port (§7)
      repairs.py             Repairs port
      notify.py              logs and problem events
    frontend/
      card.py                serves the card file, declares it to the frontend (§11)

  config/                    package: configuration
    options/
      schema.py              options of spec §3.1: types, ranges, defaults
      checks.py              CFG-CHECK-1, shared by the UI and the YAML
      builder.py             builds the configuration model and its fingerprint (ARCH-10)
    flows/
      config_flow.py         config flow (UI)
      options_flow.py        options flow (UI)
    yaml_import/
      yaml_import.py         import and sync of the YAML entries (CFG-YAML)
```

The interface modules and `const.py`: [ARCH-20](#arch-20).

## 13. Traceability

| Spec | Component | Modules |
|---|---|---|
| [§1.1.2](SPEC.md#112-events-and-data) Events and data | `core/model` | `events.py`, `ports.py` |
| [§1.1.3](SPEC.md#113-execution-model) Execution model (EXEC) | `core/runtime`, `ha/entry` | `stimulus_queue.py`, `actor.py`, `runtime.py`; `host.py` |
| [§1.1.4](SPEC.md#114-end-of-an-entry) End of an entry (END) | `ha/entry`, `ha/adapters` | `lifecycle.py`, `host.py`; `store.py`, `timers.py` |
| [§1.2.2](SPEC.md#122-data-storage-management) Data storage management (SRC-DATA) | `core/source` | `storage.py` (`Sdsm`) |
| [§1.2.3](SPEC.md#123-state-management) State management (SRC-STATE, SRC-UNDISC, SRC-ON, SRC-UNUS) | `core/source` | `state.py` (`Sstm`) |
| [§1.2.4](SPEC.md#124-mode-request-confirmation) Mode request confirmation (SRC-REQ) | `core/source` | `confirmation.py` (`Smrc`) |
| [§1.2.5](SPEC.md#125-setting-request-management) Setting request management (SRC-SET) | `core/source` | `settings.py` (`Ssrm`) |
| [§1.3.2](SPEC.md#132-state-management) State management (ENT-STATE, ENT-SEND, ENT-INIT, ENT-OFF, ENT-ON, ENT-WAIT, ENT-NOSRC) | `core/entity` | `acstm/state.py` (`ACstm`), `sending.py` |
| [§1.3.3](SPEC.md#133-mode-management) Mode management (ENT-TYPE, ENT-MONO, ENT-PHASE, ENT-WANT) | `core/entity` | `acmom/mode.py` (`ACmom`), `acmom/mono.py`, `acmom/bi.py` ([ARCH-17](#arch-17)) |
| [§1.3.4](SPEC.md#134-capabilities-management) Capabilities management (ENT-CAP, ENT-HVAC, ENT-FEAT, ENT-STEP, ENT-RANGE, ENT-FAN) | `core/entity` | `accam/capabilities.py` (`ACcam`) |
| [§1.3.5](SPEC.md#135-settings-management) Settings management (ENT-SET) | `core/entity` | `acsem/settings.py` (`ACsem`) |
| [§1.3.5.1](SPEC.md#1351-reference-temperature) Reference temperature (ENT-REF) | `core/entity` | `acsem/reference.py` |
| [§1.3.5.2](SPEC.md#1352-external-sensors) External sensors (ENT-EXT) | `core/entity`, `ha/adapters` | `acsem/external_sensors.py`; `sensors.py` |
| [§1.3.5.3](SPEC.md#1353-temperature-targets) Temperature targets (ENT-TGT) | `core/entity` | `acsem/targets.py` |
| [§1.3.5.4](SPEC.md#1354-fan-and-swing-values) Fan and swing values (ENT-FANV) | `core/entity` | `acsem/fan_swing.py` |
| [§1.3.5.5](SPEC.md#1355-humidity) Humidity (ENT-HUM) | `core/entity`, `ha/adapters` | `acsem/humidity.py`, `accam/capabilities.py` ([ARCH-16](#arch-16)); `sensors.py` |
| [§1.3.5.6](SPEC.md#1356-outside-temperature) Outside temperature (ENT-OUT) | `core/entity`, `ha/adapters` | `acsem/outside.py` ([ARCH-19](#arch-19)); `sensors.py`, `timers.py` (clock) |
| [§1.3.6](SPEC.md#136-stored-data) Stored data (ENT-DATA) | `core/entity`, `ha/adapters` | `stored.py`; `store.py` |
| [§2](SPEC.md#2-entities-and-attributes) Entities and attributes (ENT-HA) | `ha/views` | `climate_view.py`, `monitoring_sensors.py`, `outside_switch.py` |
| [§2.4](SPEC.md#24-dashboard-card) Dashboard card (ENT-CARD) | `ha/frontend` | `card.py` |
| [§3](SPEC.md#3-configuration) Configuration (CFG) | `config/options`, `config/flows`, `config/yaml_import`, `core/model` | `schema.py`, `checks.py`, `builder.py`; `config_flow.py`, `options_flow.py`; `yaml_import.py`; `entry_config.py` |
| [§4.1](SPEC.md#41-monitoring-sensors) Monitoring sensors (MON-SENS) | `ha/views` | `monitoring_sensors.py` |
| [§4.2](SPEC.md#42-sources-monitoring_sources), [§4.3](SPEC.md#43-temperatures-monitoring_temperatures) Problems (MON-SRC, MON-TEMP) | `core/source`, `core/entity`, `core/model` | `source.py`; `entity.py`; `problems.py` |
| [§4.4](SPEC.md#44-problem-lifecycle-logs-and-events) Lifecycle (MON-SEND, MON-LIFE, MON-ROLE) | `core/monitoring`, `ha/adapters` | `monitoring.py`, `problem_lifecycle.py`; `notify.py` |
