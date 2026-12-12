# Adaptative Climate — Specification

Status: **agreed** (2026-12-12, after 4 reviews)

This spec follows the [spec standard](SPEC_STANDARD.md).

## Table of contents

- [0. Glossary](#0-glossary)
- [1. Overall behavior](#1-overall-behavior)
  - [1.1 Introduction](#11-introduction)
    - [1.1.1 Overview](#111-overview)
    - [1.1.2 Events and data](#112-events-and-data)
    - [1.1.3 Execution model](#113-execution-model)
    - [1.1.4 End of an entry](#114-end-of-an-entry)
  - [1.2 Source behavior](#12-source-behavior)
    - [1.2.1 Events](#121-events)
    - [1.2.2 Data storage management](#122-data-storage-management)
      - [1.2.2.1 Stored data](#1221-stored-data)
      - [1.2.2.2 Restore (at `HA=>S_start`)](#1222-restore-at-has_start)
      - [1.2.2.3 Update (on each change of the source entity)](#1223-update-on-each-change-of-the-source-entity)
    - [1.2.3 State management](#123-state-management)
      - [1.2.3.1 State machine](#1231-state-machine)
      - [1.2.3.2 UNDISCOVERED state](#1232-undiscovered-state)
      - [1.2.3.3 OFF state](#1233-off-state)
      - [1.2.3.4 ON(m) state](#1234-onm-state)
      - [1.2.3.5 UNUSABLE state](#1235-unusable-state)
    - [1.2.4 Mode request confirmation](#124-mode-request-confirmation)
    - [1.2.5 Setting request management](#125-setting-request-management)
  - [1.3 AC entity behavior](#13-ac-entity-behavior)
    - [1.3.1 Events](#131-events)
    - [1.3.2 State management](#132-state-management)
      - [1.3.2.1 State machine](#1321-state-machine)
      - [1.3.2.2 INIT state](#1322-init-state)
      - [1.3.2.3 OFF state](#1323-off-state)
      - [1.3.2.4 ON(m) state](#1324-onm-state)
      - [1.3.2.5 WAITING(m) state](#1325-waitingm-state)
      - [1.3.2.6 NO_SOURCE state](#1326-no_source-state)
    - [1.3.3 Mode management](#133-mode-management)
      - [1.3.3.1 Mode algorithms](#1331-mode-algorithms)
      - [1.3.3.2 Mono-source mode](#1332-mono-source-mode)
        - [1.3.3.2.1 Concepts](#13321-concepts)
        - [1.3.3.2.2 Algorithm](#13322-algorithm)
        - [1.3.3.2.3 Details](#13323-details)
      - [1.3.3.3 Bi-source mode](#1333-bi-source-mode)
        - [1.3.3.3.1 State machine](#13331-state-machine)
        - [1.3.3.3.2 Wanted phase](#13332-wanted-phase)
          - [1.3.3.3.2.1 Concepts](#133321-concepts)
          - [1.3.3.3.2.2 Algorithm](#133322-algorithm)
          - [1.3.3.3.2.3 Details](#133323-details)
    - [1.3.4 Capabilities management](#134-capabilities-management)
      - [1.3.4.1 Principle](#1341-principle)
      - [1.3.4.2 Modes listed](#1342-modes-listed)
      - [1.3.4.3 Temperature targets used by each mode](#1343-temperature-targets-used-by-each-mode)
      - [1.3.4.4 Temperature step](#1344-temperature-step)
      - [1.3.4.5 Range](#1345-range)
      - [1.3.4.6 Fan and swing](#1346-fan-and-swing)
    - [1.3.5 Settings management](#135-settings-management)
      - [1.3.5.1 Reference temperature](#1351-reference-temperature)
      - [1.3.5.2 External sensors](#1352-external-sensors)
      - [1.3.5.3 Temperature targets](#1353-temperature-targets)
      - [1.3.5.4 Fan and swing values](#1354-fan-and-swing-values)
      - [1.3.5.5 Humidity](#1355-humidity)
      - [1.3.5.6 Outside temperature](#1356-outside-temperature)
    - [1.3.6 Stored data](#136-stored-data)
- [2. Entities and attributes](#2-entities-and-attributes)
  - [2.1 Entities created](#21-entities-created)
  - [2.2 Attributes of the AC entity](#22-attributes-of-the-ac-entity)
  - [2.3 Home Assistant versions](#23-home-assistant-versions)
  - [2.4 Dashboard card](#24-dashboard-card)
- [3. Configuration](#3-configuration)
  - [3.1 Configuration parameters](#31-configuration-parameters)
    - [3.1.1 General](#311-general)
    - [3.1.2 Modes](#312-modes)
    - [3.1.3 Temperature readings](#313-temperature-readings)
    - [3.1.4 Timers and durations](#314-timers-and-durations)
    - [3.1.5 Monitoring](#315-monitoring)
    - [3.1.6 Temperature limits and gap](#316-temperature-limits-and-gap)
    - [3.1.7 Fan and swing](#317-fan-and-swing)
    - [3.1.8 Humidity](#318-humidity)
  - [3.2 YAML](#32-yaml)
  - [3.3 Checks](#33-checks)
- [4. Monitoring](#4-monitoring)
  - [4.1 Monitoring sensors](#41-monitoring-sensors)
  - [4.2 Sources (`monitoring_sources`)](#42-sources-monitoring_sources)
  - [4.3 Temperatures (`monitoring_temperatures`)](#43-temperatures-monitoring_temperatures)
  - [4.4 Problem lifecycle, logs and events](#44-problem-lifecycle-logs-and-events)
- [5. Sequence examples (informative)](#5-sequence-examples-informative)
  - [5.1 Mode change by the user](#51-mode-change-by-the-user)
  - [5.2 Takeover on the device](#52-takeover-on-the-device)
  - [5.3 The device shows its own value during the settle time](#53-the-device-shows-its-own-value-during-the-settle-time)
  - [5.4 Discovery of a mode](#54-discovery-of-a-mode)
  - [5.5 Bi-source `heat_cool`: a target change switches the phase](#55-bi-source-heat_cool-a-target-change-switches-the-phase)
  - [5.6 Restart, source entity already loaded](#56-restart-source-entity-already-loaded)
  - [5.7 Restart, source entity loaded later](#57-restart-source-entity-loaded-later)
  - [5.8 One update changes a capability and a target](#58-one-update-changes-a-capability-and-a-target)
  - [5.9 Mono-source `heat`: rest, then the device turned back on](#59-mono-source-heat-rest-then-the-device-turned-back-on)
- [6. Retired rules (informative)](#6-retired-rules-informative)

## 0. Glossary

The spec uses each of these words with this meaning only, and one word
per notion. The rules are in the sections cited.

**Actors and objects**

| Term | Meaning |
|---|---|
| **Entry** | A config entry of Adaptative Climate: one AC entity, its sources and its monitoring ([§1.1.1](#111-overview)). |
| **AC entity** | The Adaptative Climate `climate` entity, one per entry ([§1.3](#13-ac-entity-behavior)). Not the other entities of the entry, the monitoring sensors and the outside control switch ([§2.1](#21-entities-created)). |
| **Source entity** | A `climate` entity of Home Assistant configured for a mode (`<mode>_entity`). One source entity can serve several modes. |
| **Device** | The appliance behind a source entity (heater, AC unit, heat pump...), with its own remote or app. |
| **Source** | The local object that follows one source entity, one per source entity, with four functions ([§1.2](#12-source-behavior)). It carries out the requests of the AC entity, which never talks to a source entity directly. |
| **Temperature sensor** | The optional sensor `temperature_sensor` ([§3.1.3](#313-temperature-readings)), actor `T`. |
| **Humidity sensor** | The optional sensor `humidity_sensor` ([§3.1.8](#318-humidity)), actor `H`. |
| **External sensor entity** | A `number` / `input_number` entity of a device (`<mode>_external_sensor`, [CFG-SENS-2](#cfg-sens-2)), to which the AC entity writes the value of the temperature sensor ([§1.3.5.2](#1352-external-sensors)). |
| **Monitoring** | One per entry ([§4](#4-monitoring)), actor `M`. The sources and the AC entity tell it their **problems**; it reports a problem once it lasted its delay. |

**States and availability**

| Term | Meaning |
|---|---|
| **Usable** | Said of an entity of Home Assistant (source entity, external sensor entity): it exists, and its state is not `unavailable` / `unknown`. |
| **`unavailable`** | Always the Home Assistant state: of a source entity (not usable), or of the AC entity in `INIT` and `NO_SOURCE` ([ENT-INIT-3](#ent-init-3), [ENT-NOSRC-2](#ent-nosrc-2)). |
| **Discovered** | Seen once on the source entity, and stored ([§1.2.2](#122-data-storage-management)). A **source** is discovered once its `hvac_modes` is known, restored or read ([SRC-DATA-3](#src-data-3)); before, it is `UNDISCOVERED`. A **mode** of a source is discovered once the source entity has run in it: its capabilities are read ([SRC-DATA-1](#src-data-1), [ENT-CAP-3](#ent-cap-3)). A **capability** (a fan/swing setting) is discovered once its mode is discovered and the source declares it there, an **option** once it is among the options read for a discovered mode ([ENT-FAN-4](#ent-fan-4)). The **discovery** is that first time. |
| **Provisional capabilities** | What a source entity shows now, whatever its mode (`off` included): its features, range, temperature step and options, read as the capabilities of its modes not discovered yet, until their discovery ([SRC-DATA-13](#src-data-13), [ENT-CAP-4](#ent-cap-4)). Never stored, never used to send. |
| **Available** | Said of a source: in `OFF` or `ON(x)`, neither `UNDISCOVERED` nor `UNUSABLE` (read in `state@S`). It **becomes available** when it enters `OFF` or `ON(x)` from `UNUSABLE` (`S=>AC_usable`) or from `UNDISCOVERED` (`S=>AC_off`, [SRC-STATE-8](#src-state-8)). **No source available**: every source is `UNUSABLE` or `UNDISCOVERED`. Said of a mode: its source is available ([ENT-HVAC-2](#ent-hvac-2); bi-source: one phase source is enough, [ENT-TYPE-4](#ent-type-4)). Never said of an entity of Home Assistant: see usable and `unavailable`. |

**Modes and sources**

| Term | Meaning |
|---|---|
| **Mode order** | The order of the HVAC modes in Home Assistant (`HVACMode`): `off`, `heat`, `cool`, `heat_cool`, `auto`, `dry`, `fan_only`. The **first configured mode** is the first mode configured in that order (`off` excepted). |
| **Mono-source**, **bi-source** | A mode is mono-source with one source of its own, or bi-source with two, one per phase: `heat_cool` without `heat_cool_entity`, with `heat_entity` and `cool_entity` ([§1.3.3.1](#1331-mode-algorithms)). Set by the configuration only ([CFG-MODE-3](#cfg-mode-3), [ENT-TYPE-1](#ent-type-1)). |
| **Phase** | A half of a bi-source `heat_cool`: `heat` or `cool`, one running at a time ([§1.3.3.3](#1333-bi-source-mode)). The **phase source** of `heat` is the **heat source** (`heat_entity`), the one of `cool` the **cool source** (`cool_entity`); both can be the same source entity. The **current phase** `p` is the one the mode management has chosen, `p'` the other one. In a phase, its source is handled as in the mode of the same name ([ENT-TGT-8](#ent-tgt-8)). |
| **Source of `m`** | The source configured for the mode `m` of the AC entity. For a bi-source `heat_cool`, its two phase sources: "source of `m` available" then means one of them ([ENT-STATE-7](#ent-state-7)). |
| **Current mode** | The mode `m` of the AC entity in `ON(m)` and `WAITING(m)`. |
| **Active source** | The source of the current mode; for a bi-source `heat_cool`, the source of the current phase. None in `OFF`. |
| **Running source** | The active source in `ON(x)`. |
| **Resting source** | The active source in `OFF`, put at rest by the mode management (`AC.rest`, [ENT-TYPE-6](#ent-type-6)). |
| **Foreign source** | A source in `ON(x)` that is not the active source. A source turned on in a mode it serves is not one: it becomes the active source (takeover, [ENT-STATE-5](#ent-state-5)). |
| **Stored mode** | The mode of the AC entity (`off` or `m`) in its stored data ([ENT-STATE-1](#ent-state-1)): the choice `resume` goes back to it. |
| **Last used mode** | The mode of the last `ON(m)` of the AC entity, stored ([ENT-STATE-2](#ent-state-2)). Its source is the **last used source** ([ENT-REF-2](#ent-ref-2)). |
| **Source mode** | The HVAC mode sent to a source: the mode, or the phase of a bi-source `heat_cool` ([§1.3.3.1](#1331-mode-algorithms)). |
| **Served modes** | The modes of the AC entity a source entity is configured for, known by the AC entity. The source gets its **served source modes** (the source mode of each) at its creation, only to judge whether it is `UNUSABLE` ([§1.2.3.5](#1235-unusable-state)). |
| **Served**, **foreign** (mode) | A mode a source entity runs is **served** when it is one of its served modes, **foreign** otherwise: set on the device, or `heat_cool` on a phase source of a bi-source `heat_cool`, which has no source of its own ([ENT-TYPE-5](#ent-type-5)). It depends on the configuration only, not on the current mode: `S=>AC_on(x)` is served when `S` is the source of `x`. What the AC entity does with a foreign mode: [ENT-STATE-5](#ent-state-5). |

**Settings and temperatures**

| Term | Meaning |
|---|---|
| **Settings** | The temperature targets, the target humidity and the fan/swing values (`s` in `U=>AC_set_settings(s)`, `AC=>S_settings(s)`, `S=>AC_settings(s)`). |
| **Temperature target** | A target the AC entity keeps: **low** and **high** (a pair: low to heat, high to cool), **T** (single target). Each mode uses some of them ([§1.3.4.3](#1343-temperature-targets-used-by-each-mode)). "Target" alone is a temperature target. |
| **Fan/swing** | The three settings `fan_mode`, `swing_mode` and `swing_horizontal_mode`, handled the same way ([§1.3.4.6](#1346-fan-and-swing), [§1.3.5.4](#1354-fan-and-swing-values)). Their **options** are the values a source offers for one of them in a mode (`fan_modes`, `swing_modes`, `swing_horizontal_modes`). |
| **Capability** | A capability attribute of a source entity (Home Assistant `capability_attributes` of `climate`), or `supported_features`, stored by the source ([§1.2.2](#122-data-storage-management)). Managed: `hvac_modes` (per source); `supported_features`, `min_temp`, `max_temp`, `target_temp_step`, `fan_modes`, `swing_modes`, `swing_horizontal_modes` (per source and mode); the **humidity capabilities**: the feature `TARGET_HUMIDITY`, `min_humidity`, `max_humidity`, `target_humidity_step` (per source, [SRC-DATA-14](#src-data-14)). Not managed for now: `preset_modes`. |
| **Reference temperature** | The temperature the AC entity regulates on: the temperature sensor (`temperature_sensor`) when it has a valid value, else the readings of the sources ([§1.3.5.1](#1351-reference-temperature)). |
| **Target humidity** | The one humidity target the AC entity keeps for all its modes ([§1.3.5.5](#1355-humidity)). |
| **Reference humidity** | The humidity the AC entity shows as its current humidity: the humidity sensor (`humidity_sensor`) when it has a valid value, else the humidity read from the sources, as `humidity_reference` says ([ENT-HUM-1](#ent-hum-1), [ENT-HUM-2](#ent-hum-2)). |
| **Reading** | The **reading of a source**: its current temperature (`temperature@S`) minus the offset of the mode it serves ([ENT-REF-5](#ent-ref-5)). A **new reading** is an event that can change the wanted phase ([ENT-PHASE-2](#ent-phase-2)). |
| **Offset** | How much warmer than the reference temperature a source reads (`<mode>_offset`, [CFG-SENS-1](#cfg-sens-1)). What the AC entity reads from a source is taken minus the offset, what it sends plus the offset. |
| **Temperature step**, **humidity step** | The step of the temperature targets: of a source in a mode (`target_temp_step`), of the AC entity ([ENT-STEP-1](#ent-step-1)). The humidity step is the one of the target humidity ([ENT-HUM-7](#ent-hum-7)). Not the step of an actor (below). |

**Requests and takeovers**

| Term | Meaning |
|---|---|
| **Request** | A mode request: the AC entity asks a source to put its source entity in `r`, an HVAC mode or `off` (`AC=>S_request(r)`); `r` is the **state asked**. "Request" alone is a mode request. |
| **Setting request** | The AC entity gives settings to a source (`AC=>S_settings(s)`). The source keeps them, and sends them to its source entity ([§1.2.5](#125-setting-request-management)). |
| **User request** | A call of the user on the AC entity (card, service, automation): `U=>AC_set_mode`, `U=>AC_set_settings`. |
| **Mode request confirmation** | The function of a source that sends the state asked to its source entity and checks that it is shown, with retries ([§1.2.4](#124-mode-request-confirmation)). It is **running** in `CONFIRMING(r)` and `RETRY_WAIT(r)`. The source entity is **out of sync** from a confirm timeout where `r` is not shown ([SRC-REQ-9](#src-req-9)). |
| **Settle time** | `SETTLE`: for `settle_timer` after a mode entered at the request of Home Assistant, or a return from `UNUSABLE`, the source ignores the values its source entity shows for the kept settings ([SRC-SET-13](#src-set-13)). |
| **Takeover** | A change made directly on a source entity (remote, app), of its mode or of a setting, that the AC entity follows: **the source wins**. Which changes are takeovers: [SRC-STATE-5](#src-state-5) (mode), [SRC-SET-11](#src-set-11) (setting); how the AC entity follows them: [ENT-STATE-5](#ent-state-5), [ENT-TGT-9](#ent-tgt-9), [ENT-FANV-4](#ent-fanv-4). |
| **Resynchronization** | At start, and when a source comes back from `UNUSABLE`, **Home Assistant wins**: the stored state and the kept settings are sent to the source entity, whatever was changed on the device meanwhile ([SRC-STATE-10](#src-state-10)). |
| **Removal confirmation** | A value or an item no longer shown by a source entity stays stored for `removal_confirmation_timer` before it is removed ([SRC-DATA-10](#src-data-10)). |

**Data and memory**

| Term | Meaning |
|---|---|
| **Stored** | The **stored data** of an actor is what survives restarts, in the storage of Home Assistant: for a source, its state, `hvac_modes`, capabilities, `low_high_seen` and kept settings ([§1.2.2.1](#1221-stored-data)); for the AC entity, its mode, last used mode, phase, temperature targets, target humidity and fan/swing memory ([§1.3.6](#136-stored-data)). The **stored** value of something is its value there (stored state, stored mode, stored phase). `save` writes the stored data; **saved across restarts** means part of it. |
| **Kept** | Said of the settings an actor holds as the reference it imposes: the temperature targets and the target humidity of the AC entity ([ENT-TGT-1](#ent-tgt-1), [ENT-HUM-8](#ent-hum-8)), and the **kept settings** of a source ([SRC-SET-1](#src-set-1)). They are stored. |
| **Memory**, **remembered** | The fan/swing values the AC entity holds for each mode ([ENT-FANV-1](#ent-fanv-1)): a mode has a memory of its own, or a **shared memory** with the other **synchronized modes** (`sync_modes`) or with the other phase (`bi_source_sync`), which holds only their **shared options** ([ENT-FAN-6](#ent-fan-6), [ENT-FAN-8](#ent-fan-8)). A value in a memory is **remembered**; a memory with no value for a setting is **empty** ([ENT-FANV-5](#ent-fanv-5)). The memory is stored. |
| **Data** | `name@X`: a value an actor makes readable to another, read when needed ([§1.1.2](#112-events-and-data)). Not to be confused with the stored data. |

**Execution**

| Term | Meaning |
|---|---|
| **Actor** | The AC entity, each source, and the monitoring: each one handles its own events, one at a time ([§1.1.3](#113-execution-model)). |
| **Function** | A part of an actor, with its own abbreviation: `Sdsm`, `Sstm`, `Smrc`, `Ssrm` for a source, `ACstm`, `ACmom`, `ACcam`, `ACsem` for the AC entity ([§1.1.2](#112-events-and-data)). The monitoring has none. |
| **Stimulus** | What comes from outside the entry (its start, its unload, a change of an entity it watches, a user request, the end of a timer), handled to the end before the next one ([EXEC-3](#exec-3)). |
| **Step** | The handling of one event of its external queue, then of its internal queue until it is empty ([EXEC-1](#exec-1)). Not the temperature step. |

Diagram notation: UML state diagrams (run-to-completion semantics: each
state machine handles one event at a time, to the end; how the events are
queued: [§1.1.3](#113-execution-model)), transitions written as the
[spec standard](SPEC_STANDARD.md#6-diagrams-and-mock-ups) says. A
reaction that does not change the state is written in the box of the
state, in the same form (UML internal transition). An event that the
current state handles neither way is ignored by that machine; the other
functions of the actor still get it ([EXEC-1](#exec-1)). Events are named as in
[§1.1.2](#112-events-and-data). Activities:

- sending an event: its name (`S=>AC_off`, `AC=>S_request(r)`...);
- **composite activity** `X.name`, defined once by its owner `X` and
  reused: `AC.apply(m)`, `AC.apply(off)`, `AC.follow(S)` ([§1.3.2.1](#1321-state-machine)),
  `AC.apply(p)` ([§1.3.3.3](#1333-bi-source-mode)), `AC.run`, `AC.rest` ([ENT-TYPE-6](#ent-type-6)); a computation of the owner is written the
  same way (`AC.wanted`, [§1.3.3.3.2](#13332-wanted-phase));
- **elementary action** on the data of the machine where it is written,
  without prefix: `start T`, `cancel T`, `restart T` (a timer `T` of that
  machine), `x ← v`, `store x`, `save` (write the stored data), `log`
  (at warning level unless said otherwise).

## 1. Overall behavior

### 1.1 Introduction

#### 1.1.1 Overview

```mermaid
flowchart LR
    U["User<br/>(card, automations)"]
    T["Temperature sensor<br/>(temperature_sensor)"]
    subgraph INT["Adaptative Climate integration (one config entry)"]
        AC["AC entity<br/>climate.living_room"]
        S1["Source<br/>climate.heater"]
        S2["Source<br/>climate.ac"]
        M["Monitoring<br/>binary_sensor.living_room_monitoring_*"]
    end
    subgraph HA["Home Assistant climate entities"]
        E1["Source entity<br/>climate.heater"]
        E2["Source entity<br/>climate.ac"]
    end
    XS["External sensor entity<br/>number.heater_external_temp"]
    U -- "mode, targets, fan/swing" --> AC
    T -- "T=>AC events" --> AC
    AC -- "AC=>S_request(r)" --> S1
    AC -- "AC=>S_request(r)" --> S2
    S1 -- "source events, data" --> AC
    S2 -- "source events, data" --> AC
    AC -- "problems" --> M
    S1 -- "problems" --> M
    S2 -- "problems" --> M
    AC -- "AC=>XS_set_value(v)" --> XS
    XS -- "XS=>AC events, data" --> AC
    S1 -- "S=>SE events (service calls)" --> E1
    S2 -- "S=>SE events (service calls)" --> E2
    E1 -- "SE=>S events (state changes)" --> S1
    E2 -- "SE=>S events (state changes)" --> S2
```

- **AC entity**: the Adaptative Climate `climate` entity seen by the user.
  It decides the mode and drives its sources ([§1.3](#13-ac-entity-behavior)).
- **Source**: one local object per source entity ([§1.2](#12-source-behavior)). It follows its
  source entity, stores its data, and carries out the requests of the AC
  entity. The AC entity never talks to a source entity directly.
- **Source entity**: a `climate` entity of Home Assistant (heater, AC,
  heat pump...), configured for one or more modes of the AC entity.
- **Temperature sensor**: the optional sensor giving the reference temperature (`temperature_sensor`,
  [§3.1.3](#313-temperature-readings)).
- **External sensor entity**: an optional `number` / `input_number`
  entity of a source device (`<mode>_external_sensor`, [CFG-SENS-2](#cfg-sens-2)), to which
  the AC entity writes the value of the temperature sensor ([§1.3.5.2](#1352-external-sensors)).
- **Monitoring**: one per config entry ([§4](#4-monitoring)). The sources and the AC
  entity tell it their problems; it reports them on two binary sensors,
  in the logs and with events. It sends nothing back: nothing depends on
  it.

#### 1.1.2 Events and data

Two kinds of exchanges:

- **Event** `X=>Y_name`: sent by `X` to `Y`, it triggers something in `Y`
  (a transition, a reaction). `X` and `Y`: `HA` Home Assistant, `U`
  user, `T` temperature sensor, `O` outside temperature sensor, `H` humidity sensor, `AC` AC entity, `S` source, `SE` source
  entity, `XS` external sensor entity, `M` monitoring. Example:
  `AC=>S_request(r)`. An event sent to `S` or `AC` reaches all its
  functions ([EXEC-1](#exec-1)).
  - Between two functions of the same source, `X` and `Y` name the
    functions: `Sdsm` data storage management ([§1.2.2](#122-data-storage-management)), `Sstm` state
    management ([§1.2.3](#123-state-management)), `Smrc` mode request confirmation ([§1.2.4](#124-mode-request-confirmation)), `Ssrm`
    setting request management ([§1.2.5](#125-setting-request-management)). Example: `Sstm=>Smrc_send(r)`.
  - Between two functions of the AC entity, the same way: `ACstm` state
    management ([§1.3.2](#132-state-management)), `ACmom` mode management ([§1.3.3](#133-mode-management)), `ACcam`
    capabilities management ([§1.3.4](#134-capabilities-management)), `ACsem` settings management
    ([§1.3.5](#135-settings-management)). Example: `ACsem=>ACmom_targets_changed`.
  - `Sx` as `Y`: an event sent to several functions of the source; the
    table of [§1.2.1](#121-events) names them. Example: `Sdsm=>Sx_served_mode_lost`.
  - **Timer** `X_name_timeout`: the end of a timer of `X`, an event of
    `X` to itself. Example: `Smrc_confirm_timeout`.
  - `*` stands for several events with the same beginning: `S=>SE_set_*`
    (the service calls that send settings), `S=>AC_*` (every event of a
    source to the AC entity). `X` as sender stands for any sender the table
    allows: `X=>M_up(p)` is `S=>M_up(p)` or `AC=>M_up(p)`.
- **Data** `name@X`: a value that `X` makes readable. Example:
  `action@S`, the action of the source `S`.

Rules of the exchanges:

- **EVT-1**<a id="evt-1"></a> Every event is **asynchronous**: the sender waits neither for
  its handling nor for an answer. An answer, if any, is another event. The
  service calls are not waited for either:
  - a call to a source entity (`S=>SE_*`): its error comes back as
    `SE=>S_call_failed(c)`, its effect as a change of the source entity
    (`SE=>S_off`, `SE=>S_on(m)`, `SE=>S_attributes`);
  - a write to an external sensor entity (`AC=>XS_set_value(v)`): its
    error comes back as `XS=>AC_call_failed`.
- **EVT-2**<a id="evt-2"></a> There is no other kind of event: a condition is written as a
  guard on events, and a function that must tell another one something
  sends it a named event.
- **EVT-3**<a id="evt-3"></a> A data item is read by naming it, when the reader needs it:
  reading triggers nothing, and nothing is sent.

Between Home Assistant and the actors:

| Event | From → To | Meaning |
|---|---|---|
| `HA=>AC_start` | Home Assistant → AC entity | The config entry is set up (Home Assistant starts, the entry is reloaded): the AC entity starts in `INIT` ([ENT-INIT-1](#ent-init-1)), before its sources ([EXEC-4](#exec-4)). |
| `HA=>S_start` | Home Assistant → source | The config entry is set up: the source restores its stored data ([SRC-DATA-4](#src-data-4)), and its setting request management starts ([§1.2.5](#125-setting-request-management)). |
| `HA=>M_start` | Home Assistant → monitoring | The config entry is set up: the monitoring starts with no problem ([MON-SEND-3](#mon-send-3)). |
| `HA=>AC_unload`, `HA=>S_unload`, `HA=>M_unload` | Home Assistant → AC entity, source, monitoring | The config entry unloads (Home Assistant stops, the entry is reloaded or disabled, before a deletion): the actor stops at once ([END-1](#end-1)). |

Between the user and the AC entity:

| Event | From → To | Meaning |
|---|---|---|
| `U=>AC_set_mode(m)` | user → AC entity | A user request for the mode `m` (`off` included): card, `set_hvac_mode`, `turn_on` (last used mode), `turn_off` ([ENT-STATE-4](#ent-state-4), [ENT-STATE-8](#ent-state-8)). |
| `U=>AC_set_settings(s)` | user → AC entity | A user request for the settings `s`: temperature targets (`set_temperature`), target humidity (`set_humidity`), fan, swing, horizontal swing ([ENT-SET-1](#ent-set-1)). |
| `U=>AC_set_outside_control(c)` | user → AC entity | The outside control switch turned on or off ([ENT-OUT-3](#ent-out-3)). |

Between the temperature sensor and the AC entity:

| Event | From → To | Meaning |
|---|---|---|
| `T=>AC_temperature(t)` | temperature sensor → AC entity | The value of the temperature sensor changed: `t` is the new value (`temperature@T`), or `None` when it is no longer valid ([ENT-REF-7](#ent-ref-7), [ENT-EXT-1](#ent-ext-1), [ENT-EXT-5](#ent-ext-5)). |

Data the temperature sensor makes readable to the AC entity:

| Data | Content |
|---|---|
| `temperature@T` | The value of the temperature sensor now, converted to the unit of Home Assistant (a sensor without unit is read in that unit); `None` when it is not valid (`unavailable`, `unknown`, not a number, infinite, a unit that is not a temperature, [CFG-SENS-6](#cfg-sens-6)). A change is reported by `T=>AC_temperature(t)`. |

Between the outside temperature sensor and the AC entity:

| Event | From → To | Meaning |
|---|---|---|
| `O=>AC_temperature(t)` | outside temperature sensor → AC entity | The value of the outside temperature sensor changed: `t` is the new value (`temperature@O`), or `None` when it is no longer valid ([ENT-OUT-4](#ent-out-4)). |
| `AC=>O_get_forecast` | AC entity → outside temperature sensor | For a weather entity: asks for its hourly forecast, with the action `weather.get_forecasts` (type `hourly`) ([ENT-OUT-2](#ent-out-2)). |
| `O=>AC_forecast(f)` | outside temperature sensor → AC entity | The answer to `AC=>O_get_forecast`: `f` is the hourly forecast, a list of times with a temperature, converted as `temperature@O`; empty when the action fails. |

Data the outside temperature sensor makes readable to the AC entity:

| Data | Content |
|---|---|
| `temperature@O` | As `temperature@T`, for `outside_temperature_sensor`. For a weather entity, its attribute `temperature`, in its `temperature_unit`. A change is reported by `O=>AC_temperature(t)`. |

Between the humidity sensor and the AC entity:

| Event | From → To | Meaning |
|---|---|---|
| `H=>AC_humidity(h)` | humidity sensor → AC entity | The value of the humidity sensor changed: `h` is the new value (`humidity@H`), or `None` when it is no longer valid ([ENT-HUM-4](#ent-hum-4)). |

Data the humidity sensor makes readable to the AC entity:

| Data | Content |
|---|---|
| `humidity@H` | The value of the humidity sensor now, in %; `None` when it is not valid (`unavailable`, `unknown`, not a number, a unit that is not `%`, [CFG-HUM-1](#cfg-hum-1)). A change is reported by `H=>AC_humidity(h)`. |

Between the AC entity and a source:

| Event | From → To | Meaning |
|---|---|---|
| `AC=>S_request(r)` | AC entity → source | A request ([§0](#0-glossary)): put the source entity in `r`, an HVAC mode or `off` ([SRC-STATE-2](#src-state-2) to [SRC-STATE-4](#src-state-4)). |
| `AC=>S_settings(s)` | AC entity → source | A setting request ([§0](#0-glossary)): the settings `s` (targets, fan/swing) for the source entity, kept and sent by the setting request management ([SRC-SET-1](#src-set-1), [SRC-SET-2](#src-set-2)). |
| `S=>AC_settings(s)` | source → AC entity | Settings `s` taken from the source entity, adopted by the AC entity ([ENT-SET-2](#ent-set-2)): changed on it in `ACTIVE` (takeover), or shown after a mode change made on it ([SRC-SET-15](#src-set-15)); in `SETTLE`, the fan/swing values without kept value ([SRC-SET-12](#src-set-12)). |
| `S=>AC_temperature(t)` | source → AC entity | The current temperature of the source entity changed: `t` is the new value (`temperature@S`), or `None` when it is no longer shown ([SRC-STATE-11](#src-state-11)). |
| `S=>AC_humidity(h)` | source → AC entity | The current humidity of the source entity changed: `h` is the new value (`humidity@S`), or `None` when it is no longer shown ([SRC-STATE-11](#src-state-11)). |
| `S=>AC_capabilities` | source → AC entity | The stored capabilities of the source changed, or were read for the first time when the source is discovered ([SRC-DATA-12](#src-data-12)): the AC entity reads them again (`capabilities@S`, [ENT-CAP-7](#ent-cap-7)). |
| `S=>AC_action(a)` | source → AC entity | The `hvac_action` `a` of the source entity changed ([SRC-STATE-12](#src-state-12), [ENT-ON-2](#ent-on-2)). |
| `S=>AC_undiscovered` | source → AC entity | The source enters `UNDISCOVERED`, as its first state ([SRC-STATE-1](#src-state-1)). |
| `S=>AC_off` | source → AC entity | The source enters `OFF`: its first state ([SRC-STATE-1](#src-state-1)), its discovery ([SRC-STATE-8](#src-state-8)), or a change made on the source entity (takeover, [SRC-STATE-5](#src-state-5)). Never after a request of the AC entity ([SRC-STATE-3](#src-state-3)). |
| `S=>AC_on(m)` | source → AC entity | The source enters `ON(m)`: its first state ([SRC-STATE-1](#src-state-1)), or a change made on the source entity (takeover, [SRC-STATE-5](#src-state-5)). Never after a request of the AC entity ([SRC-STATE-3](#src-state-3)). |
| `S=>AC_unusable` | source → AC entity | The source enters `UNUSABLE` ([SRC-STATE-1](#src-state-1), [SRC-STATE-6](#src-state-6), [SRC-STATE-8](#src-state-8)). |
| `S=>AC_usable` | source → AC entity | The source leaves `UNUSABLE`: it goes back to its stored state, read in `state@S` ([SRC-STATE-7](#src-state-7)). |

Between a source and its source entity:

| Event | From → To | Meaning |
|---|---|---|
| `S=>SE_set_hvac_mode(r)` | source → source entity | Service call `climate.set_hvac_mode` carrying out a request, made by the mode request confirmation ([§1.2.4](#124-mode-request-confirmation)). |
| `S=>SE_set_temperature(t)`, `S=>SE_set_humidity(h)`, `S=>SE_set_fan_mode(f)`, `S=>SE_set_swing_mode(w)`, `S=>SE_set_swing_horizontal_mode(h)` | source → source entity | Service calls sending the settings to the source entity, one per setting, made by the setting request management (`Ssrm.send`, [§1.2.5](#125-setting-request-management)). |
| `SE=>S_off` | source entity → source | The source entity changed to `off`, or appeared in Home Assistant as `off`. |
| `SE=>S_on(m)` | source entity → source | The source entity changed to the HVAC mode `m`, or appeared in Home Assistant in `m`. |
| `SE=>S_unavailable` | source entity → source | The source entity changed to `unavailable`, or was removed from Home Assistant. |
| `SE=>S_unknown` | source entity → source | The source entity changed to `unknown`. |
| `SE=>S_attributes` | source entity → source | Only attributes of the source entity changed (its state stays the same). |
| `SE=>S_call_failed(c)` | source entity → source | The service call `c` (`S=>SE_set_hvac_mode`, `S=>SE_set_*`) returned an error ([SRC-REQ-3](#src-req-3), [SRC-SET-7](#src-set-7)). |

Between the AC entity and an external sensor entity (one `XS` per
external sensor entity, [§1.3.5.2](#1352-external-sensors)):

| Event | From → To | Meaning |
|---|---|---|
| `AC=>XS_set_value(v)` | AC entity → external sensor entity | Service call `number.set_value` / `input_number.set_value` writing the value `v` of the temperature sensor ([ENT-EXT-1](#ent-ext-1), [ENT-EXT-4](#ent-ext-4), [ENT-EXT-6](#ent-ext-6)). |
| `XS=>AC_usable` | external sensor entity → AC entity | The external sensor entity becomes usable: it appears in Home Assistant, or leaves `unavailable` / `unknown` ([ENT-EXT-6](#ent-ext-6)). |
| `XS=>AC_call_failed` | external sensor entity → AC entity | The call `AC=>XS_set_value(v)` returned an error ([ENT-EXT-2](#ent-ext-2)). |

Data an external sensor entity makes readable to the AC entity:

| Data | Content |
|---|---|
| `attributes@XS` | The unit (`unit_of_measurement`), the temperature step, the minimum and the maximum of the external sensor entity now; `None` when it is not usable (missing in Home Assistant, `unavailable`, `unknown`). Not stored. |

Data a source makes readable to the AC entity:

| Data | Content |
|---|---|
| `state@S` | The state of the source now ([§1.2.3.1](#1231-state-machine)): `UNDISCOVERED`, `OFF`, `ON(m)` or `UNUSABLE`. In `UNUSABLE`, also its stored state (`OFF` or `ON(m)`): the state it goes back to ([SRC-STATE-7](#src-state-7)). A change of state is reported by `S=>AC_undiscovered`, `S=>AC_off`, `S=>AC_on(m)`, `S=>AC_unusable`, `S=>AC_usable`. The stored state in `UNUSABLE` changes only on a request of the AC entity ([SRC-STATE-4](#src-state-4)): nothing is reported. |
| `capabilities@S` | The stored capabilities of the source ([§1.2.2](#122-data-storage-management)), whatever its state, and its provisional and held capabilities ([SRC-DATA-13](#src-data-13), not stored). A change is reported by `S=>AC_capabilities`. |
| `temperature@S` | The current temperature the source entity shows now (`current_temperature`), as read (the AC entity removes the offset, [CFG-SENS-1](#cfg-sens-1)); `None` when it shows none, and when the source is `UNDISCOVERED` or `UNUSABLE`, whatever the reason (served mode not offered included, [SRC-UNUS-2](#src-unus-2)). Not stored. A change is reported by `S=>AC_temperature(t)`. |
| `humidity@S` | The current humidity the source entity shows now (`current_humidity`), in %; `None` when it shows none, and when the source is `UNDISCOVERED` or `UNUSABLE`, whatever the reason. Not stored. A change is reported by `S=>AC_humidity(h)`. |
| `action@S` | The `hvac_action` the source entity shows now; `None` when it has none, and when the source is `UNDISCOVERED` or `UNUSABLE`, whatever the reason. Not stored ([SRC-STATE-12](#src-state-12)). A change is reported by `S=>AC_action(a)`. |
| `settings@S` | The settings the source entity shows now, in `OFF` and `ON(m)`: `temperature`, `target_temp_low`, `target_temp_high`, `humidity`, `fan_mode`, `swing_mode`, `swing_horizontal_mode`, as read (the AC entity removes the offset, [CFG-SENS-1](#cfg-sens-1)); `None` for each one it does not show, all `None` when the source is `UNDISCOVERED` or `UNUSABLE`, whatever the reason. Not stored. |

Between a source or the AC entity and the monitoring:

| Event | From → To | Meaning |
|---|---|---|
| `S=>M_up(p)`, `AC=>M_up(p)` | source or AC entity → monitoring | The problem `p` began ([MON-SEND-1](#mon-send-1), [MON-SEND-2](#mon-send-2)). |
| `S=>M_down(p)`, `AC=>M_down(p)` | source or AC entity → monitoring | The problem `p` ended ([MON-SEND-1](#mon-send-1)). |

The monitoring reads no data, and makes none readable: what it shows is
for Home Assistant ([MON-ROLE-1](#mon-role-1)).

Settings (targets, target humidity, fan/swing): [§1.2.5](#125-setting-request-management).

#### 1.1.3 Execution model

How the events are queued and handled. The AC entity, each source and the
monitoring are **actors**: each one handles its own events, one at a
time.

- **EXEC-1**<a id="exec-1"></a> Each source, and the AC entity, is an actor with two queues,
  both first in, first out:
  - an **external queue**: the events from the other actors, Home
    Assistant, the user, the temperature sensor, the source entity, the
    external sensor entities and its own timers;
  - an **internal queue**: the events between its own functions.

  It handles them by **steps**:
  - a step starts with an event of the external queue. The event is given
    to every function of the actor, before any internal event it causes.
    In a source, the data storage management gets it first. Each function
    judges it in the state it was in when the event arrived;
  - then the internal queue is emptied, in the order of emission. The
    internal events emitted meanwhile are added at the end;
  - the internal queue of an actor is empty before its next external
    event. The internal queue of another actor does not block it;
  - a step is not interrupted: no other actor handles anything meanwhile.
    The events an actor sends to another one wait in the external queue
    of that one, until the end of the step.

  The monitoring ([§4](#4-monitoring)) has no functions, so no internal queue. When it
  handles its events changes nothing for the other actors ([MON-ROLE-1](#mon-role-1)).

  There is no thread: everything runs in the event loop of Home
  Assistant, with no wait (`await`) during a step.
- **EXEC-2**<a id="exec-2"></a> Order per sender: the events of one sender reach the
  external queue of an actor in the order they were sent. Nothing else is
  guaranteed between two senders.
- **EXEC-3**<a id="exec-3"></a> One stimulus at a time, whatever its origin. A **stimulus**
  comes from outside the config entry:
  - its start or its unload;
  - a change of state of one of its source entities, of the temperature
    sensor or of an external sensor entity;
  - a service call on the AC entity;
  - the end of a timer.

  The entry handles each stimulus to the end: the queues of all its
  actors are emptied before the next stimulus.
  - Two source entities that change at the same moment give two stimuli,
    handled one after the other. The second one sees the result of the
    first. Their order is any: both orders give a consistent result, where
    the last takeover wins.
  - The service calls to the source entities (`S=>SE_*`) and to the
    external sensor entities (`AC=>XS_set_value`) are not waited for
    ([EVT-1](#evt-1)): their effects come back as new stimuli.
- **EXEC-4**<a id="exec-4"></a> The start is a single stimulus. The AC entity starts before its
  sources: `HA=>AC_start` is in its queue before the `HA=>S_start` of the
  sources.

  > **Why:** the AC entity is in `INIT` when their first states arrive
  > ([ENT-INIT-1](#ent-init-1)).

The AC entity does not send its commands to the sources while it handles an
event: it sends them when its queues are empty ([ENT-SEND-3](#ent-send-3)). The
AC entity and the sources tell the monitoring their problems the same way
(MON-SEND, [§4.4](#44-problem-lifecycle-logs-and-events)).

Sequence examples: [§5](#5-sequence-examples-informative).

#### 1.1.4 End of an entry

An entry ends in two ways: it **unloads** (Home Assistant stops, the
entry is reloaded or disabled), or it is **deleted** by the user. Both are
rare, and handled the simplest way: everything stops, and the next start
begins from zero with the stored data.

- **END-1**<a id="end-1"></a> **Unload.** At `HA=>AC_unload`, `HA=>S_unload` and
  `HA=>M_unload`, every actor of the entry stops at once, whatever its
  state.
  - The source entities are left as they are: nothing is sent to them. A
    device that runs keeps running.
  - Everything running is dropped, with no other action. No event is sent
    between the actors. This drops:
    - the timers;
    - a mode request confirmation and its retries;
    - `SETTLE` and the send retries;
    - the removal confirmations;
    - the monitoring delays.
  - Nothing more is saved: the stored data is saved at each change.
  - The Repairs issues of the entry are removed ([ENT-HVAC-5](#ent-hvac-5), [ENT-FAN-7](#ent-fan-7)).
    No monitoring event is fired: a problem reported ends without an
    `ended` event ([MON-LIFE-2](#mon-life-2)).
  - The entities of the entry (the AC entity, the monitoring sensors)
    become `unavailable`: Home Assistant does it.
- **END-2**<a id="end-2"></a> The next start (`HA=>AC_start`, `HA=>S_start`, `HA=>M_start`)
  begins from zero with the stored data ([SRC-DATA-4](#src-data-4), [ENT-INIT-1](#ent-init-1)). Nothing running
  before the unload is resumed:
  - the sources are resynchronized ([SRC-STATE-10](#src-state-10)), and the timers start
    again;
  - a value no longer shown starts a new removal confirmation
    ([SRC-DATA-10](#src-data-10));
  - the monitoring starts empty: a problem still there is sent to it
    again ([MON-SEND-3](#mon-send-3)), and reported again after its delay ([MON-LIFE-1](#mon-life-1));
  - a Repairs issue is raised again if its cause is still there:
    - for `sync_modes`, at once: it is judged at start with the stored
      capabilities ([ENT-FAN-7](#ent-fan-7));
    - for a mode not offered, once the source is judged ([ENT-HVAC-5](#ent-hvac-5)).
- **END-3**<a id="end-3"></a> **Deletion.** The entry is deleted after its unload ([END-1](#end-1)).
  Nothing is kept:
  - All the stored data of the entry is erased: of its sources
    ([§1.2.2.1](#1221-stored-data)) and of the AC entity ([§1.3.6](#136-stored-data)).
  - Its monitoring problems and its Repairs issues are removed; Home
    Assistant removes its entities.
  - The source entities are left as they are.

### 1.2 Source behavior

A source has four functions:

- **data storage management** ([§1.2.2](#122-data-storage-management)): permanent, it does not depend on
  the state of the source;
- **state management** ([§1.2.3](#123-state-management)): the state machine of the source. Its
  state is a **local** state, kept in sync with the source entity; it is
  not the state of the source entity itself;
- **mode request confirmation** ([§1.2.4](#124-mode-request-confirmation)): confirmation and retries of a
  mode request, in parallel with the state machine;
- **setting request management** ([§1.2.5](#125-setting-request-management)): the state machine that sends
  the temperature targets and fan/swing settings to the source entity,
  and protects them for a settle time after a mode is entered, in
  parallel with the state machine and the mode request confirmation.

The source judges its own problems (not discovered, out of sync, setting
not applied) and tells the monitoring at the end of each step
([MON-SEND-1](#mon-send-1)).

#### 1.2.1 Events

The events between the source and the other actors, Home Assistant and
its source entity are described in [§1.1.2](#112-events-and-data). Each event of the external
queue is given to every function of the source ([EXEC-1](#exec-1)).

| Event | From → To | Meaning |
|---|---|---|
| `HA=>S_start`, `HA=>S_unload` | Home Assistant → source | See [§1.1.2](#112-events-and-data). |
| `SE=>S_off`, `SE=>S_on(m)`, `SE=>S_unavailable`, `SE=>S_unknown`, `SE=>S_attributes`, `SE=>S_call_failed(c)` | source entity → source | See [§1.1.2](#112-events-and-data). |
| `AC=>S_request(r)`, `AC=>S_settings(s)` | AC entity → source | See [§1.1.2](#112-events-and-data). |
| `S=>AC_undiscovered`, `S=>AC_off`, `S=>AC_on(m)`, `S=>AC_unusable`, `S=>AC_usable`, `S=>AC_settings(s)`, `S=>AC_temperature(t)`, `S=>AC_humidity(h)`, `S=>AC_capabilities`, `S=>AC_action(a)` | source → AC entity | See [§1.1.2](#112-events-and-data). |
| `S=>SE_set_hvac_mode(r)`, `S=>SE_set_*` | source → source entity | See [§1.1.2](#112-events-and-data). |
| `S=>M_up(p)`, `S=>M_down(p)` | source → monitoring | See [§1.1.2](#112-events-and-data). Sent at the end of a step ([MON-SEND-1](#mon-send-1)). |

Between the functions of the source:

| Event | From → To | Meaning |
|---|---|---|
| `Sdsm=>Sstm_restored` | data storage management → state management | The first restore of the stored data is done ([SRC-DATA-4](#src-data-4)): the state management takes its first state ([SRC-STATE-1](#src-state-1)). |
| `Sdsm=>Sstm_discovered` | data storage management → state management | The source is discovered after the start: its `hvac_modes` is read for the first time ([SRC-DATA-6](#src-data-6)). It leaves `UNDISCOVERED` ([SRC-STATE-8](#src-state-8)). Not sent at start: `Sdsm=>Sstm_restored` carries the discovery ([SRC-DATA-4](#src-data-4)). |
| `Sdsm=>Sx_served_mode_lost` | data storage management → state management, mode request confirmation | A served source mode is no longer in the stored `hvac_modes`: its removal is confirmed ([SRC-DATA-10](#src-data-10)). The source becomes `UNUSABLE` ([SRC-STATE-6](#src-state-6)), and a running mode request confirmation ends ([SRC-REQ-1](#src-req-1)). |
| `Sdsm=>Sstm_served_modes_back` | data storage management → state management | An item added to the stored `hvac_modes` makes every served source mode offered again ([SRC-DATA-6](#src-data-6)): the source can leave `UNUSABLE` ([SRC-STATE-7](#src-state-7)). |
| `Sstm=>Smrc_send(r)` | state management → mode request confirmation | `r` is sent to the source entity: entry check of `OFF` / `ON(m)`, or a request for another state during a mode request confirmation ([SRC-STATE-2](#src-state-2)). |
| `Sstm=>Ssrm_mode_changed(x)` | state management → setting request management | The mode of the source changes to `x` (a mode, or `off`) on a request of the AC entity: `AC=>S_request(x)` for another state in `OFF` / `ON(m)` ([SRC-STATE-3](#src-state-3)), or stored in `UNUSABLE` ([SRC-SET-1](#src-set-1)). |
| `Sstm=>Ssrm_takeover(x)` | state management → setting request management | The mode of the source changes to `x` on a change of the source entity, followed (`[followed]`, [SRC-STATE-5](#src-state-5)): the settings shown are adopted ([SRC-SET-15](#src-set-15)). |
| `Sstm=>Ssrm_unusable` | state management → setting request management | The source enters `UNUSABLE` ([SRC-STATE-6](#src-state-6)): the setting request management keeps its settings and sends nothing ([SRC-SET-1](#src-set-1), [SRC-SET-3](#src-set-3)). |
| `Sstm=>Ssrm_back(m)` | state management → setting request management | The source is back from `UNUSABLE` in `ON(m)`, and the source entity already shows `m` ([SRC-STATE-7](#src-state-7)): the settle time starts ([SRC-SET-13](#src-set-13)). |
| `Sstm=>Ssrm_restored(m)` | state management → setting request management | At start, the first state is `ON(m)` and the source entity already shows `m`: nothing is sent, no settle time ([SRC-SET-13](#src-set-13)). |
| `Smrc=>Ssrm_confirmed(m)` | mode request confirmation → setting request management | The mode `m` asked is confirmed ([SRC-REQ-2](#src-req-2)): the settle time starts ([SRC-SET-13](#src-set-13)). |

Timers of the source:

| Event | Timer of | Meaning |
|---|---|---|
| `Sdsm_removal_timeout` | data storage management | End of a removal confirmation (`removal_confirmation_timer`, [SRC-DATA-10](#src-data-10)). |
| `Smrc_confirm_timeout` | mode request confirmation | End of `request_confirmation_timer` ([SRC-REQ-5](#src-req-5)). |
| `Smrc_retry_timeout` | mode request confirmation | End of `request_retry_timer` ([SRC-REQ-6](#src-req-6)). |
| `Ssrm_resync_timeout` | setting request management | End of the resync timer ([SRC-SET-8](#src-set-8)). |
| `Ssrm_send_retry_timeout` | setting request management | End of the send retry timer ([SRC-SET-7](#src-set-7)). |
| `Ssrm_settle_timeout` | setting request management | End of `settle_timer` ([SRC-SET-14](#src-set-14)). |

#### 1.2.2 Data storage management

##### 1.2.2.1 Stored data

Stored data of a source, saved across restarts:

| Data | Stored per | Content |
|---|---|---|
| State | source | `OFF` or `ON(m)`: the state the source is in, or the one asked while `UNUSABLE` ([SRC-STATE-4](#src-state-4)). Never `UNDISCOVERED` / `UNUSABLE`. Written by the state management ([SRC-STATE-9](#src-state-9)). |
| `hvac_modes` | source | The HVAC modes of the source entity. The same whatever its mode. |
| Mode capabilities | (source, mode) | `supported_features` (except `TARGET_HUMIDITY`), `min_temp`, `max_temp`, `target_temp_step`, `fan_modes`, `swing_modes`, `swing_horizontal_modes`, as last read **while the source entity was in that mode**. |
| Humidity capabilities | source | The feature `TARGET_HUMIDITY`, `min_humidity`, `max_humidity`, `target_humidity_step`, as last read, whatever the mode of the source entity ([SRC-DATA-14](#src-data-14)). |
| `low_high_seen` | (source, mode) | The source entity has shown numeric `target_temp_low` / `target_temp_high` once while in that mode. Never cleared. |
| Kept settings | source | The settings the setting request management keeps for the mode of the stored state ([SRC-SET-1](#src-set-1)). Withdrawn with them when the mode changes. Written by the setting request management. |

- **SRC-DATA-1**<a id="src-data-1"></a> The mode capabilities are **discovered** as the modes are
  used. Those of a mode are read only while the source entity runs in it,
  whatever the state of the source, `UNUSABLE` included ([SRC-DATA-6](#src-data-6),
  [SRC-UNUS-2](#src-unus-2)). A capability the source entity does not show counts as the
  Home Assistant default:

  | Capability | Default |
  |---|---|
  | `supported_features` | 0: no temperature target, no fan, no swing |
  | `min_temp` / `max_temp` | 7 °C / 35 °C, converted to the unit of Home Assistant |
  | `target_temp_step` | none |
  | `fan_modes`, `swing_modes`, `swing_horizontal_modes` | none |
  | `low_high_seen` | no |

- **SRC-DATA-2**<a id="src-data-2"></a> `off` is not a mode with capabilities: what the source
  entity shows while it is `off` is never stored as the capabilities of a
  mode. It is only read as provisional capabilities ([SRC-DATA-13](#src-data-13)). A
  discovered mode keeps its stored capabilities, whatever the source
  entity shows while it is `off`. The AC entity shows them in `OFF` too
  ([ENT-RANGE-2](#ent-range-2), [ENT-FAN-3](#ent-fan-3)).
- **SRC-DATA-3**<a id="src-data-3"></a> The source is **discovered** once its `hvac_modes` is
  known, restored or read. Its modes may not be discovered yet: their
  capabilities are then the provisional capabilities of the source
  ([SRC-DATA-13](#src-data-13)).
- What the AC entity does with a mode not discovered yet: [ENT-CAP-3](#ent-cap-3) to [ENT-CAP-6](#ent-cap-6)
  ([§1.3](#13-ac-entity-behavior)).

##### 1.2.2.2 Restore (at `HA=>S_start`)

```mermaid
flowchart TD
    S["HA=>S_start"] --> T{valid stored state?}
    T -- yes --> A{valid stored hvac_modes?}
    T -- no --> O[state ← OFF, save] --> A
    A -- yes --> R["restore the stored data: discovered"]
    R --> U{source entity usable?}
    U -- yes --> RU["read the source entity as on a change (SRC-DATA-6)"]
    U -- no --> E
    RU --> E
    A -- no --> B{source entity usable?}
    B -- yes --> C["restore the stored data, read the source entity, save: discovered"]
    B -- no --> D[restore the stored data; not discovered]
    E["Sdsm=>Sstm_restored"]
    C --> E
    D --> E
```

- **SRC-DATA-4**<a id="src-data-4"></a> At `HA=>S_start`, the stored data is read and restored.
  Each missing value is handled alone:
  - no stored state → the stored state is set to `OFF`. Its entry turns
    the source entity off if it runs ([SRC-STATE-2](#src-state-2));
  - no stored `hvac_modes` → the source entity is read: `hvac_modes`, and
    the mode capabilities if it runs in a mode. If it is not usable, the
    source is not discovered ([SRC-DATA-3](#src-data-3)) until the first usable change
    ([SRC-DATA-6](#src-data-6));
  - no stored mode capabilities or `low_high_seen` for a mode → the
    mode is not discovered ([SRC-DATA-1](#src-data-1), [SRC-DATA-13](#src-data-13));
  - no stored humidity capabilities → none, until the source entity is
    read ([SRC-DATA-14](#src-data-14));
  - no stored kept settings → no kept setting, as when the AC entity has
    sent none ([SRC-SET-1](#src-set-1), [SRC-SET-12](#src-set-12)).

  When `hvac_modes` was restored and the source entity is usable, the
  source entity is then read as on a change ([SRC-DATA-6](#src-data-6)). What changed
  while Home Assistant was stopped is seen at once: the modes offered,
  the capabilities of the mode it runs in.

  The end of this first restore raises `Sdsm=>Sstm_restored`: the state
  management takes its first state from the data so read ([SRC-STATE-1](#src-state-1)).
  Before it, the data storage management sends nothing else to the state
  management. A source discovered at start, or a served source mode found
  again by the read that follows the restore, sends neither
  `Sdsm=>Sstm_discovered` nor `Sdsm=>Sstm_served_modes_back`.

  > **Why no stored state gives `OFF`:** the source was never used, or
  > its state is lost: it starts from a clean state.
- **SRC-DATA-5**<a id="src-data-5"></a> A stored value that is not valid (corrupted) is dropped,
  and handled as missing ([SRC-DATA-4](#src-data-4)); the other stored data is
  restored.

##### 1.2.2.3 Update (on each change of the source entity)

- **SRC-DATA-6**<a id="src-data-6"></a> On every change of a usable source entity (`SE=>S_off`,
  `SE=>S_on(m)`, `SE=>S_attributes`):
  - source not discovered yet → it is read and saved: the source is
    discovered (`Sdsm=>Sstm_discovered`), and its data is reported
    ([SRC-DATA-12](#src-data-12));
  - `hvac_modes` is read again;
  - if the source entity runs in a mode `m`, the capabilities of `m`
    are read again;
  - the humidity capabilities are read again, whatever its mode
    ([SRC-DATA-14](#src-data-14));
  - each value read is compared with the stored one:
    - no change → nothing;
    - a first value, or a new number (`min_temp`, `target_temp_step`...)
      → stored and saved at once, and reported ([SRC-DATA-12](#src-data-12));
    - a value no longer shown, missing or `None` → removal confirmation
      (below);
    - a value made of items is compared **item by item**: a list such as
      `hvac_modes` or `fan_modes`, or `supported_features`, a set of
      features. An item added is stored and saved at once. An item no
      longer shown goes through the removal confirmation, on its own.
      Example: `fan_modes` stored `[low, medium, high]`, shown
      `[low, medium, turbo]`: `turbo` is added at once, the removal of
      `high` is confirmed.
  - an item added to `hvac_modes` that makes every served source mode
    offered again, while one was missing, sends
    `Sdsm=>Sstm_served_modes_back` ([SRC-STATE-7](#src-state-7)).
- **SRC-DATA-7**<a id="src-data-7"></a> A source entity that is not usable is not read: the stored
  data stays as it is.
- **SRC-DATA-8**<a id="src-data-8"></a> `low_high_seen` of mode `m` is set when numeric low/high
  values are shown while the source entity runs in `m` (reported,
  [SRC-DATA-12](#src-data-12)). It is never removed.
- **SRC-DATA-9**<a id="src-data-9"></a> Only the configured source entities keep their data: a
  source entity removed from the configuration loses it.

**Removal confirmation** (one per value no longer shown, and one per item
no longer shown in a value made of items; for `hvac_modes`, or a
capability of a mode). "value" below is that value or that item:

```mermaid
stateDiagram-v2
    direction LR
    state "STORED" as K
    state "REMOVING<br/>(removal_confirmation_timer)" as C
    [*] --> K
    K --> C : SE=>S_off, SE=>S_on(m), SE=>S_attributes [value no longer shown] / start timer
    C --> C : SE=>S_off, SE=>S_on(m), SE=>S_attributes [value still not shown] / nothing
    C --> K : SE=>S_off, SE=>S_on(m), SE=>S_attributes [value shown again] / cancel timer, update if new value
    C --> K : SE=>S_off, SE=>S_on(m2) [mode capability, the source entity leaves its mode] / cancel timer
    C --> K : SE=>S_unavailable, SE=>S_unknown / cancel timer
    C --> [*] : Sdsm_removal_timeout / remove it, save, S=>AC_capabilities, Sdsm=>Sx_served_mode_lost if a served source mode
```

- **SRC-DATA-10**<a id="src-data-10"></a> A value or an item no longer shown stays stored for
  `removal_confirmation_timer` ([§3.1.4](#314-timers-and-durations)):
  - shown again, it cancels the timer. The other changes of the source
    entity, such as the current temperature or an item added, let it run;
  - at the end of the timer, it is removed, the data is saved, and the
    change is reported ([SRC-DATA-12](#src-data-12));
  - a served source mode removed from `hvac_modes` also sends
    `Sdsm=>Sx_served_mode_lost` ([SRC-STATE-6](#src-state-6), [SRC-REQ-1](#src-req-1)).
- **SRC-DATA-11**<a id="src-data-11"></a> A capability of mode `m` is only judged while the source
  entity runs in `m`: the source entity leaving `m` cancels its timer.
  The source entity becoming not usable cancels every timer ([SRC-DATA-7](#src-data-7)).
- **SRC-DATA-12**<a id="src-data-12"></a> Every change of the stored capabilities (`hvac_modes`,
  mode capabilities, humidity capabilities, `low_high_seen`) is reported to the AC entity
  once stored, whatever the state of the source: `S=>AC_capabilities`.
  Several changes read in the same update of the source entity give one
  event. A change is:
  - an item or a value added or changed ([SRC-DATA-6](#src-data-6));
  - `low_high_seen` set ([SRC-DATA-8](#src-data-8));
  - a removal confirmed ([SRC-DATA-10](#src-data-10)).

  Two cases:
  - The data read when the source is discovered after the start is
    reported too ([SRC-DATA-6](#src-data-6)): the AC entity has never seen it.
    `S=>AC_capabilities` is sent on the change of the source entity
    itself, before the `S=>AC_off` or `S=>AC_unusable` that the state
    management sends on `Sdsm=>Sstm_discovered` ([SRC-STATE-8](#src-state-8), [EXEC-1](#exec-1),
    [EXEC-2](#exec-2)).
  - The data restored or read at start is not reported this way
    ([SRC-DATA-4](#src-data-4)): it is there before the first state of the source
    ([SRC-STATE-1](#src-state-1)), while the AC entity is in `INIT` ([ENT-INIT-1](#ent-init-1)). A change read
    on the source entity right after the restore is reported as any other
    change.

  > **Why this order:** the AC entity has rebuilt its capabilities when it
  > sees the source leave `UNDISCOVERED`.
- **SRC-DATA-13**<a id="src-data-13"></a> **Provisional capabilities.** At each read of a usable
  source entity, at start and on each change ([SRC-DATA-6](#src-data-6)), the source
  reads what it shows, whatever its mode, `off` included:
  - the features, the range and the temperature step;
  - the fan and swing options;
  - whether it shows numeric low/high.

  These are its provisional capabilities:
  - They stand for the capabilities of its modes not discovered yet,
    until their discovery ([ENT-CAP-4](#ent-cap-4)). A discovered mode never uses
    them: it has its own ([SRC-DATA-1](#src-data-1)).
  - They are not stored, and are read again at start. They are kept while
    the source entity is not usable. A source entity never seen usable
    since the start gives none ([ENT-CAP-4](#ent-cap-4)).
  - A change is reported to the AC entity (`S=>AC_capabilities`) while a
    served source mode is not discovered yet.
  - At the discovery of a mode, its capabilities are what the source
    entity shows in it ([SRC-DATA-6](#src-data-6)). A provisional capability, read
    before it entered the mode, that it does not show there is **held**:
    the AC entity still shows it for that mode until
    `removal_confirmation_timer` ends ([SRC-DATA-10](#src-data-10)), but never uses it to
    send ([ENT-CAP-5](#ent-cap-5)). If the source entity shows it meanwhile, it is
    stored as any other. The source entity becoming not usable ends the
    holding.

  > **Why the holding:** the AC entity does not lose, then find again, a
  > capability that a device shows a few seconds after it enters the
  > mode.
- **SRC-DATA-14**<a id="src-data-14"></a> **Humidity capabilities.** The source reads them at each
  read of a usable source entity, whatever its mode, `off` included
  ([SRC-DATA-6](#src-data-6)). They are stored per source, not per mode.
  - A capability the source entity does not show counts as the Home
    Assistant default: no `TARGET_HUMIDITY`, `min_humidity` 30 %,
    `max_humidity` 99 %, no `target_humidity_step`.
  - A value or the feature no longer shown goes through the removal
    confirmation ([SRC-DATA-10](#src-data-10)). It is not tied to a mode: [SRC-DATA-11](#src-data-11)
    does not apply.
  - They have no provisional capabilities: a source entity never read
    has no humidity capability.

  > **Why:** the humidity does not depend on the mode, and Home Assistant
  > shows these attributes for the whole source entity.

#### 1.2.3 State management

##### 1.2.3.1 State machine

```mermaid
stateDiagram-v2
    direction TB
    state "UNDISCOVERED" as UNDISCOVERED
    state "OFF<br/>entry / check source entity" as OFF
    state "ON(m)<br/>entry / check source entity" as ON
    state "UNUSABLE" as UNUS
    state first <<choice>>
    state stored <<choice>>
    state back <<choice>>

    [*] --> first : Sdsm=>Sstm_restored
    first --> UNDISCOVERED : [not discovered] / S=>AC_undiscovered
    first --> UNUS : [discovered, source entity not usable or a served mode not offered] / S=>AC_unusable
    first --> stored : [discovered, source entity usable, every served mode offered]
    stored --> OFF : [stored state OFF] / S=>AC_off
    stored --> ON : [stored state ON(m)] / S=>AC_on(m)

    UNDISCOVERED --> OFF : Sdsm=>Sstm_discovered [every served mode offered] / S=>AC_off
    UNDISCOVERED --> UNUS : Sdsm=>Sstm_discovered [a served mode not offered] / S=>AC_unusable

    OFF --> ON : SE=>S_on(m) [followed] / S=>AC_on(m), Sstm=>Ssrm_takeover(m)
    ON --> OFF : SE=>S_off [followed] / S=>AC_off, Sstm=>Ssrm_takeover(off)
    ON --> ON : SE=>S_on(m2) [m2 ≠ m, followed] / S=>AC_on(m2), Sstm=>Ssrm_takeover(m2)
    OFF --> UNUS : SE=>S_unavailable, SE=>S_unknown, Sdsm=>Sx_served_mode_lost / S=>AC_unusable, Sstm=>Ssrm_unusable
    ON --> UNUS : SE=>S_unavailable, SE=>S_unknown, Sdsm=>Sx_served_mode_lost / S=>AC_unusable, Sstm=>Ssrm_unusable

    OFF --> ON : AC=>S_request(m) / Sstm=>Ssrm_mode_changed(m)
    ON --> ON : AC=>S_request(m2) / Sstm=>Ssrm_mode_changed(m2)
    ON --> OFF : AC=>S_request(off) / Sstm=>Ssrm_mode_changed(off)
    OFF --> OFF : AC=>S_request(off) / ignored
    ON --> ON : AC=>S_request(m) / ignored

    UNUS --> UNUS : AC=>S_request(r) / store r, Sstm=>Ssrm_mode_changed(r) if r is not the stored state
    UNUS --> back : SE=>S_off, SE=>S_on(m), Sdsm=>Sstm_served_modes_back [source entity usable, every served mode offered] / S=>AC_usable
    back --> OFF : [stored state OFF]
    back --> ON : [stored state ON(m)]
```

`[followed]`: the change of the source entity is a takeover: no mode request
confirmation running, or in `RETRY_WAIT(r)` a state other than `r`
([SRC-STATE-5](#src-state-5), [SRC-REQ-8](#src-req-8)). In `CONFIRMING(r)`, and for `r` shown in
`RETRY_WAIT(r)`, the mode request confirmation handles it alone ([§1.2.4](#124-mode-request-confirmation)).

"check source entity" (entry of `OFF` and `ON(m)`): if the source entity
does not show the state (`off`, or `m`), the state is sent to it and the
mode request confirmation starts (`Sstm=>Smrc_send(r)`, [§1.2.4](#124-mode-request-confirmation)). Back from
`UNUSABLE` in `ON(m)` with the source entity already in `m`, the settle
time starts (`Sstm=>Ssrm_back(m)`, [SRC-STATE-7](#src-state-7)). At start, in `ON(m)`
with the source entity already in `m`, nothing is sent and there is no
settle time (`Sstm=>Ssrm_restored(m)`, [SRC-SET-13](#src-set-13)). A change of the
source entity to the state it is already in (`SE=>S_on(m)` in `ON(m)`)
moves nothing. During a mode request
confirmation, a request for another state is always sent, without this
comparison (`Sstm=>Smrc_send(r2)`, [SRC-STATE-2](#src-state-2)).

- **SRC-STATE-1**<a id="src-state-1"></a> After `HA=>S_start`, the source waits for the end of the first
  restore (`Sdsm=>Sstm_restored`), then:
  - not discovered → `UNDISCOVERED`, reported to the AC entity;
  - discovered, and source entity not usable or a served source mode not
    offered ([§1.2.3.5](#1235-unusable-state)) → `UNUSABLE`, reported to the AC entity;
  - discovered, source entity usable and every served source mode
    offered → the stored state, `OFF` or `ON(m)`, reported to the AC entity.
- **SRC-STATE-2**<a id="src-state-2"></a> On entry of `OFF` or `ON(m)`, the state is compared with
  the source entity, whether it is entered on a request, at the restore or
  on a return from `UNUSABLE`. If it differs, the state is sent to the
  source entity and the mode request confirmation starts ([§1.2.4](#124-mode-request-confirmation)).
  Entered from a change of the source entity, it is the same: nothing is
  sent.
  - Exception: during a mode request confirmation (`CONFIRMING(r)` or
    `RETRY_WAIT(r)`), a request for another state than `r` is always
    sent, without comparing.
  - A request for `r` itself changes nothing: the state is already `r`
    ([SRC-STATE-3](#src-state-3)), and the confirmation goes on.

  Example: `request(heat)`, then `request(off)` while the device still
  shows `off`: `off` is sent, and the `heat` still on its way does not
  win.

  > **Why the exception:** a command is still on its way, so the state
  > shown by the source entity cannot be trusted.
- **SRC-STATE-3**<a id="src-state-3"></a> In `OFF` or `ON(m)`, a request from the AC entity for
  another state moves the state at once to the state asked. Its entry
  sends it ([SRC-STATE-2](#src-state-2)). `ON(m)` → `ON(m2)` is a new entry. No `S=>AC_*`
  event is sent: a `S=>AC_off` or `S=>AC_on(m)` always means a change
  made on the source entity, never the result of a request.
  - A request for the state the source is already in, `off` in `OFF` or
    `m` in `ON(m)`, has no effect:
    - no new entry, and nothing sent;
    - no `Sstm=>Ssrm_mode_changed`: the kept settings stay;
    - during a mode request confirmation, the confirmation goes on
      ([SRC-STATE-2](#src-state-2)).
  - Example: at start, and at the return from `NO_SOURCE`, a source
    restored in `ON(m)` gets `AC=>S_request(m)` from `resume`
    (`AC.apply(m)`, [ENT-STATE-6](#ent-state-6)): nothing changes.

  > **Why no event:** the AC entity asked for it.
- **SRC-STATE-4**<a id="src-state-4"></a> In `UNUSABLE`, a request from the AC entity is stored as the
  stored state; nothing is sent.
- **SRC-STATE-5**<a id="src-state-5"></a> In `OFF` or `ON(m)`, a change of the source entity
  (`SE=>S_off`, `SE=>S_on(m)`) is a **takeover**: it moves the state, and
  the new state is reported to the AC entity. During a mode request
  confirmation, the confirmation handles these changes first ([§1.2.4](#124-mode-request-confirmation)):
  - a change that shows `r` confirms the request: the state is already
    `r`, nothing is reported;
  - in `CONFIRMING(r)`, a change that does not show `r` is ignored
    ([SRC-REQ-1](#src-req-1)): it does not reach the state machine;
  - in `RETRY_WAIT(r)`, a change to another state than `r` stops the
    retries and is followed as a takeover ([SRC-REQ-8](#src-req-8)).

  In `SETTLE`, a change of mode is followed as a takeover too: only the
  settings shown are ignored ([SRC-SET-5](#src-set-5)). So the only change of mode
  of the source entity that is not followed is one that does not show
  `r` in `CONFIRMING(r)`.
- **SRC-STATE-6**<a id="src-state-6"></a> In `OFF` or `ON(m)`, `SE=>S_unavailable`, `SE=>S_unknown`
  or `Sdsm=>Sx_served_mode_lost` always moves the source to `UNUSABLE`,
  reported to the AC entity. A running mode request confirmation gets the
  same events and ends ([SRC-REQ-1](#src-req-1)). The state asked stays the stored
  state, sent again on return ([SRC-STATE-7](#src-state-7)).
- **SRC-STATE-7**<a id="src-state-7"></a> In `UNUSABLE`, the source is **back** when its source
  entity is usable and every served source mode is offered. This is
  judged on `SE=>S_off`, `SE=>S_on(m)` and `Sdsm=>Sstm_served_modes_back`.
  Back, the source moves to its **stored** state, not to the state shown.
  While a served source mode is missing, the changes of the source entity
  do not make it leave `UNUSABLE`.
  - The entry of that state sends it if needed ([SRC-STATE-2](#src-state-2)).
  - When the stored state is `ON(m)`, the source always goes through
    `SETTLE`, even if the source entity already shows `m` ([SRC-SET-5](#src-set-5),
    [SRC-SET-6](#src-set-6)).
  - The AC entity gets only `S=>AC_usable`: it reads the state in
    `state@S`.
  - The source does not know whether its stored state is a foreign mode
    ([SRC-ON-1](#src-on-1)): it is resent like any other ([ENT-STATE-5](#ent-state-5)).
- **SRC-STATE-8**<a id="src-state-8"></a> In `UNDISCOVERED`, the source gets no request
  ([ENT-SEND-3](#ent-send-3)). When it is discovered, the source goes to `OFF`,
  reported to the AC entity; its entry turns the source entity off if it
  runs ([SRC-STATE-2](#src-state-2)). If a served source mode is not offered, it goes to
  `UNUSABLE` instead, with `OFF` as stored state.
- **SRC-STATE-9**<a id="src-state-9"></a> Every change of state is saved as the stored state.
  `UNDISCOVERED` and `UNUSABLE` are never stored: they keep the stored
  state as it is. A request in `UNUSABLE` still changes it ([SRC-STATE-4](#src-state-4)).
- **SRC-STATE-10**<a id="src-state-10"></a> **Resynchronization.** At start, and when the source
  comes back from `UNUSABLE`, **Home Assistant wins**: the stored state is
  sent to the source entity, whatever was changed on the device meanwhile
  ([SRC-STATE-2](#src-state-2), [SRC-STATE-7](#src-state-7)). Otherwise, the source entity wins
  ([SRC-STATE-5](#src-state-5)).

  > **Why:** at start, several sources left on would give odd effects.
  > After an unavailability, there was a problem: everything is
  > resynchronized when it ends.

- **SRC-STATE-11**<a id="src-state-11"></a> In `OFF` or `ON(m)`, a change of the current
  temperature of the source entity (`current_temperature`, in
  `SE=>S_attributes`) is reported to the AC entity as read:
  `S=>AC_temperature(t)`. `t` is `None` when the attribute is missing or
  `None`. The AC entity removes the offset ([CFG-SENS-1](#cfg-sens-1)).
  - The source does not store it: the AC entity reads it in `temperature@S`
    ([§1.1.2](#112-events-and-data)).
  - The current humidity (`current_humidity`) is reported the same way:
    `S=>AC_humidity(h)`, read in `humidity@S`.
- **SRC-STATE-12**<a id="src-state-12"></a> **Action** (`hvac_action`). The source does not store
  it: the AC entity reads it in `action@S` ([§1.1.2](#112-events-and-data)).
  - In `OFF` or `ON(m)`, a change of the `hvac_action` of the source
    entity is reported to the AC entity as read: `S=>AC_action(a)`, `None`
    when it disappears. The change comes in `SE=>S_attributes`,
    `SE=>S_on(m)` or `SE=>S_off`.
  - This holds during the mode request confirmation and `SETTLE` too. The
    source entity may still show the action of the previous mode: it is
    reported as it is.

##### 1.2.3.2 UNDISCOVERED state

The source is not discovered: its `hvac_modes` is not known ([SRC-DATA-3](#src-data-3)).

- **SRC-UNDISC-1**<a id="src-undisc-1"></a> The first usable change of the source entity discovers it
  ([SRC-DATA-6](#src-data-6)), and its data is reported to the AC entity
  (`S=>AC_capabilities`, [SRC-DATA-12](#src-data-12)): `Sdsm=>Sstm_discovered` moves the
  source to `OFF`, or to `UNUSABLE` if a served source mode is not
  offered ([SRC-STATE-8](#src-state-8)).
- **SRC-UNDISC-2**<a id="src-undisc-2"></a> The source offers nothing: no capability, and no HVAC
  mode. Its modes are not judged as offered or not. It has no provisional
  capability either if its source entity was never seen usable since the
  start ([SRC-DATA-13](#src-data-13)). What the AC entity does with its modes:
  [ENT-CAP-4](#ent-cap-4).

##### 1.2.3.3 OFF state

The source entity is off.

- Settings: see [§1.2.5](#125-setting-request-management).

##### 1.2.3.4 ON(m) state

The source entity runs in `m`, any HVAC mode other than `off`.

- **SRC-ON-1**<a id="src-on-1"></a> `ON(m)` is just the HVAC mode of the source entity. Whether
  `m` is a mode the source serves here, or a foreign mode, is decided by
  the AC entity. The source only uses its served source modes to judge
  whether it is `UNUSABLE` ([§1.2.3.5](#1235-unusable-state)).
- Settings: see [§1.2.5](#125-setting-request-management).

##### 1.2.3.5 UNUSABLE state

The source is discovered, but it cannot be used, for one of two
reasons:

- **SRC-UNUS-1**<a id="src-unus-1"></a> **Source entity not usable**: `unavailable`, `unknown`,
  or missing in Home Assistant. The stored data stays as it is
  ([SRC-DATA-7](#src-data-7)): the AC entity keeps reading the capabilities of the source
  as they were when it was last usable.
- **SRC-UNUS-2**<a id="src-unus-2"></a> **Served mode not offered**: the source entity is usable,
  but a served source mode is not in its stored `hvac_modes`. The mode was
  lost after the configuration, or never offered by a source entity not
  checked at configuration ([CFG-MODE-5](#cfg-mode-5)).
  - The source entity is still read ([SRC-DATA-6](#src-data-6)), and the return of the
    mode is seen (`Sdsm=>Sstm_served_modes_back`).
  - The AC entity raises a Repairs issue ([ENT-HVAC-5](#ent-hvac-5)).
  - A source serving several modes is `UNUSABLE` for all of them, even
    those still offered.

  > **Why for all its modes:** losing a mode is an anomaly, to be
  > repaired.

- **SRC-UNUS-3**<a id="src-unus-3"></a> In both cases, nothing is sent to the source entity
  ([SRC-STATE-4](#src-state-4)), and it is resynchronized when the source is back
  ([SRC-STATE-7](#src-state-7)).

#### 1.2.4 Mode request confirmation

Runs in parallel with the state machine of [§1.2.3.1](#1231-state-machine). `Sstm=>Smrc_send(r)` is
the entry check of `OFF` / `ON(m)` sending `r` to the source entity
([SRC-STATE-2](#src-state-2)). It works the same way to turn a source entity on in a
mode (`r` = `m`) and to turn it off (`r` = `off`). In `CONFIRMING(r)`
and `RETRY_WAIT(r)`, every request for another state is a
`Sstm=>Smrc_send(r2)`: it is always sent ([SRC-STATE-2](#src-state-2)).

When a mode is confirmed, it tells the setting request management
(`Smrc=>Ssrm_confirmed(m)`), which sends the settings and protects them
for the settle time ([§1.2.5](#125-setting-request-management)). The mode request confirmation is then over
([SRC-REQ-2](#src-req-2)).

A **mode request confirmation is running** in `CONFIRMING(r)` and
`RETRY_WAIT(r)`: "during a mode request confirmation" and "outside a mode
request confirmation" have this meaning in the whole spec.

```mermaid
stateDiagram-v2
    direction LR
    state "IDLE" as I
    state "CONFIRMING(r)<br/>confirm timer: request_confirmation_timer" as C
    state "RETRY_WAIT(r)<br/>retry timer: request_retry_timer" as W
    [*] --> I
    I --> C : Sstm=>Smrc_send(r) / S=>SE_set_hvac_mode(r), start confirm timer
    C --> I : SE=>S_on(m) [r = m shown] / cancel confirm timer, Smrc=>Ssrm_confirmed(m)
    C --> I : SE=>S_off [r = off] / cancel confirm timer
    C --> C : SE=>S_off, SE=>S_on(m) [r not shown] / ignored
    C --> C : SE=>S_call_failed(S=>SE_set_hvac_mode) / log
    C --> W : Smrc_confirm_timeout [r not shown] / start retry timer
    C --> I : Smrc_confirm_timeout [r = m shown] / Smrc=>Ssrm_confirmed(m)
    C --> I : Smrc_confirm_timeout [r = off shown]
    C --> C : Sstm=>Smrc_send(r2) / S=>SE_set_hvac_mode(r2), r ← r2, restart confirm timer
    C --> I : SE=>S_unavailable, SE=>S_unknown, Sdsm=>Sx_served_mode_lost / cancel confirm timer
    W --> C : Smrc_retry_timeout / S=>SE_set_hvac_mode(r), start confirm timer
    W --> I : SE=>S_on(m) [r = m shown] / cancel retry timer, Smrc=>Ssrm_confirmed(m)
    W --> I : SE=>S_off [r = off] / cancel retry timer
    W --> I : SE=>S_off, SE=>S_on(m) [r not shown] / cancel retry timer
    W --> C : Sstm=>Smrc_send(r2) / cancel retry timer, S=>SE_set_hvac_mode(r2), r ← r2, start confirm timer
    W --> I : SE=>S_unavailable, SE=>S_unknown, Sdsm=>Sx_served_mode_lost / cancel retry timer
```

- **SRC-REQ-1**<a id="src-req-1"></a> During the confirmation, the changes of the source entity
  that do not show `r` are ignored. Exception: `SE=>S_unavailable`,
  `SE=>S_unknown` or `Sdsm=>Sx_served_mode_lost` ends the confirmation or
  the retry wait: the source becomes `UNUSABLE` ([SRC-STATE-6](#src-state-6)).

  > **Why:** a device may still show its previous mode, or go through
  > `off`, before showing the mode asked. Cloud devices may take a while.
- **SRC-REQ-2**<a id="src-req-2"></a> The source entity showing `r` ends the confirmation: the
  source is in the state asked. When `r` is a mode `m`, the setting
  request management is told (`Smrc=>Ssrm_confirmed(m)`): it enters
  `SETTLE` ([SRC-SET-5](#src-set-5), [SRC-SET-13](#src-set-13)).
- **SRC-REQ-3**<a id="src-req-3"></a> The call to the source entity fails: the error is logged;
  the confirmation goes on until its timeout ([SRC-REQ-5](#src-req-5)).
- **SRC-REQ-4**<a id="src-req-4"></a> A new request during the confirmation or the retry wait
  replaces the previous one: the state confirmed becomes the
  new one, and a new confirmation starts. It is always sent,
  even if the source entity already shows the new state ([SRC-STATE-2](#src-state-2)).
- **SRC-REQ-5**<a id="src-req-5"></a> At the end of the confirm timer, the state shown by the
  source entity is checked:
  - it shows `r`: the request is confirmed, as in [SRC-REQ-2](#src-req-2), without
    monitoring;
  - it does not show `r`: the call failed, or the device did not follow.
    The monitoring reports the source entity out of sync ([MON-SRC-3](#mon-src-3)). The
    source waits `request_retry_timer` ([§3.1.4](#314-timers-and-durations)): this is the **retry
    wait**.

  > **Why the check:** `r` may be sent to a source entity that already
  > shows it ([SRC-REQ-4](#src-req-4)). It then reports no change, and nothing else
  > would end the confirmation.
- **SRC-REQ-6**<a id="src-req-6"></a> At the end of the retry wait, `r` is sent again and a new
  confirmation starts, for `request_confirmation_timer` ([§3.1.4](#314-timers-and-durations)), with the
  same behavior. This goes on every `request_retry_timer` as long as the
  source entity does not show `r`.
- **SRC-REQ-7**<a id="src-req-7"></a> The confirmation and the retries stop only when the source
  entity shows `r`, or when the source leaves the state that started them:
  - a new request ([SRC-REQ-4](#src-req-4));
  - `SE=>S_unavailable`, `SE=>S_unknown` or `Sdsm=>Sx_served_mode_lost`
    ([SRC-STATE-6](#src-state-6));
  - a change of the source entity during the retry wait ([SRC-REQ-8](#src-req-8)).
- **SRC-REQ-8**<a id="src-req-8"></a> During the retry wait, the source entity is master: a change
  of the source entity to another state than `r`, from a remote or an
  app, stops the retries and is followed as a takeover ([SRC-STATE-5](#src-state-5)).
- **SRC-REQ-9**<a id="src-req-9"></a> **Out of sync.** The source judges its source entity **out
  of sync** ([MON-SRC-3](#mon-src-3)) from a confirm timeout where `r` is not shown,
  until the end of the confirmation of that `r`:
  - in `RETRY_WAIT(r)`;
  - in the `CONFIRMING(r)` started by `Smrc_retry_timeout`.

  A new request `r2` starts a confirmation that is not out of sync until
  its own timeout. The monitoring is told as in [MON-SEND-1](#mon-send-1).

#### 1.2.5 Setting request management

The setting request management is a state machine of the source, in
parallel with the state management ([§1.2.3](#123-state-management)) and the mode request
confirmation ([§1.2.4](#124-mode-request-confirmation)). It starts **once**, at `HA=>S_start` (the resync
timer starts then), and runs until the entry unloads ([END-1](#end-1)): it is not started
for each request.

- **It keeps the settings.** The setting request management keeps the
  settings received from the AC entity (`AC=>S_settings(s)`) for the current
  mode of the source, and saves them with the stored data ([SRC-SET-1](#src-set-1)).
  They are withdrawn when the mode of the source changes. The AC entity
  keeps its temperature targets and remembers the fan/swing values of
  each mode, all stored ([ENT-TGT-2](#ent-tgt-2), [ENT-FANV-1](#ent-fanv-1)): it sends the settings of
  the new mode at each request.
- **It sends them.** In `SETTLE` and `ACTIVE`, it sends to the source
  entity the kept settings the source entity does not show, with one Home
  Assistant service call per setting (`S=>SE_set_*`). In `HOLD`, the
  settings are only kept ([SRC-SET-3](#src-set-3)).
- **It protects them.** After a mode entered at the request of Home
  Assistant, or a return from `UNUSABLE`, it ignores for `settle_timer`
  the values the source entity shows for the kept settings, then sends
  them again if needed (`SETTLE`, [SRC-SET-5](#src-set-5), [SRC-SET-13](#src-set-13)).
- **It follows the source entity.** In `ACTIVE`, it adopts the settings
  changed on the source entity (takeover), and reports them to the AC entity
  (`S=>AC_settings`, [SRC-SET-11](#src-set-11)).

Its state changes only on its own timers and on the events of the state
management and of the mode request confirmation: its conditions read only
its own state.

Settings `s`: any of the temperature targets (`temperature`, or
`target_temp_low` and `target_temp_high`, already computed by the AC entity:
range, offset ([CFG-SENS-1](#cfg-sens-1)), temperature step), the target humidity (`humidity`, already
computed by the AC entity: range, humidity step, [ENT-HUM-10](#ent-hum-10)), `fan_mode`, `swing_mode`,
`swing_horizontal_mode`. Each one is sent with its own service call
(`S=>SE_set_temperature`, `S=>SE_set_humidity`, `S=>SE_set_fan_mode`,
`S=>SE_set_swing_mode`, `S=>SE_set_swing_horizontal_mode`).

```mermaid
stateDiagram-v2
    direction LR
    state "HOLD<br/>AC=>S_settings(s) / store s<br/>SE=>S_attributes / ignored<br/>Ssrm_resync_timeout / restart resync timer<br/>Ssrm_send_retry_timeout / nothing" as H
    state "SETTLE<br/>settle timer: settle_timer<br/>entry / start settle timer, other_shown ← false, Ssrm.send, Ssrm.report<br/>AC=>S_settings(s) / store s, Ssrm.send<br/>SE=>S_attributes / other_shown ← true if a kept setting shows another value, Ssrm.report<br/>Ssrm_resync_timeout / Ssrm.send, restart resync timer<br/>Ssrm_send_retry_timeout / Ssrm.send" as S
    state "ACTIVE<br/>AC=>S_settings(s) / store s, Ssrm.send<br/>SE=>S_attributes [settings changed] / store the changes, S=>AC_settings(the changes)<br/>Ssrm_resync_timeout / Ssrm.send, restart resync timer<br/>Ssrm_send_retry_timeout / Ssrm.send" as A

    [*] --> H : HA=>S_start / start resync timer
    H --> S : Smrc=>Ssrm_confirmed(m), Sstm=>Ssrm_back(m)
    S --> A : Ssrm_settle_timeout [other_shown] / Ssrm.send
    S --> A : Ssrm_settle_timeout [not other_shown]
    H --> A : Sstm=>Ssrm_restored(m)
    H --> A : Sstm=>Ssrm_takeover(m) / kept ← shown, cancel send retry timer, S=>AC_settings(shown)
    S --> A : Sstm=>Ssrm_takeover(m) / cancel settle timer, kept ← shown, cancel send retry timer, S=>AC_settings(shown)
    A --> A : Sstm=>Ssrm_takeover(m) / kept ← shown, cancel send retry timer, S=>AC_settings(shown)
    H --> H : Sstm=>Ssrm_mode_changed(x), Sstm=>Ssrm_takeover(off) / kept ← none, cancel send retry timer
    S --> H : Sstm=>Ssrm_mode_changed(x), Sstm=>Ssrm_takeover(off) / cancel settle timer, kept ← none, cancel send retry timer
    A --> H : Sstm=>Ssrm_mode_changed(x), Sstm=>Ssrm_takeover(off) / kept ← none, cancel send retry timer
    H --> H : Sstm=>Ssrm_unusable / cancel send retry timer
    S --> H : Sstm=>Ssrm_unusable / cancel settle timer, cancel send retry timer
    A --> H : Sstm=>Ssrm_unusable / cancel send retry timer

    note right of A
        In every state
        SE=>S_call_failed(c) [c a S=>SE_set_*, not the retry] / restart send retry timer
    end note
```

`m` is a mode (not `off`); `x` a mode or `off`.

| State | The source is | The setting request management |
|---|---|---|
| `HOLD` | `OFF`, `UNDISCOVERED`, `UNUSABLE`, or a mode request confirmation is running (`CONFIRMING`, `RETRY_WAIT`) | keeps, sends nothing, ignores what the source entity shows |
| `SETTLE` | `ON(m)`, just after a mode request confirmed or a return from `UNUSABLE` | sends; ignores the values shown for the kept settings, and sends them again at the end; reports the fan/swing without kept value ([SRC-SET-5](#src-set-5), [SRC-SET-6](#src-set-6), [SRC-SET-12](#src-set-12)) |
| `ACTIVE` | `ON(m)`, outside a mode request confirmation and `SETTLE` | sends at once, adopts the changes (takeover) |

| Name | Meaning |
|---|---|
| `kept` | The settings kept for the current mode of the source, stored with its state ([SRC-SET-1](#src-set-1)). |
| `kept ← none` | All the kept settings are withdrawn. |
| `kept ← shown` | The settings the source entity shows now replace the kept ones. |
| `store s` | The settings of `s` replace the kept settings they concern; the others stay. |
| `shown` | The settings the source entity shows now. |
| `Ssrm.send` | Composite activity: `S=>SE_set_*` of each kept setting the source entity does not show (compared as in [SRC-SET-4](#src-set-4)), one call per setting; fan/swing written as the source entity spells them, and not sent if not offered ([SRC-SET-4](#src-set-4)); low and high together ([SRC-SET-2](#src-set-2)). |
| `Ssrm.report` | Composite activity: `S=>AC_settings` of the fan/swing settings without kept value that the source entity shows: all of them on entry of `SETTLE`, those that changed on a `SE=>S_attributes` ([SRC-SET-12](#src-set-12)). |
| `other_shown` | In `SETTLE`, a kept setting was shown with another value: the kept settings are sent again at the end of the settle timer ([SRC-SET-6](#src-set-6)). |
| the retry | The call made on `Ssrm_send_retry_timeout`: if it fails, the send retry timer is not started again ([SRC-SET-7](#src-set-7)). |
| settle timer | `settle_timer` ([§3.1.4](#314-timers-and-durations), 12 s by default). Started on entry of `SETTLE`, which always lasts the whole timer ([SRC-SET-14](#src-set-14)); cancelled on any other exit. Its end is `Ssrm_settle_timeout`. |
| resync timer | `resync_timer` ([§3.1.4](#314-timers-and-durations), 30 min by default). Started at `HA=>S_start`, restarted at each end, never cancelled. Its end is `Ssrm_resync_timeout` ([SRC-SET-8](#src-set-8)). |
| send retry timer | 5 s, fixed ([CFG-TIMER-2](#cfg-timer-2)). Started, or restarted, on a call in error; cancelled when the kept settings are withdrawn or the source becomes `UNUSABLE`. Its end is `Ssrm_send_retry_timeout` ([SRC-SET-7](#src-set-7)). |

- **SRC-SET-1**<a id="src-set-1"></a> The setting request management keeps the last settings received
  (`AC=>S_settings(s)`) for its current mode: settings depend on the mode.
  - The kept settings are saved across restarts ([§1.2.2.1](#1221-stored-data)).
  - When the mode of the source changes, the kept settings are
    **withdrawn**, from the stored data too. The mode changes on:
    - `AC=>S_request(r)` for another state;
    - a change of the source entity followed: `SE=>S_off`,
      `SE=>S_on(m2)`.
  - After a request, the AC entity sends the settings of the new mode
    (`AC=>S_settings(s)`).
  - In `UNUSABLE`, they are kept, unless a request for another state is
    received: the state asked is stored ([SRC-STATE-4](#src-state-4)) and the kept
    settings are withdrawn, as for any mode change.

  > **Why saved:** after a restart, the source finds the settings it had,
  > consistent with those of the AC entity. A source back from `UNUSABLE`
  > sends them ([SRC-STATE-7](#src-state-7)), and "no kept value" really means that the
  > AC entity sent none ([SRC-SET-12](#src-set-12)).
- **SRC-SET-2**<a id="src-set-2"></a> In `SETTLE` and `ACTIVE`, the settings received
  (`AC=>S_settings(s)`) are sent to the source entity at once, except
  those it already shows. Low and high targets go together.
- **SRC-SET-3**<a id="src-set-3"></a> In `HOLD`, nothing is sent. The settings received in
  `UNUSABLE` or during a mode request confirmation are kept, and sent
  when the source enters `SETTLE`. In `OFF` and `UNDISCOVERED`, the
  source gets none: the AC entity sends settings only after a request for a
  mode ([ENT-SEND-3](#ent-send-3), [SRC-STATE-3](#src-state-3)).
- **SRC-SET-4**<a id="src-set-4"></a> **Comparison.** Every rule that judges whether the source
  entity "shows" a setting compares the value shown with the value sent
  this way, the monitoring included ([MON-SRC-4](#mon-src-4)).
  - Fan and swing: compared ignoring case. They are matched to the
    options of the source entity in that mode ignoring case, and sent as
    the source entity spells them. A value it does not offer is not sent.
  - Temperature targets: two values are the same when their gap is
    strictly less than one temperature step of the source in that mode. When it
    declares none, it is 0.5 °C, or 1 °F, as in [ENT-STEP-1](#ent-step-1).
  - Target humidity: two values are the same when their gap is strictly
    less than one humidity step of the source: `target_humidity_step`, or 1 % when
    it declares none.
  - A device that cannot take the value sent shows a gap of at least
    one temperature or humidity step, for example when it declares one
    finer than the one it accepts. It is a setting not applied
    ([SRC-SET-10](#src-set-10)), reported by the monitoring. No gap can tell it from a
    change of one such step on the device.

  > **Why the threshold:** a real change, on the device or by the user,
  > is at least one temperature or humidity step. A smaller gap comes from a rounding or a unit
  > conversion: a device in °F with Home Assistant in °C gets 70.7 °F for
  > 21.5 °C, keeps 71 °F, and shows 21.7 °C.
- **SRC-SET-5**<a id="src-set-5"></a> On entry of `SETTLE`, the kept settings the source entity
  does not show are sent. During `SETTLE`, the values shown by the source
  entity for the kept settings are ignored ([SRC-SET-13](#src-set-13)). The settle time only protects
  the settings the source has a value for: a fan/swing setting without
  kept value is followed at once ([SRC-SET-12](#src-set-12)).
- **SRC-SET-6**<a id="src-set-6"></a> At the end of the settle timer, if the source entity
  showed other settings meanwhile, the kept settings are sent again; if it
  showed nothing, nothing is sent.
- **SRC-SET-7**<a id="src-set-7"></a> **Retry on error.** A call that fails starts the send
  retry timer (5 s), or restarts it if it runs. The retry call itself
  does not. It is a timer, not a state: the other events are handled
  meanwhile as usual, such as new settings, a takeover or settings shown.
  - At its end, in `SETTLE` or `ACTIVE`, the kept settings the source
    entity does not show are sent again, **once**. If the call fails
    again, a warning is logged, and no new retry is started: the resync
    takes over ([SRC-SET-8](#src-set-8)). In `HOLD`, nothing is sent.
  - It is cancelled by a mode change of the source, which withdraws the
    kept settings ([SRC-SET-1](#src-set-1)). It is cancelled by the source entering
    `UNUSABLE` too: the settings are sent again when it comes back
    ([SRC-STATE-7](#src-state-7)).
  - Only a call error triggers it, not a source entity that accepts the
    call without applying the setting ([SRC-SET-10](#src-set-10)).
- **SRC-SET-8**<a id="src-set-8"></a> **Resync.** The resync timer runs all the time: it starts
  at `HA=>S_start` and restarts at each end. At the end of each
  `resync_timer`, in `SETTLE` and `ACTIVE`, the settings the source entity
  does not show are sent again ([SRC-SET-4](#src-set-4)).

  > **Why:** the device may have lost a command, or gone back to its own
  > value without telling.
- **SRC-SET-9**<a id="src-set-9"></a> **Monitoring.** In `ACTIVE`, a kept setting the source
  entity does not show ([SRC-SET-4](#src-set-4)) is a problem: setting not applied
  ([MON-SRC-4](#mon-src-4)). It is only judged in `ACTIVE`. It ends when the source
  entity shows the setting, or when the source leaves `ACTIVE`: its mode
  changes, or it becomes `UNUSABLE`.
- **SRC-SET-10**<a id="src-set-10"></a> **Setting not applied.** The source entity accepts the
  call, or fails, and its value **does not change**. The source keeps the
  setting received from the AC entity, which stays the reference: Home
  Assistant wins. It is sent again ([SRC-SET-7](#src-set-7), [SRC-SET-8](#src-set-8)) and the monitoring reports it ([MON-SRC-4](#mon-src-4)). Nothing is
  sent to the AC entity: its setting is unchanged.
- **SRC-SET-11**<a id="src-set-11"></a> **Takeover.** In `ACTIVE`, a value shown by the source
  entity that **changes** is a takeover, for example from a remote or an
  app. It changes when it differs from the value it showed before and from
  the kept value, both compared as in [SRC-SET-4](#src-set-4). The source keeps the new
  value as its setting and sends the settings changed to the AC entity
  (`S=>AC_settings(s)`), which adopts them.
  - A setting without kept value that changes is a takeover too.
  - A value that does not change is not a takeover, even if it differs
    from the kept value: it is a setting not applied ([SRC-SET-10](#src-set-10)).
  - In `HOLD` and `SETTLE`, these changes are ignored ([SRC-REQ-1](#src-req-1),
    [SRC-SET-5](#src-set-5)), except a fan/swing setting without kept value in `SETTLE`
    ([SRC-SET-12](#src-set-12)).
- **SRC-SET-15**<a id="src-set-15"></a> After a mode change made on the source entity
  (`SE=>S_on(m)` followed, [SRC-STATE-5](#src-state-5)), the source sends its current
  settings at once: `S=>AC_settings(s)`, with the settings the source
  entity shows in `m`. The AC entity adopts them: the source wins.
- **SRC-SET-12**<a id="src-set-12"></a> A fan/swing setting the source did not get is not
  protected by the settle time. The source has no value kept for it: the
  AC entity sent none ([ENT-FANV-5](#ent-fanv-5)).
  - On entry of `SETTLE`, the source reports to the AC entity
    (`S=>AC_settings`) the value its source entity shows for it.
  - During `SETTLE`, every change of that value is reported at once. A
    device that first shows a passing value, that of the previous mode,
    then its own one, ends with its own one.
  - What the AC entity does with these values: [ENT-FANV-5](#ent-fanv-5). Once the source
    gets a value, it keeps it, and protects it as the others ([SRC-SET-5](#src-set-5)).

  Temperature targets are not concerned: the AC entity always has a value
  for them, sent once the mode is discovered ([ENT-CAP-6](#ent-cap-6)). Nor is the target
  humidity: the AC entity always has one while it declares `TARGET_HUMIDITY`
  ([ENT-HUM-13](#ent-hum-13)).

  > **Why:** nothing was pushed for it, so there is nothing to protect.
- **SRC-SET-13**<a id="src-set-13"></a> **When the settle time applies.** `SETTLE` protects the
  settings Home Assistant has just **pushed**:
  - after a mode request confirmed by the source entity
    (`Smrc=>Ssrm_confirmed(m)`, [SRC-REQ-2](#src-req-2)): Home Assistant asked for the
    mode and pushes its settings;
  - when the source comes back from `UNUSABLE` in `ON(m)`
    (`Sstm=>Ssrm_back(m)`, [SRC-STATE-7](#src-state-7)): Home Assistant wins and pushes its
    settings, and the device that reconnects may report its own values.

  There is no settle time:
  - on a mode change made on the device (`Sstm=>Ssrm_takeover(m)`): the
    source wins. Nothing is pushed, the settings of the device are adopted
    ([SRC-SET-15](#src-set-15)), and so are the values it reports in the next seconds;
  - at start, when the source is restored in `ON(m)` and its source
    entity already shows `m` (`Sstm=>Ssrm_restored(m)`). The device is
    stable and does not enter a mode: the settings of the AC entity are sent
    at once ([SRC-SET-2](#src-set-2)).

  > **Why:** right after entering a mode, some devices report their own
  > stored value for that mode a few seconds later. It must not be taken
  > for a takeover.
- **SRC-SET-14**<a id="src-set-14"></a> `SETTLE` lasts the full settle timer, even when the
  source entity already shows the settings sent. It stops earlier, its
  timer cancelled, only on an event of the state management:
  - the source leaves `m`: a change of the source entity followed
    (`Sstm=>Ssrm_takeover`, [SRC-STATE-5](#src-state-5));
  - a new request (`Sstm=>Ssrm_mode_changed`);
  - the source becomes `UNUSABLE` (`Sstm=>Ssrm_unusable`).

  > **Why:** an integration may show a value sent at once, then the own
  > value of the device when it reads the device again, up to 10 s later
  > ([§3.1.4](#314-timers-and-durations)).
- How the AC entity computes the temperature targets (offsets, temperature steps, ranges),
  the target humidity, and remembers fan/swing per mode: [§1.3.5.3](#1353-temperature-targets),
  [§1.3.5.5](#1355-humidity), [§1.3.5.4](#1354-fan-and-swing-values).

### 1.3 AC entity behavior

The AC entity has four functions:

- **state management** (`ACstm`, [§1.3.2](#132-state-management)): its own state machine, which
  drives the sources;
- **mode management** (`ACmom`, [§1.3.3](#133-mode-management)): mono-source and bi-source modes,
  and the phases of a bi-source mode;
- **capabilities management** (`ACcam`, [§1.3.4](#134-capabilities-management)): its capabilities, from
  those of its sources;
- **settings management** (`ACsem`, [§1.3.5](#135-settings-management)): temperature targets and
  fan/swing settings.

They exchange internal events ([§1.3.1](#131-events)), handled as in [§1.1.3](#113-execution-model). The AC entity
sends to its sources when its queues are empty ([ENT-SEND-3](#ent-send-3)). The
AC entity judges the problems that need its state or several sources
(source unusable, temperatures) and tells the monitoring the same way
(MON-SEND, [§4.4](#44-problem-lifecycle-logs-and-events)). What the AC entity stores, used by several functions, is
gathered in [§1.3.6](#136-stored-data).

#### 1.3.1 Events

The events between the AC entity and the other actors, Home Assistant, the
user and the sensors are described in [§1.1.2](#112-events-and-data). Each event of the external
queue is given to every function of the AC entity ([EXEC-1](#exec-1)).

| Event | From → To | Meaning |
|---|---|---|
| `HA=>AC_start`, `HA=>AC_unload` | Home Assistant → AC entity | See [§1.1.2](#112-events-and-data). |
| `U=>AC_set_mode(m)`, `U=>AC_set_settings(s)`, `U=>AC_set_outside_control(c)` | user → AC entity | See [§1.1.2](#112-events-and-data). |
| `T=>AC_temperature(t)` | temperature sensor → AC entity | See [§1.1.2](#112-events-and-data). |
| `O=>AC_temperature(t)`, `O=>AC_forecast(f)` | outside temperature sensor → AC entity | See [§1.1.2](#112-events-and-data). |
| `H=>AC_humidity(h)` | humidity sensor → AC entity | See [§1.1.2](#112-events-and-data). |
| `S=>AC_undiscovered`, `S=>AC_off`, `S=>AC_on(m)`, `S=>AC_unusable`, `S=>AC_usable`, `S=>AC_settings(s)`, `S=>AC_temperature(t)`, `S=>AC_humidity(h)`, `S=>AC_capabilities`, `S=>AC_action(a)` | source → AC entity | See [§1.1.2](#112-events-and-data). Each one comes from one source. |
| `AC=>S_request(r)`, `AC=>S_settings(s)` | AC entity → source | See [§1.1.2](#112-events-and-data). Sent when the queues are empty ([ENT-SEND-3](#ent-send-3)). |
| `AC=>M_up(p)`, `AC=>M_down(p)` | AC entity → monitoring | See [§1.1.2](#112-events-and-data). Sent when the queues are empty ([MON-SEND-1](#mon-send-1)). |
| `AC=>XS_set_value(v)` | AC entity → external sensor entity | See [§1.1.2](#112-events-and-data). Sent at once ([ENT-EXT-1](#ent-ext-1)). |
| `AC=>O_get_forecast` | AC entity → outside temperature sensor | See [§1.1.2](#112-events-and-data). Sent at once ([ENT-OUT-2](#ent-out-2)). |
| `XS=>AC_usable`, `XS=>AC_call_failed` | external sensor entity → AC entity | See [§1.1.2](#112-events-and-data). Each one comes from one external sensor entity. |

Timers of the AC entity:

| Event | Timer of | Meaning |
|---|---|---|
| `ACsem_resend_timeout` | settings management | End of `external_sensor_resend_timer` ([ENT-EXT-4](#ent-ext-4)). |
| `ACsem_forecast_timeout` | settings management | End of the forecast timer, every 30 min ([ENT-OUT-2](#ent-out-2)). |

Between the functions of the AC entity (abbreviations: [§1.1.2](#112-events-and-data)):

| Event | From → To | Meaning |
|---|---|---|
| `ACcam=>ACsem_capabilities_changed(m)` | capabilities management → settings management | The capabilities of the mode `m` changed ([ENT-CAP-7](#ent-cap-7)): the kept targets are brought back in line ([ENT-TGT-4](#ent-tgt-4)), the fan/swing memory is checked ([ENT-FANV-3](#ent-fanv-3)), the settings expected from the active source are computed again. |
| `ACsem=>ACmom_targets_changed` | settings management → mode management | The temperature targets changed: set by the user, taken from a source (takeover), or brought back in line on a change of capabilities. Sent once the new targets are kept. The mode management checks again what depends on them: the rest of a mono-source mode ([§1.3.3.2](#1332-mono-source-mode)) and the phase of a bi-source `heat_cool` ([ENT-PHASE-2](#ent-phase-2)). |
| `ACstm=>ACmom_entered(takeover)` | state management → mode management | Sent on each entry of `ON(m)`: the algorithm of `m` starts ([ENT-TYPE-7](#ent-type-7)). `takeover` is true when `ON(m)` is entered on a takeover (`S=>AC_on`, [ENT-STATE-5](#ent-state-5)). |
| `ACstm=>ACmom_left` | state management → mode management | Sent on each exit of `ON(m)`: the algorithm of `m` stops ([ENT-TYPE-7](#ent-type-7)). |

Data read ([§1.1.2](#112-events-and-data)): from a source, `state@S`, `capabilities@S`,
`temperature@S`, `humidity@S`, `action@S`, `settings@S`; from the
temperature sensor, `temperature@T`; from the outside temperature
sensor, `temperature@O`; from the humidity sensor, `humidity@H`; from an external sensor entity, `attributes@XS`. The
guards and activities that name the state of a
source (`OFF`, `ON(x)`, `UNUSABLE`, `UNDISCOVERED`, available) read it in
`state@S`.

The words source of `m`, active source, available and served / foreign
are defined in the glossary ([§0](#0-glossary)).

#### 1.3.2 State management

##### 1.3.2.1 State machine

Activities on the transitions:

| Activity | What the AC entity expects (ENT-SEND) |
|---|---|
| `AC.apply(m)` | The source of `m` is left to the algorithm of `m` (`AC.run` or `AC.rest`, [ENT-TYPE-6](#ent-type-6)); for a bi-source `heat_cool`, its two phase sources (`AC.apply(p)`, [§1.3.3.3](#1333-bi-source-mode)).<br> Every other source not `UNDISCOVERED` (`UNUSABLE` included) is expected `off`. |
| `AC.apply(off)` | Every source not `UNDISCOVERED` (`UNUSABLE` included) is expected `off`. |
| `AC.follow(S)` | Takeover by `S` in a **served** mode only. What `S` reported is adopted ([ENT-SEND-2](#ent-send-2)). Every other source not `UNDISCOVERED` (`UNUSABLE` included) is expected `off`. |

**Sending to the sources.** The activities above, and the rules of the
AC entity that send something to a source ([ENT-SET-1](#ent-set-1), [ENT-CAP-7](#ent-cap-7), [ENT-TGT-8](#ent-tgt-8),
[ENT-FANV-6](#ent-fanv-6), [ENT-FANV-7](#ent-fanv-7)…), say what the AC entity expects from it. The
sending itself follows these rules.

- **ENT-SEND-1**<a id="ent-send-1"></a> The AC entity keeps, for each source `S`, what it
  **expects** from it, `expected(S)`: a state, `off` or a source mode,
  and, for the active source, the settings of its mode. The activities and
  the rules of the AC entity only change `expected(S)`: nothing is sent while
  an event is handled.
- **ENT-SEND-2**<a id="ent-send-2"></a> The AC entity also keeps what each source **has** from it,
  `sent(S)`: the last state and settings sent to it, or reported by it.
  - A state or settings reported by a source are written in both
    `expected(S)` and `sent(S)`: `S=>AC_off`, `S=>AC_on(x)` served or
    foreign, and `S=>AC_settings` from the active source. They are not
    sent back ([ENT-TGT-9](#ent-tgt-9)), and a foreign mode is tolerated until an
    activity changes `expected(S)` again ([ENT-STATE-5](#ent-state-5)).
    - Except a fan/swing value reported for a capability just discovered,
      while the AC entity has a remembered value for it ([ENT-FANV-5](#ent-fanv-5)): it is
      written in `sent(S)` only, and the remembered value is sent.
  - A request for another state empties the settings in `sent(S)`: the
    source withdraws them ([SRC-SET-1](#src-set-1)).
  - At `HA=>AC_start`, `sent(S)` is empty: everything is sent again
    ([SRC-STATE-10](#src-state-10)).
- **ENT-SEND-3**<a id="ent-send-3"></a> When its queues are empty ([EXEC-1](#exec-1)), the AC entity sends to
  each source the difference between `expected(S)` and `sent(S)`, then
  writes `expected(S)` in `sent(S)`:
  - the request first, if the state differs (`AC=>S_request`);
  - then, in one `AC=>S_settings`, the settings that differ.

  An `UNDISCOVERED` source gets nothing, not even `off`.

  Only the final state counts: a value decided while an event is handled,
  and replaced before the queues are empty, is not sent. Examples:
  - a setting for the source of a phase just left: only `off` is sent;
  - a target brought back in line on a change of capabilities, then taken
    over by the source in the same update ([ENT-TGT-4](#ent-tgt-4)).

  > **Why nothing to an `UNDISCOVERED` source:** its modes are refused
  > ([ENT-HVAC-2](#ent-hvac-2)), and it enters `OFF` when it is discovered
  > ([SRC-STATE-8](#src-state-8)).

```mermaid
stateDiagram-v2
    direction TB
    state "INIT<br/>shown unavailable" as INIT
    state "NO_SOURCE<br/>shown unavailable" as NOSRC
    state start_choice <<choice>>

    [*] --> INIT : HA=>AC_start
    INIT --> start_choice : S=>AC_undiscovered, S=>AC_off, S=>AC_on(m), S=>AC_unusable [every source has reported its first state]
    start_choice --> NOSRC : [no source available]
    start_choice --> OPER : [otherwise]
    NOSRC --> OPER : S=>AC_usable, S=>AC_off
    OPER --> NOSRC : S=>AC_unusable [no source available]

    state OPER {
        state "OFF<br/>shown off" as OFF
        state "ON(m)<br/>shown m" as ON
        state "WAITING(m)<br/>shown unknown" as WAIT
        state resume <<choice>>

        [*] --> resume
        resume --> OFF : [stored mode off, or none, or every source of m UNDISCOVERED] / AC.apply(off)
        resume --> ON : [stored mode m, source of m available] / AC.apply(m)
        resume --> WAIT : [stored mode m, no source of m available, one UNUSABLE] / AC.apply(m)

        OFF --> ON : U=>AC_set_mode(m) [source of m available] / AC.apply(m)
        OFF --> ON : S=>AC_on(m) from S [served] / AC.follow(S)
        OFF --> OFF : S=>AC_on(x) [foreign] / log
        OFF --> OFF : U=>AC_set_mode(off) / nothing

        ON --> OFF : U=>AC_set_mode(off) / AC.apply(off)
        ON --> OFF : S=>AC_off from the active source
        ON --> OFF : S=>AC_on(x) from the active source [foreign] / log
        ON --> ON : S=>AC_on(x) from another source [foreign] / log
        ON --> ON : U=>AC_set_mode(m2) [m2 ≠ m, source of m2 available] / AC.apply(m2)
        ON --> ON : U=>AC_set_mode(m) [same mode] / nothing
        ON --> ON : S=>AC_on(m2) from S [served] / AC.follow(S)
        ON --> WAIT : S=>AC_unusable from one source of the mode [mono-source, or no phase source available]

        WAIT --> ON : S=>AC_usable, S=>AC_off from a source of the mode (bi-source, either phase source)
        WAIT --> ON : U=>AC_set_mode(m2) [source of m2 available] / AC.apply(m2)
        WAIT --> ON : S=>AC_on(m2) from S [served] / AC.follow(S)
        WAIT --> OFF : U=>AC_set_mode(off) / AC.apply(off)
        WAIT --> WAIT : S=>AC_on(x) [foreign] / log
        WAIT --> WAIT : U=>AC_set_mode(m) [same mode] / nothing
    }
```

- **ENT-STATE-1**<a id="ent-state-1"></a> The AC entity stores its mode (`off` or `m`), saved across
  restarts. `INIT` and `NO_SOURCE` keep it.
- **ENT-STATE-2**<a id="ent-state-2"></a> The AC entity also stores its **last used mode**: the mode of
  its last `ON(m)`, `heat_cool` for a bi-source `heat_cool`. It is saved
  across restarts. It is used:
  - by `turn_on`, which asks for the last used mode, or for the first
    configured mode when no mode was ever used (`U=>AC_set_mode`). A
    last used mode no longer configured counts as none ([ENT-INIT-4](#ent-init-4));
  - in `OFF`, for the temperature targets shown and set when the AC entity
    has no low/high: those of "the mode `turn_on` would start"
    ([ENT-TGT-7](#ent-tgt-7), [ENT-TGT-11](#ent-tgt-11));
  - in `OFF`, for the reference temperature: the last used source
    ([ENT-REF-2](#ent-ref-2)).
- **ENT-STATE-3**<a id="ent-state-3"></a> **A change asked by the user** (`U=>AC_set_mode`) is sent to
  the sources (`AC.apply`). **A change coming from a source** (`S=>AC_*`) is
  followed, and nothing is sent to that source: the source wins, it is a
  takeover. The other sources are still turned off (`AC.follow`).
- **ENT-STATE-4**<a id="ent-state-4"></a> A user mode change goes to the mode asked if its source is
  available (`OFF` or `ON`). `off` is always accepted. Otherwise it is
  refused with an error.
  - A user request for the current mode does nothing: nothing sent, no
    error. This holds for `m` in `ON(m)` and in `WAITING(m)`, where the
    AC entity already waits for its source, and for `off` in `OFF`. Except
    at rest, where it forces the active source to run ([ENT-MONO-3](#ent-mono-3),
    [ENT-PHASE-9](#ent-phase-9)).

    > **Why:** an automation that repeats the mode, such as a schedule
    > setting `heat` every morning, does not turn off a tolerated foreign
    > source ([ENT-STATE-5](#ent-state-5)), nor choose the phase of a bi-source
    > `heat_cool` again ([ENT-WANT-6](#ent-want-6)), nor get an error while the source
    > is away.
- **ENT-STATE-5**<a id="ent-state-5"></a> A source mode change:
  - `S=>AC_on(x)` **served**: takeover, the AC entity goes to `ON(x)` and
    turns the other sources off (`AC.follow`). `x` can be the current
    mode: a resting source turned back on from its device. The AC entity
    then leaves `ON(x)` and enters it again ([ENT-MONO-4](#ent-mono-4)). The transition
    `ON --> ON : S=>AC_on(m2) from S [served]` of the diagram covers it,
    with `m2` = `m`;
  - `S=>AC_on(x)` **foreign** from the currently active source, which
    left its mode for a foreign one: the AC entity goes `OFF`. Nothing is
    sent to any source: the source keeps running;
  - `S=>AC_on(x)` **foreign** from any other source: nothing happens. It
    is logged and listed in the `foreign_modes` attribute;
  - `S=>AC_off` from the active source: the AC entity goes `OFF`.

  A source in a foreign mode is **tolerated until the AC entity next sends
  requests**: nothing is sent to it on the foreign change, but every
  `AC.apply` and `AC.follow` turns off each source not `OFF`, the foreign one
  included. This happens on:
  - a mode change by the user;
  - a takeover by another source (`AC.follow`);
  - a phase switch of a bi-source `heat_cool` (`AC.apply(p)`);
  - a start or a reload: `resume` makes an `AC.apply` ([ENT-INIT-1](#ent-init-1),
    [ENT-INIT-4](#ent-init-4)).

  A foreign source that goes `UNUSABLE` and comes back resends its stored
  state ([SRC-STATE-7](#src-state-7)). It is the foreign mode if no `AC.apply` or
  `AC.follow` happened meanwhile. Otherwise it is `off`: the request was
  stored ([SRC-STATE-4](#src-state-4)).
- **ENT-STATE-6**<a id="ent-state-6"></a> Main states: `INIT`, `OPER` (sub-states `OFF`, `ON(m)`,
  `WAITING(m)`) and `NO_SOURCE`. Entering `OPER` goes through the choice
  `resume`. `no source available` leaves `OPER` for `NO_SOURCE`, whatever
  the sub-state, and wins over the other transitions.
- **ENT-STATE-7**<a id="ent-state-7"></a> The algorithm of the mode runs in the mode management, in
  parallel; the state management starts and ends it ([ENT-TYPE-7](#ent-type-7)). Bi-source mode: "source of `m` available" means at
  least one of the two sources available ([ENT-TYPE-4](#ent-type-4)).
- **ENT-STATE-8**<a id="ent-state-8"></a> `turn_on` only acts in `OFF`:
  - in `OFF`, it asks for the last used mode ([ENT-STATE-2](#ent-state-2));
  - in `ON(m)` and `WAITING(m)`, it does nothing, no request and no
    error: the AC entity is already on, or waits for its source;
  - in `INIT` and `NO_SOURCE`, the AC entity is `unavailable`, so Home
    Assistant does not call it ([ENT-NOSRC-3](#ent-nosrc-3)).

##### 1.3.2.2 INIT state

- **ENT-INIT-1**<a id="ent-init-1"></a> At `HA=>AC_start`, the AC entity waits until every source has
  reported its first state ([SRC-STATE-1](#src-state-1)): `S=>AC_undiscovered`, `S=>AC_off`,
  `S=>AC_on(m)` or `S=>AC_unusable`. A source in `UNDISCOVERED` counts.
  Then:
  - its kept targets are brought back in line with the temperature step and the
    range ([ENT-TGT-4](#ent-tgt-4));
  - it goes to its stored mode if it can, else `OFF`: this is the choice
    `resume`. It resynchronizes the sources (`AC.apply`).
- **ENT-INIT-2**<a id="ent-init-2"></a> Stored mode `m` whose source is `UNDISCOVERED`, both phase
  sources for a bi-source mode: `OFF`.

  > **Why:** this should not happen: a configuration change sets the
  > AC entity to `OFF` ([ENT-INIT-4](#ent-init-4)), and a source discovered stays
  > discovered. It covers lost or corrupted stored data ([SRC-DATA-5](#src-data-5),
  > [ENT-DATA-2](#ent-data-2)).
- **ENT-INIT-3**<a id="ent-init-3"></a> Shows: the AC entity is **`unavailable`**: no mode, no action,
  no temperature target and no setting.
- **ENT-INIT-4**<a id="ent-init-4"></a> A change of the configuration reloads the entry and **sets
  the AC entity to `OFF`**: its stored mode becomes `off`, and the phase is
  forgotten ([ENT-PHASE-1](#ent-phase-1)). The change is made in the options, or in the
  YAML for an entry changed there ([CFG-YAML-3](#cfg-yaml-3)). The reload then goes
  through `INIT` as when Home Assistant starts, with the stored data, the
  last used mode and the settings. `resume` turns the sources off
  (`AC.apply(off)`).
  - If the last used mode is no longer configured, it is forgotten: the
    AC entity is as if no mode was ever used ([ENT-STATE-2](#ent-state-2)). `turn_on` asks
    for the first configured mode, and in `OFF` the temperature targets
    are those of that mode ([ENT-TGT-7](#ent-tgt-7), [ENT-TGT-11](#ent-tgt-11)) and the reference
    temperature is read on the first available source ([ENT-REF-2](#ent-ref-2)).
  - A source entity removed from the configuration is no longer managed.
    If it runs, it keeps running: the AC entity only sends requests to its
    configured sources. Its stored data is dropped ([SRC-DATA-9](#src-data-9)).
  - A reload without configuration change, asked from Home Assistant,
    and a YAML entry imported again unchanged at start ([CFG-YAML-1](#cfg-yaml-1)), are
    restarts: the stored mode is resumed.

  > **Why `OFF`:** a new configuration stays simple. No mode is resumed
  > with sources that changed, and a new source, `UNDISCOVERED`, never
  > gets a request ([ENT-SEND-3](#ent-send-3)).
- **ENT-INIT-5**<a id="ent-init-5"></a> In `INIT`, the state management only handles the first
  state of each source ([ENT-INIT-1](#ent-init-1)). Another `S=>AC_*` event from a
  source would be ignored by the state management: the choice `resume`
  reads the state of the sources (`state@S`) and resynchronizes them
  ([SRC-STATE-10](#src-state-10)). The other functions still handle their events
  ([EXEC-1](#exec-1)), such as `S=>AC_capabilities` ([ENT-CAP-7](#ent-cap-7)) and
  `T=>AC_temperature` for the external sensors ([ENT-EXT-1](#ent-ext-1)).

  > **Why no other event is expected:** the start is one stimulus
  > ([EXEC-4](#exec-4)).

##### 1.3.2.3 OFF state

Every source is asked to be off, except an `UNDISCOVERED` one, which gets
nothing ([ENT-SEND-3](#ent-send-3)), and a source turned on since in a foreign mode,
tolerated until the AC entity next sends requests ([ENT-STATE-5](#ent-state-5)).

- **ENT-OFF-1**<a id="ent-off-1"></a> Shows:
  - the AC entity is not `unavailable`;
  - `hvac_mode` `off`, and `hvac_action` `off`;
  - the capabilities and settings of [§1.3.4](#134-capabilities-management) and [§1.3.5](#135-settings-management).

##### 1.3.2.4 ON(m) state

The active source runs or rests, as the algorithm of `m` decides
([ENT-TYPE-6](#ent-type-6)); every other source is asked to be off, with the same
exceptions as in `OFF` ([§1.3.2.3](#1323-off-state)).

- **ENT-ON-1**<a id="ent-on-1"></a> Shows:
  - the AC entity is not `unavailable`;
  - `hvac_mode` `m`;
  - the `hvac_action` of the active source, the phase source for a
    bi-source mode;
  - the capabilities and settings of `m` ([§1.3.4](#134-capabilities-management), [§1.3.5](#135-settings-management)).
- **ENT-ON-2**<a id="ent-on-2"></a> `hvac_action`:
  - it is read on the active source (`action@S`) each time the
    active source changes or comes back: entry of `ON(m)`, phase switch
    of a bi-source `heat_cool`, return of the phase source from
    `UNUSABLE` (`WAITING_PHASE(p)` → `PHASE(p)`);
  - it then follows `S=>AC_action(a)` from the active source; those of
    the other sources are ignored;
  - it is shown as the source entity shows it, also during a mode request
    confirmation and `SETTLE`: it may still be the action of the previous
    mode;
  - `None` when the source entity has none, or is not usable
    (`WAITING_PHASE(p)`). The Home Assistant card then shows the mode
    instead of the action;
  - `idle` while the active source rests ([ENT-TYPE-6](#ent-type-6)).

##### 1.3.2.5 WAITING(m) state

The source of the current mode `m` is `UNUSABLE`; the mode is kept.

- **ENT-WAIT-1**<a id="ent-wait-1"></a> `WAITING(m)` is entered:
  - from `ON(m)`, on `S=>AC_unusable` from the active source. For a
    bi-source mode, once no phase source is available ([ENT-PHASE-6](#ent-phase-6));
  - by the choice `resume`, when no source of `m` is available and one is
    `UNUSABLE`.

  It is left:
  - for `ON(m)` when the source is back: `S=>AC_usable`, or `S=>AC_off`
    from a phase source. The source resynchronizes itself ([SRC-STATE-7](#src-state-7)),
    and its settings are kept ([SRC-SET-1](#src-set-1));
  - when the user asks for another mode or `off`;
  - on a takeover by another source;
  - for `NO_SOURCE`, when no source is available any more ([ENT-STATE-6](#ent-state-6)).
- **ENT-WAIT-2**<a id="ent-wait-2"></a> Shows:
  - the AC entity is not `unavailable`;
  - `hvac_mode` and `hvac_action` unknown (`None`);
  - the capabilities and settings of `m`, as last known ([§1.3.4](#134-capabilities-management),
    [§1.3.5](#135-settings-management)).

  The `monitoring_sources` binary sensor ([§4.2](#42-sources-monitoring_sources)) tells which source is
  away.

##### 1.3.2.6 NO_SOURCE state

No source is available: every source is `UNUSABLE` or `UNDISCOVERED`.

- **ENT-NOSRC-1**<a id="ent-nosrc-1"></a> Entered from `INIT` ([ENT-INIT-1](#ent-init-1)) or from `OPER`
  ([ENT-STATE-6](#ent-state-6)) when no source is available. Left as soon as a source
  becomes available (`S=>AC_usable`, `S=>AC_off`), through the choice
  `resume` ([§1.3.2.1](#1321-state-machine)): the sources are resynchronized (`AC.apply`).
- **ENT-NOSRC-2**<a id="ent-nosrc-2"></a> Shows: the AC entity is **`unavailable`**: no mode, no
  action, no temperature target and no setting. The stored mode is kept
  for the return.
- **ENT-NOSRC-3**<a id="ent-nosrc-3"></a> No user event in `NO_SOURCE`, nor in `INIT`: Home
  Assistant does not call a service on an `unavailable` entity. The call
  is skipped without error, also from an automation.
- **ENT-NOSRC-4**<a id="ent-nosrc-4"></a> In `NO_SOURCE`, the state management only handles the
  exits (`S=>AC_usable`, `S=>AC_off`). A source discovered `UNUSABLE`
  (`S=>AC_unusable`) leaves the AC entity in `NO_SOURCE`. The sources send
  nothing else to the state management: an `UNUSABLE` or `UNDISCOVERED`
  source reports no state, setting, temperature or action ([SRC-STATE-11](#src-state-11),
  [SRC-STATE-12](#src-state-12)). `S=>AC_capabilities` is handled by the capabilities
  management ([ENT-CAP-7](#ent-cap-7)).

#### 1.3.3 Mode management

##### 1.3.3.1 Mode algorithms

In `ON(m)`, the mode management runs the algorithm of `m`. It decides
what the active source does ([ENT-TYPE-6](#ent-type-6)). The configuration ([§3.1.2](#312-modes),
[CFG-MODE-1](#cfg-mode-1) to [CFG-MODE-5](#cfg-mode-5), [§3.1.3](#313-temperature-readings)) sets the type of each mode, and so its
algorithm:

| Mode | Configuration | Type | Sources | Rest |
|---|---|---|---|---|
| `heat`, `cool` | `<mode>_entity` set | mono-source ([§1.3.3.2](#1332-mono-source-mode)) | its source | from the outside temperature ([ENT-MONO-1](#ent-mono-1)) |
| `heat_cool`, `auto`, `dry`, `fan_only` | `<mode>_entity` set | mono-source ([§1.3.3.2](#1332-mono-source-mode)) | its source | never ([ENT-MONO-1](#ent-mono-1)) |
| `heat_cool` | no `heat_cool_entity`, `heat_entity` and `cool_entity` set | **bi-source** ([§1.3.3.3](#1333-bi-source-mode)) | the heat source (phase `heat`) and the cool source (phase `cool`) | from the outside temperature ([ENT-WANT-5](#ent-want-5)) |
| any | no source | not listed | — | — |

- **ENT-TYPE-1**<a id="ent-type-1"></a> Whether a mode is mono-source or bi-source is set by the
  **configuration only** ([CFG-MODE-3](#cfg-mode-3)). It never changes while running,
  only when the configuration changes and the entry is reloaded
  ([ENT-INIT-4](#ent-init-4)). The same mode can be either, depending on the
  configuration: today only `heat_cool`.
- **ENT-TYPE-2**<a id="ent-type-2"></a> Mono-source mode `m`: the source mode is `m`; the active
  source is the source of `m`.
- **ENT-TYPE-3**<a id="ent-type-3"></a> Bi-source mode: two sources, one per **phase** (`heat`,
  `cool`); one runs at a time ([§1.3.3.3](#1333-bi-source-mode)). The source mode is the phase; the
  active source is the source of the phase. Both sources can be the same
  entity: a heat pump switches its own mode.
- **ENT-TYPE-4**<a id="ent-type-4"></a> A bi-source mode is available as long as at least one of
  its two sources is available ([ENT-HVAC-3](#ent-hvac-3)); when none is, a user request
  for it is refused ([ENT-STATE-4](#ent-state-4)). A source that does not offer its phase
  is `UNUSABLE` ([SRC-UNUS-2](#src-unus-2)).
- **ENT-TYPE-5**<a id="ent-type-5"></a> In `ON(heat_cool)` bi-source, a mode change made on one
  of the two phase sources (`S=>AC_on(x)`, `x` = `heat` or `cool`) is a
  takeover: the source wins, and the AC entity leaves `heat_cool` for the
  **mono-source** mode `x` (`ON(x)`). Examples:
  - phase `heat`, the AC (cool source) is set to `cool` on its remote →
    `ON(cool)`;
  - phase `heat`, a heat pump serving both is set to `cool` on its
    remote → `ON(cool)`;
  - phase `cool`, the radiator (heat source) is turned on in `heat` →
    `ON(heat)`.

  A phase source set to `heat_cool` is in a foreign mode ([§0](#0-glossary)), handled
  as in [ENT-STATE-5](#ent-state-5).

  Setting the phase source to the mode it already runs, such as a
  radiator set to `heat` in phase `heat`, changes nothing on the source
  entity: no event, and the AC entity stays `heat_cool`.

- **ENT-TYPE-6**<a id="ent-type-6"></a> **Run and rest.** The state management leaves the active
  source to the algorithm of `m` (`AC.apply(m)`, [§1.3.2.1](#1321-state-machine)). The algorithm
  makes it run or rest from the entry of `ON(m)` ([ENT-TYPE-7](#ent-type-7)), and
  switches it between the two later:
  - **Run** (`AC.run`): the active source is expected in its source mode,
    with the settings of that mode ([§1.3.5](#135-settings-management)).
  - **Rest** (`AC.rest`): the active source is expected `off`. The AC entity
    stays in `ON(m)`, and shows `hvac_action` `idle` ([ENT-ON-2](#ent-on-2)).

  The other sources stay as expected. At rest, the settings of `m` stay
  shown and can be changed. They are sent with the next `AC.run`.

  > **Why `idle`:** the AC entity regulates in `m`, but has nothing to do.
  > It is the action of a Home Assistant thermostat in its mode with its
  > heater off. `off` is for `hvac_mode` `off`.

- **ENT-TYPE-7**<a id="ent-type-7"></a> **Sub-machine of `ON(m)`.** The algorithm of `m` is a
  sub-machine of `ON(m)` ([§1.3.2.1](#1321-state-machine)). It starts at each entry of `ON(m)`,
  from its initial state (`[*]` in its diagram), and stops at each exit.
  Outside `ON(m)` it does not run, and asks nothing of the sources. An
  exit is:
  - another mode, or `off`;
  - `WAITING(m)` or `NO_SOURCE`;
  - a takeover, even in `m` ([ENT-STATE-5](#ent-state-5)).
  - It runs in the mode management. The state management drives it from
    its own transitions: it sends `ACstm=>ACmom_entered(takeover)` on each
    entry of `ON(m)`, and `ACstm=>ACmom_left` on each exit.
  - Its stored data, the phase and `forced` ([§1.3.6](#136-stored-data)), belongs to the
    stored mode. It is kept while the stored mode stays `m`: in
    `WAITING(m)`, in `NO_SOURCE` and across a restart. It is cleared when
    the stored mode changes.

##### 1.3.3.2 Mono-source mode

The algorithm of every mono-source mode. The active source runs, and
rests when it has nothing to do: in `heat` and `cool`, from the outside
temperature ([§1.3.5.6](#1356-outside-temperature)).

###### 1.3.3.2.1 Concepts

- **Room temperature**: the reference temperature
  ([§1.3.5.1](#1351-reference-temperature)).
- **Rest zone** ([ENT-MONO-1](#ent-mono-1)): the outside temperatures that keep the room at
  its target on their own.
- **Room zone** ([ENT-MONO-1](#ent-mono-1)): the room temperatures where the room needs
  nothing, `room_gap` past the target. Near the target, the device
  regulates alone.
- Only `heat` and `cool` have zones. The source of the other modes
  always runs.

For `heat`:

```text
Room temperature
                    t + room_gap − hyst   t + room_gap
  ───────────────────────────┼──────────────────┼────────────────────▶
              RUN            │       kept       │      in zone
                                                └──── room zone ─────▶

Outside temperature
                      t + gap − hyst         t + gap
  ───────────────────────────┼──────────────────┼────────────────────▶
              RUN            │       kept       │      in zone
                                                └──── rest zone ─────▶
```

- `t`: the target;
- `gap`: `outside_gap`; `hyst`: `rest_hysteresis`.

For `cool`, the zones are below the target (`t − room_gap`, `t − gap`).

The source rests when both temperatures are in their zone. It runs
again when one of them is in `RUN`. In the `kept` bands, nothing
changes: they keep the source from switching back and forth.

Example, `heat`, target 20, `room_gap` 1.5, `outside_gap` 3 and
`rest_hysteresis` 0.5:

```text
Room temperature
                            21                21.5
  ───────────────────────────┼──────────────────┼────────────────────▶
              RUN            │       kept       │      in zone
                                                └──── room zone ─────▶

Outside temperature
                           22.5                23
  ───────────────────────────┼──────────────────┼────────────────────▶
              RUN            │       kept       │      in zone
                                                └──── rest zone ─────▶
```

###### 1.3.3.2.2 Algorithm

A sub-machine of `ON(m)` ([ENT-TYPE-7](#ent-type-7)). Its states:

- `RUN`: the active source runs;
- `REST`: the active source rests;
- `FORCED`: the active source runs, forced ([ENT-MONO-3](#ent-mono-3)).

Guards:

- **rest**: the outside temperature is usable ([ENT-OUT-4](#ent-out-4)) and in the rest
  zone, and the reference temperature is in the room zone;
- **return**: the outside temperature is not usable, or one of the two
  is out of its zone by `rest_hysteresis` or more;
- **forced** (at the entry), one of:
  - the stored flag `forced` ([§1.3.6](#136-stored-data)) is true, and **return** is false;
  - the entry is a takeover (`takeover` of `ACstm=>ACmom_entered`,
    [§1.3.1](#131-events)), and **rest** is true: the user has just turned the device
    on ([ENT-MONO-4](#ent-mono-4)).

Events of the diagram:

- **check**: an event that can change **rest** or **return**:
  a change of the outside temperature ([ENT-OUT-1](#ent-out-1)) or of the reference
  temperature ([ENT-REF-7](#ent-ref-7)), `ACsem=>ACmom_targets_changed`,
  `U=>AC_set_outside_control`;
- **force**: a request for the current mode (`U=>AC_set_mode(m)`,
  [ENT-MONO-3](#ent-mono-3)).

```mermaid
stateDiagram-v2
    direction LR
    state "RUN" as R
    state "REST" as S
    state "FORCED" as F
    state entering <<choice>>
    [*] --> entering
    entering --> F : [forced] / AC.run, forced ← true, save
    entering --> S : [rest, not forced] / AC.rest
    entering --> R : [otherwise] / AC.run, forced ← false, save
    R --> S : check [rest] / AC.rest
    S --> R : check [return] / AC.run
    S --> F : force / AC.run, forced ← true, save
    F --> R : check [return] / forced ← false, save
```

In `[rest, not forced]`, the flag `forced` is already false.

###### 1.3.3.2.3 Details

- **ENT-MONO-1**<a id="ent-mono-1"></a> **Zones.**

  | Mode | Rest zone (outside) | Room zone |
  |---|---|---|
  | `heat` | the target plus `outside_gap`, and above | the target plus `room_gap`, and above |
  | `cool` | the target minus `outside_gap`, and below | the target minus `room_gap`, and below |
  | other modes | none: the source always runs | none |

  > **Why:** in the rest zone, the outside temperature alone keeps the
  > room at its target. The room zone covers the rest: a room still cold
  > after the night, or warmed by the sun or people. Its gap leaves the
  > regulation near the target to the device, whose own algorithm knows
  > it better. The zones follow the target. Only `heat` and `cool` have
  > zones: with a target range (`heat_cool`, `auto`), the device switches
  > between heating and cooling itself; `auto` with one target has no
  > known direction; `dry` and `fan_only` do not aim at a temperature.

- **ENT-MONO-2**<a id="ent-mono-2"></a> **Rest.** In `REST`, the active source rests
  ([ENT-TYPE-6](#ent-type-6)). The AC entity shows `outside_rest` `true` ([§2.2](#22-attributes-of-the-ac-entity)).

- **ENT-MONO-3**<a id="ent-mono-3"></a> **Forcing once.** At rest, a user request for the
  current mode (`U=>AC_set_mode(m)`) makes the source run again. The
  forcing ends:
  - on **return** (above), also after a change of the target: the next
    rest applies again;
  - when the stored mode changes ([ENT-TYPE-7](#ent-type-7)). A restart keeps it.

  > **Why kept at a restart:** the user asked for the source to run. A
  > restart is not a new choice.

- **ENT-MONO-4**<a id="ent-mono-4"></a> **Forcing from the device.** A source turned on from its
  device in a mode `x` is a takeover: the AC entity enters `ON(x)`
  ([ENT-STATE-5](#ent-state-5)). When **rest** is true for `x`, it enters it in `FORCED`. The
  forcing ends as in [ENT-MONO-3](#ent-mono-3). It is the same for the resting source
  turned back on in `m`: the AC entity leaves `ON(m)` and enters it again
  ([SEQ-9](#seq-9)).

  > **Why:** the user who turns a device on wants it to run. Put at rest
  > a few seconds later, it would look broken: on the device, nothing
  > shows why.

##### 1.3.3.3 Bi-source mode

When `heat_cool` is bi-source (no `heat_cool_entity`, [CFG-MODE-3](#cfg-mode-3)), it uses the heat
and cool sources, one per phase:

```mermaid
flowchart LR
    H[heat] --> R["heat source<br/>(heat_entity)"]
    C[cool] --> AC["cool source<br/>(cool_entity)"]
    HC["heat_cool (bi-source)"] -. phase heat .-> R
    HC -. phase cool .-> AC
```

Its sub-machine of `ON(heat_cool)` ([ENT-TYPE-7](#ent-type-7)) chooses the phase. With
the outside temperature, it anticipates the phase and puts both phase
sources at rest ([ENT-WANT-5](#ent-want-5)).

###### 1.3.3.3.1 State machine

Its states are written with the current phase `p` (`heat` or `cool`):

- `PHASE(p)`: the source of `p` is available and runs `p`;
- `WAITING_PHASE(p)`: the source of `p` is `UNUSABLE`. The phase `p` is
  kept, and its source gets the request when it comes back ([SRC-STATE-4](#src-state-4)),
  like `WAITING(m)` for a mode;
- `REST(p)`: both phase sources rest ([ENT-PHASE-8](#ent-phase-8)). The phase `p` is
  kept: it is shown, and it runs on a forcing ([ENT-PHASE-9](#ent-phase-9)).

`p'` is the other phase (`cool` when `p` is `heat`, and the reverse).

The AC entity chooses the phase from the room temperatures, the temperature
targets and the outside temperature (`AC.wanted`, [§1.3.3.3.2](#13332-wanted-phase)). The
settings management tells it when the temperature targets have changed:
by the user, by a takeover, or on a change of capabilities
(`ACsem=>ACmom_targets_changed`, [§1.3.1](#131-events)).

Entering a phase `p` is written `AC.apply(p)`. It sets what the AC entity
expects from each source (`expected(S)`), sent to the sources as in
ENT-SEND ([§1.3.2.1](#1321-state-machine)):

- the source of `p` runs (`AC.run`, [ENT-TYPE-6](#ent-type-6)), except in `REST(p)`,
  where it rests (`AC.rest`);
- every other source not `UNDISCOVERED` ([ENT-SEND-3](#ent-send-3)) is expected `off`,
  the source of the other phase included. Except when both phases use the
  same entity (a heat pump): it is just expected in the other mode.

Notation of the diagram:

- **check**: an event that checks the phase ([ENT-PHASE-2](#ent-phase-2));
- **force**: a request for `heat_cool` in `REST(p)`; it sets `forced`
  ([ENT-PHASE-9](#ent-phase-9));
- **w**: the answer of `AC.wanted`: `heat`, `cool` or `rest`
  ([§1.3.3.3.2](#13332-wanted-phase));
- **w phase**: `w` is `heat` or `cool`; **available**, **UNUSABLE**: the
  state of its source ([ENT-PHASE-7](#ent-phase-7)).

`rest` is not a phase: `REST(p)` keeps `p`. At the entry, `p` is the
phase of [ENT-WANT-6](#ent-want-6).

```mermaid
stateDiagram-v2
    direction LR
    state "PHASE(p)" as P
    state "WAITING_PHASE(p)" as W
    state "REST(p)" as R
    state apply <<choice>>
    [*] --> apply : w ← AC.wanted(entering)
    P --> apply : check [w ≠ p]
    W --> apply : check [w ≠ p]
    R --> apply : check [w ≠ rest], force
    apply --> R : [w rest] / save, AC.apply(p)
    apply --> P : [w phase, available] / p ← w, save, AC.apply(p)
    apply --> W : [w phase, UNUSABLE] / p ← w, save, AC.apply(p)
    P --> W : S=>AC_unusable from the source of p
    W --> P : S=>AC_usable from the source of p
```

The AC entity leaves `ON(heat_cool)` when no phase source is available: it
goes to `WAITING(heat_cool)` ([ENT-PHASE-6](#ent-phase-6)). It also leaves it when a
phase source is changed from its device: a takeover ([ENT-PHASE-4](#ent-phase-4)).

- **ENT-PHASE-1**<a id="ent-phase-1"></a> The phase is stored with the mode, and saved across
  restarts.
  - It only exists while the stored mode is `heat_cool`: it is forgotten
    when the stored mode changes ([ENT-TYPE-7](#ent-type-7)).
  - It is not resumed as such. Every entry of `ON(heat_cool)` chooses
    the phase again (`AC.wanted(entering)`, [ENT-WANT-6](#ent-want-6)): a user request,
    a restart, or a return from `WAITING(heat_cool)` or `NO_SOURCE`. The
    stored phase is only used there when neither a threshold nor the
    outside decides, and no phase source runs its phase.
- **ENT-PHASE-2**<a id="ent-phase-2"></a> The phase is checked (`AC.wanted`, below):
  - on every **new reading**, an event that can change the wanted phase:
    - a new value of the reference, local high or local low temperature
      ([ENT-WANT-1](#ent-want-1)): `T=>AC_temperature`, or `S=>AC_temperature` from the
      heat or cool source;
    - the discovery of a phase source: `S=>AC_off` from a phase source
      that was `UNDISCOVERED` ([SRC-STATE-8](#src-state-8)). The switch it blocked
      ([ENT-WANT-7](#ent-want-7)) can then happen.

    Not new readings:
    - a `S=>AC_off` from a phase source that was available, or a change
      made on that source: a takeover ([ENT-PHASE-4](#ent-phase-4));
    - the return of an `UNUSABLE` phase source: its phase was not
      blocked, it waited in `WAITING_PHASE` ([ENT-PHASE-5](#ent-phase-5));
  - on every change of the temperature targets, judged on the new
    targets: `ACsem=>ACmom_targets_changed` is sent once they are kept.
    The targets are:
    - set by the user ([ENT-TGT-7](#ent-tgt-7));
    - taken from a source by a takeover ([ENT-TGT-9](#ent-tgt-9));
    - brought back in line on a change of the capabilities ([ENT-TGT-4](#ent-tgt-4));
  - on every change of the outside ([ENT-WANT-5](#ent-want-5)): its temperature
    ([ENT-OUT-1](#ent-out-1)), and `U=>AC_set_outside_control`.

  > **Why the targets:** they set the heat and cool thresholds
  > ([ENT-WANT-2](#ent-want-2)). Without this check, the phase would wait for the next
  > reading, which may not come while the temperature is stable.
- **ENT-PHASE-3**<a id="ent-phase-3"></a> A phase switch is an `AC.apply(p)` of the new phase.
  The AC entity does not wait nor judge anything meanwhile. Each source
  confirms its own request ([§1.2.4](#124-mode-request-confirmation)): the new phase source its mode, with
  retries, monitoring and settle time, and the other one `off`. A source
  sends no `S=>AC_*` event for a request it confirms ([SRC-STATE-3](#src-state-3)).
- **ENT-PHASE-4**<a id="ent-phase-4"></a> A phase source turned off, or set to another served mode
  on its device, leaves the phase: this follows the state machine
  ([ENT-STATE-5](#ent-state-5), [ENT-TYPE-5](#ent-type-5)).
- **ENT-PHASE-5**<a id="ent-phase-5"></a> One phase source `UNUSABLE`:
  - the AC entity stays in `ON(heat_cool)`, in `WAITING_PHASE(p)` if it is the
    source of the current phase;
  - the phase is kept, and its source gets the request when it comes back
    ([SRC-STATE-4](#src-state-4));
  - the other phase can still start if the temperatures ask for it
    ([ENT-PHASE-7](#ent-phase-7)): from `PHASE(p)` toward an `UNUSABLE` source, the
    AC entity goes to `WAITING_PHASE(p')`.
- **ENT-PHASE-6**<a id="ent-phase-6"></a> **No phase source available**: both are `UNUSABLE`, or one
  is `UNUSABLE` and the other `UNDISCOVERED`. The AC entity goes to
  `WAITING(heat_cool)` ([§1.3.2](#132-state-management)). It goes back to `ON(heat_cool)` as soon
  as one of them becomes available.
  Meanwhile, the current phase stays `p` ([ENT-TYPE-7](#ent-type-7)).
- **ENT-PHASE-7**<a id="ent-phase-7"></a> **New phase, source `UNUSABLE`.** The switch happens
  anyway: the AC entity goes to `WAITING_PHASE` of the new phase, and its
  source gets the request when it comes back ([SRC-STATE-4](#src-state-4)). A source
  `UNDISCOVERED` blocks the switch ([ENT-WANT-7](#ent-want-7)).
- **ENT-PHASE-8**<a id="ent-phase-8"></a> **Rest.** In `REST(p)`, both phase sources are `off`:
  the source of `p` rests ([ENT-TYPE-6](#ent-type-6)), and the other one is expected
  `off` as in every phase. The AC entity shows `outside_rest` `true`
  ([§2.2](#22-attributes-of-the-ac-entity)).
- **ENT-PHASE-9**<a id="ent-phase-9"></a> **Forcing at rest.** In `REST(p)`, a user request for
  `heat_cool` makes `p` run, and sets `forced` ([§1.3.6](#136-stored-data)). While
  forced, `AC.wanted` never answers `rest`: `p` instead. The forcing
  ends:
  - when the room passes a threshold ([ENT-WANT-4](#ent-want-4)), or the outside
    answers `heat` or `cool` ([ENT-WANT-5](#ent-want-5));
  - when the outside is no longer usable ([ENT-OUT-4](#ent-out-4));
  - when the stored mode changes ([ENT-TYPE-7](#ent-type-7)). A restart keeps it.

  A phase source turned on from its device is a takeover to the
  mono-source mode of its phase ([ENT-TYPE-5](#ent-type-5)), not a forcing.

###### 1.3.3.3.2 Wanted phase

`AC.wanted` answers `heat`, `cool` or `rest`.

**1.3.3.3.2.1 Concepts**<a id="133321-concepts"></a>

- **Room temperatures** ([ENT-WANT-1](#ent-want-1)): the reference temperature at the
  entry, then the local high and low temperatures. A valid
  `temperature_sensor` gives all three. Without it, they come from the
  readings of the two phase sources.
- **Heat and cool thresholds** ([ENT-WANT-2](#ent-want-2)): the heat threshold is near
  the low target, the cool threshold near the high target. Below the
  heat threshold, the room asks for `heat`; above the cool threshold,
  for `cool`.
- **Room zone** ([ENT-WANT-3](#ent-want-3)): between the two thresholds. There, the room
  asks for nothing, and the outside decides ([ENT-WANT-5](#ent-want-5)).
- **Rest zone** ([ENT-WANT-3](#ent-want-3)): the outside temperatures that keep the room
  between its targets on their own. There, both sources rest
  ([ENT-WANT-5](#ent-want-5)).

```text
Room temperature
            h              h + hyst           c − hyst               c
  ──────────┼──────────────────┼──────────────────┼──────────────────┼───────────▶
     HEAT   │       kept       │ outside decides  │       kept       │   COOL
            └─────────────────────── room zone ──────────────────────┘

Outside temperature
    low + gap − hyst       low + gap         high − gap      high − gap + hyst
  ──────────┼──────────────────┼──────────────────┼──────────────────┼───────────▶
     HEAT   │       kept       │       REST       │       kept       │   COOL
                               └──── rest zone ───┘
```

- `low`, `high`: the low and high targets;
- `h`: the heat threshold, `low` plus `phase_anticipation`; `c`: the cool
  threshold, `high` minus `phase_anticipation`;
- `gap`: `outside_gap`; `hyst`: `rest_hysteresis`.

In the `kept` bands, the answer does not change: they keep it from
switching back and forth.

Example, targets 19 / 24, `phase_anticipation` 0.5, `outside_gap` 2 and
`rest_hysteresis` 0.5:

```text
Room temperature
          19.5                20                 23                23.5
  ──────────┼──────────────────┼──────────────────┼──────────────────┼───────────▶
     HEAT   │       kept       │ outside decides  │       kept       │   COOL
            └─────────────────────── room zone ──────────────────────┘

Outside temperature
          20.5                21                 22                22.5
  ──────────┼──────────────────┼──────────────────┼──────────────────┼───────────▶
     HEAT   │       kept       │       REST       │       kept       │   COOL
                               └──── rest zone ───┘
```

**1.3.3.3.2.2 Algorithm**<a id="133322-algorithm"></a>

At the entry of `ON(heat_cool)` and on every check ([ENT-PHASE-2](#ent-phase-2)), the
first rule that answers wins:

1. the room, past a threshold ([ENT-WANT-4](#ent-want-4));
2. the outside, while the room is in the room zone ([ENT-WANT-5](#ent-want-5));
3. else the answer is kept; at the entry, a fallback phase
   ([ENT-WANT-6](#ent-want-6)).

A phase whose source is `UNDISCOVERED` is never the answer
([ENT-WANT-7](#ent-want-7)). While forced, `rest` gives way to the phase `p`
([ENT-PHASE-9](#ent-phase-9)).

```mermaid
flowchart TD
    U{"source of that phase UNDISCOVERED?<br/>(ENT-WANT-7)"}
    K{entering heat_cool?}
    KEEP["answer kept<br/>(ENT-WANT-6)"]
    L{"low target above the high target?<br/>(after a takeover)"}
    L -- no --> B{"local high temperature<br/>above the cool threshold?<br/>(ENT-WANT-4)"}
    L -- yes --> K
    B -- yes --> C1[COOL]
    B -- no --> C{"local low temperature<br/>below the heat threshold?<br/>(ENT-WANT-4)"}
    C -- yes --> H1[HEAT]
    C -- no --> X{"outside answer?<br/>(ENT-WANT-5)"}
    X -- REST --> R["REST<br/>(the phase p while forced)"]
    X -- HEAT or COOL --> U
    X -- none --> K
    C1 --> U
    H1 --> U
    K -- no --> KEEP
    K -- yes --> I["phase whose source already runs it,<br/>else the stored phase,<br/>else the phase of the target closest to the reference temperature,<br/>else HEAT (ENT-WANT-6)"]
    I --> U
    U -- no --> T[that phase]
    U -- yes --> E{entering heat_cool?}
    E -- yes --> O[the other phase]
    E -- no --> KEEP
```

**1.3.3.3.2.3 Details**<a id="133323-details"></a>

- **ENT-WANT-1**<a id="ent-want-1"></a> **Room temperatures.** The phase uses three of them:
  - the **local high temperature**: the one that must be above the cool
    threshold to switch to `cool`;
  - the **local low temperature**: the one that must be below the heat
    threshold to switch to `heat`;
  - the **reference temperature** ([§1.3.5.1](#1351-reference-temperature)): at the entry of
    `ON(heat_cool)`, it takes the place of both.

  | Temperatures known ([§1.3.5.1](#1351-reference-temperature)) | Local high temperature | Local low temperature |
  |---|---|---|
  | `temperature_sensor` with a valid value | the sensor | the sensor |
  | no valid sensor, both source readings | the **lowest** of the two | the **highest** of the two |
  | no valid sensor, one source reading | that one | that one |
  | none | none | none |

  > **Why the lowest and the highest:** each source reads near its own
  > device: a heater reads warm, an air conditioner reads cold. The
  > running device pulls its own reading. Switching to `cool` only when
  > even the lowest reading is above the cool threshold (and to `heat`
  > only when even the highest is below the heat threshold) means the two
  > sources agree. With the mean, the running device could push it past
  > the other threshold, and the phase would switch back and forth.

- **ENT-WANT-2**<a id="ent-want-2"></a> **Heat and cool thresholds.** The heat threshold is the low target
  plus the anticipation, the cool threshold the high target minus it.
  - The anticipation is `phase_anticipation` ([§3.1.3](#313-temperature-readings)), at most half
    of the gap between the targets minus `min_gap` ([§3.1.6](#316-temperature-limits-and-gap)), and never
    below 0. So the two thresholds stay at least `min_gap` apart, or as
    far apart as the targets when these are closer ([ENT-TGT-5](#ent-tgt-5)).
  - With 0 (the default), the thresholds are the targets: the phase
    switches as soon as a target is passed.
  - Examples, targets 19 / 24, `min_gap` 2: anticipation 0.5, thresholds
    19.5 / 23.5; anticipation 3, brought down to 1.5, thresholds 20.5 / 22.5.
  - The thresholds follow the targets: a change of the targets moves
    them ([ENT-PHASE-2](#ent-phase-2)).

  > **Why an anticipation, and its bound:** once the phase has
  > switched, switching back needs the temperature to cross the whole band
  > between the two thresholds. This band, at least `min_gap` wide, is what
  > prevents short cycles, which wear the compressors and waste energy.
  > Between the thresholds neither source has work to do: with an
  > anticipation, the source of the other phase is put in place there,
  > while the temperature moves toward its target, and it starts on its
  > own when the target is reached. The bound keeps the band open: with
  > the two thresholds at the same point, the phase would switch back and
  > forth.

- **ENT-WANT-3**<a id="ent-want-3"></a> **Zones.**
  - The room zone is between the heat and cool thresholds
    ([ENT-WANT-2](#ent-want-2)).
  - The rest zone goes from the low target plus `outside_gap` to the high
    target minus `outside_gap`. There is none when the targets are less
    than twice `outside_gap` apart.
- **ENT-WANT-4**<a id="ent-want-4"></a> **The room.** The local high temperature above the cool
  threshold: `cool`. The local low temperature below the heat threshold:
  `heat`. Not while the low target is above the high one, after a
  takeover.
- **ENT-WANT-5**<a id="ent-want-5"></a> **The outside.** When the outside temperature is usable
  ([ENT-OUT-4](#ent-out-4)), and the room is inside the room zone by `rest_hysteresis`
  or more, the outside answers:
  - `rest` in the rest zone;
  - `heat` below the rest zone by `rest_hysteresis` or more, `cool` above
    it by as much;
  - otherwise, nothing. Without a rest zone, nothing.

  Inside the room zone by `rest_hysteresis`: the local low temperature
  that far above the heat threshold, and the local high temperature that
  far below the cool threshold.

  > **Why:** in the room zone, the room does not tell which source is
  > needed next. The outside does: the room drifts toward it. In the rest
  > zone, the outside alone keeps the room between its targets.

- **ENT-WANT-6**<a id="ent-want-6"></a> **Otherwise.** The answer is kept. `rest` is kept only
  while the outside is usable ([ENT-OUT-4](#ent-out-4)): otherwise `p` runs again.

  At the entry, there is nothing to keep. The phase is the first of:
  1. the phase its source runs: the source is `ON` in it, or will be from
     its stored state ([SRC-STATE-1](#src-state-1), [SRC-STATE-7](#src-state-7));
  2. the stored phase ([ENT-PHASE-1](#ent-phase-1));
  3. the phase of the target closest to the reference temperature,
     `heat` on a tie;
  4. `heat`.

  Example, targets 19 / 24, room at 22, without the outside: after a
  restart in phase `heat`, the heat source still runs `heat`, so the
  phase stays `heat`. Entering from `off`, nothing runs and nothing is
  stored: 24 is the closest target, so the phase is `cool`.

- **ENT-WANT-7**<a id="ent-want-7"></a> **Source `UNDISCOVERED`.** A phase whose source is
  `UNDISCOVERED` is never the answer: its source cannot get a request
  ([ENT-SEND-3](#ent-send-3)). At the entry, the other phase is taken: its source is
  available or `UNUSABLE`, otherwise the mode is not available
  ([ENT-HVAC-3](#ent-hvac-3)). Later, the answer is kept until the source is
  discovered ([ENT-PHASE-2](#ent-phase-2)).

#### 1.3.4 Capabilities management

Capabilities of the modes and temperatures ([§1.3.4.1](#1341-principle) to [§1.3.4.5](#1345-range)), then of fan and swing ([§1.3.4.6](#1346-fan-and-swing)).

The capabilities management runs in parallel with the state management
([§1.3.2](#132-state-management)), from `HA=>AC_start` until the entry unloads ([END-1](#end-1)), in every
state of the AC entity ([ENT-CAP-7](#ent-cap-7)).

##### 1.3.4.1 Principle

- **ENT-CAP-1**<a id="ent-cap-1"></a> The AC entity builds its own capabilities from the
  capabilities of its sources (`capabilities@S`, [§1.2.2](#122-data-storage-management)): its modes, range,
  temperature step, temperature targets and options.
  - It uses them whatever the state of the sources.
  - A source in `UNUSABLE` keeps the capabilities it showed last.
- **ENT-CAP-2**<a id="ent-cap-2"></a> The capabilities of a mode `m` come from the source of `m`,
  as it showed them while running in `m`.
  - They are stored per source and per mode ([SRC-DATA-1](#src-data-1)).
  - For a bi-source `heat_cool`, they come from the heat source running in
    `heat`, and from the cool source running in `cool`.

> **Note:** the AC entity does not need to handle a capability that
> disappears for a while (a device that hides an attribute while it
> restarts, or in some states): the source keeps it until its removal is
> confirmed ([SRC-DATA-10](#src-data-10), [SRC-DATA-11](#src-data-11)). The AC entity always reads stable
> capabilities.

A mode is **not discovered yet** when its source has never run in it
([SRC-DATA-1](#src-data-1)):

- **ENT-CAP-3**<a id="ent-cap-3"></a> A mode not discovered yet is available as any other
  ([ENT-HVAC-2](#ent-hvac-2)): the AC entity can switch to it.
- **ENT-CAP-4**<a id="ent-cap-4"></a> Until it is discovered, the mode has the provisional
  capabilities of its source ([SRC-DATA-13](#src-data-13)): what the source entity shows
  now, whatever its mode.
  - The AC entity shows the temperature targets of the case they give
    ([ENT-FEAT-1](#ent-feat-1), [ENT-FEAT-5](#ent-feat-5)), in their range and on their temperature step ([ENT-RANGE-1](#ent-range-1),
    [ENT-STEP-1](#ent-step-1)). With both features, it shows the single target until
    low/high are seen in the mode ([ENT-FEAT-2](#ent-feat-2)).
  - A source never seen usable since the start gives none: the mode then
    counts as a source with a single temperature target, in the Home
    Assistant default range, 7–35 °C, without temperature step.
  - The temperature targets the user sets for it meanwhile are kept, but
    not sent ([ENT-CAP-5](#ent-cap-5)).
  - No fan/swing for it, except in `OFF` for an AC entity with a single
    configured mode ([ENT-FAN-3](#ent-fan-3)). Elsewhere, a user request for a fan/swing
    setting in it is refused ([ENT-FAN-4](#ent-fan-4)).
  - What it shows is a guess: the AC entity never sends anything from it
    ([ENT-CAP-5](#ent-cap-5)).
- **ENT-CAP-5**<a id="ent-cap-5"></a> When the AC entity enters a mode not discovered yet, it
  only sends the mode.
  - No temperature target and no fan/swing setting is sent: the AC entity does not know
    yet what the source accepts in that mode.
  - The AC entity never uses the capabilities of another mode to decide what
    to send.
- **ENT-CAP-6**<a id="ent-cap-6"></a> At the first update of the source entity in that mode,
  the mode is discovered: its capabilities are read ([SRC-DATA-6](#src-data-6)), and
  reported to the AC entity (`S=>AC_capabilities`, [ENT-CAP-7](#ent-cap-7)).
  - A provisional capability the source entity does not show in the mode
    stays shown until the removal confirmation ends. Nothing is sent from
    it: it is held ([SRC-DATA-13](#src-data-13)). Its end is reported too.
  - The kept temperature targets are first brought back in line
    ([ENT-TGT-4](#ent-tgt-4)). Before, the mode counted with its provisional range and
    temperature step ([ENT-CAP-4](#ent-cap-4)).
  - The mode may show another case of temperature targets than before its
    discovery ([ENT-FEAT-1](#ent-feat-1)): no target, or low/high instead of the single
    target. A line is then logged at info level: the targets set before
    are kept, the mode uses others, or none.
  - The targets are then sent as in [ENT-TGT-8](#ent-tgt-8). None was sent yet
    ([ENT-CAP-5](#ent-cap-5)), so every target the mode uses differs from what the
    source has ([ENT-CAP-7](#ent-cap-7)).
  - For fan/swing, a remembered value is sent, from the memory of the
    mode or the shared memory ([ENT-FANV-1](#ent-fanv-1)). Without one, the AC entity adopts
    the value of the source as soon as it is shown, during the settle time
    too ([ENT-FANV-5](#ent-fanv-5)).
  - Until the discovery, the source runs with its own settings.

A change of the capabilities of a source (discovery of the source or of
a mode, or later):

- **ENT-CAP-7**<a id="ent-cap-7"></a> On `S=>AC_capabilities` ([SRC-DATA-12](#src-data-12)), the AC entity
  reads the capabilities of that source again (`capabilities@S`) and
  rebuilds its own ([§1.3.4](#134-capabilities-management)): the modes available, the features, the
  temperature step, the range and the fan/swing options. It does so in every state,
  `INIT` and `NO_SOURCE` included, and without changing the state. Then:
  - through the settings management
    (`ACcam=>ACsem_capabilities_changed(m)`, [§1.3.1](#131-events)):
    - the temperature step or the range of a mode changed, as read on its source
      ([ENT-RANGE-1](#ent-range-1)), even when the limits `min_temp` / `max_temp` hide the
      change ([ENT-RANGE-3](#ent-range-3)): the kept targets are brought back in line
      ([ENT-TGT-4](#ent-tgt-4));
    - the options of a mode changed: the fan/swing memory is checked
      ([ENT-FANV-3](#ent-fanv-3));
    - the humidity capabilities of a source changed: the target humidity
      is brought back in line ([ENT-HUM-12](#ent-hum-12));
  - the settings expected from the active source (`expected(S)`,
    [ENT-SEND-1](#ent-send-1)) are computed again with the new capabilities: the
    temperature targets its mode now sends ([§1.3.4.3](#1343-temperature-targets-used-by-each-mode), [ENT-TGT-8](#ent-tgt-8)), and the
    fan/swing values remembered for that mode ([ENT-FANV-6](#ent-fanv-6)). The AC entity
    then sends what differs from what the source has (`sent(S)`,
    [ENT-SEND-3](#ent-send-3)):
    - a setting changed: the value to send counts, not the value kept.
      A new range of the mode can change the value sent without changing
      the value kept, which is brought into the range of the temperature
      target, not of the mode ([ENT-TGT-4](#ent-tgt-4));
    - a setting the mode now uses and that was never sent is not in
      `sent(S)`, so it is sent. This happens:
      - at the discovery of the mode: only the mode was sent ([ENT-CAP-5](#ent-cap-5));
      - when a feature appears in a mode already discovered:
        `TARGET_TEMPERATURE`, or a fan/swing setting;
      - for low/high, once `low_high_seen` is set ([ENT-FEAT-2](#ent-feat-2));
    - a fan/swing setting without remembered value is not sent: the
      source keeps its own value, which the AC entity adopts ([ENT-FANV-5](#ent-fanv-5));
    - a takeover reported in the same update of the source arrives after
      ([EXEC-2](#exec-2)) and wins ([ENT-SEND-3](#ent-send-3)). Two cases:
      - the fan/swing value a source reports for a capability just
        discovered is not a takeover when the AC entity has a remembered
        value: that value is sent ([ENT-FANV-5](#ent-fanv-5));
      - when the mode changes to low/high (`low_high_seen` set), or when
        `TARGET_TEMPERATURE` appears in a mode already discovered. During
        `SETTLE`, the usual case at the discovery of the mode, the source
        does not report the temperature targets it shows, and the ones of
        the AC entity are sent. Outside `SETTLE`, the source reports them,
        since a value shown for the first time is a change (`S=>AC_settings`,
        [SRC-SET-11](#src-set-11)). They are adopted ([ENT-TGT-9](#ent-tgt-9)) and not sent back;
  - the AC entity writes its state in Home Assistant, except in `INIT` and
    `NO_SOURCE`, where it is `unavailable`. The card and the attributes
    then show the new capabilities.

##### 1.3.4.2 Modes listed

- **ENT-HVAC-1**<a id="ent-hvac-1"></a> The AC entity lists `off` and every configured mode
  ([§1.3.3.1](#1331-mode-algorithms)), in its `hvac_modes`.
  - `heat_cool` is listed when it is configured, mono-source or
    bi-source.
  - The modes are listed in mode order ([§0](#0-glossary)).
  - The list comes from the configuration. It does not change while
    running, so the card always shows the same modes.
- **ENT-HVAC-2**<a id="ent-hvac-2"></a> A mode can be in the list without being available. A
  mono-source mode is not available when its source is `UNDISCOVERED` or
  `UNUSABLE`. A source that does not offer the mode is `UNUSABLE`
  ([SRC-UNUS-2](#src-unus-2)).
- **ENT-HVAC-3**<a id="ent-hvac-3"></a> A bi-source mode is not available when **both** sources
  are `UNDISCOVERED` or `UNUSABLE`: one available source is enough
  ([ENT-PHASE-5](#ent-phase-5)). A source that does not offer its phase is `UNUSABLE`
  ([SRC-UNUS-2](#src-unus-2)).
- **ENT-HVAC-4**<a id="ent-hvac-4"></a> A mode that is not available:
  - stays in the list;
  - is listed in the `unavailable_modes` attribute;
  - is refused when the user asks for it ([ENT-STATE-4](#ent-state-4)).
- **ENT-HVAC-5**<a id="ent-hvac-5"></a> When a source does not offer the mode it serves
  ([SRC-UNUS-2](#src-unus-2)):
  - a warning is logged, and a Repairs issue
    (`<entry>_<mode>_not_supported`) is raised;
  - the issue is removed when the source offers the mode again, with a
    line at info level;
  - it is also removed, without a log, when the entry unloads ([END-1](#end-1));
  - a source never seen is not judged.

##### 1.3.4.3 Temperature targets used by each mode

The AC entity keeps three temperature targets:

- **low** and **high**: a pair, the temperature target to heat and the
  one to cool, always used together;
- **T**: the single temperature target.

Each mode uses some of them. It shows them either in the single target
attribute (`temperature`), or in the low/high attributes
(`target_temp_low`, `target_temp_high`). Which ones depends on the case
of its source in that mode ([ENT-FEAT-1](#ent-feat-1)), and, for `heat_cool`, on its
number of sources ([ENT-FEAT-4](#ent-feat-4)).

| Mode | Source in that mode | Temperature targets used | Shown as | Sent as |
|---|---|---|---|---|
| `heat`, `cool`, `heat_cool` mono-source, `auto`, `dry` | with a single temperature target | T | `temperature` | `temperature` |
| `heat`, `cool`, `heat_cool` mono-source, `auto`, `dry` | with low/high | low, high | `target_temp_low`, `target_temp_high` | `target_temp_low`, `target_temp_high` |
| `heat_cool` bi-source | two sources | low, high | `target_temp_low`, `target_temp_high` | in each phase, to the source of that phase: low in `heat`, high in `cool`, or both to a source with low/high ([ENT-FEAT-4](#ent-feat-4), [ENT-TGT-8](#ent-tgt-8)) |
| `heat`, `cool`, `heat_cool` mono-source, `auto`, `dry` | without temperature target | none | nothing | nothing |
| `fan_only` | any | none | nothing | nothing |
| a mono-source mode not discovered yet | its provisional capabilities ([ENT-CAP-4](#ent-cap-4)) | those of the case they give | as in that case | nothing ([ENT-CAP-5](#ent-cap-5), [ENT-FEAT-5](#ent-feat-5)) |

- **ENT-FEAT-1**<a id="ent-feat-1"></a> What a mode uses depends on what its source supports in
  that mode. The source is in one of three cases:
  - **with low/high**: the source uses two temperature targets, `target_temp_low`
    and `target_temp_high` ([ENT-FEAT-2](#ent-feat-2));
  - **with a single temperature target**: the source uses one temperature target,
    `temperature`. It declares the feature `TARGET_TEMPERATURE`, and is
    not "with low/high";
  - **without temperature target**: the source has no temperature target at all, for example a
    dehumidifier in `dry`. It declares neither `TARGET_TEMPERATURE` nor
    `TARGET_TEMPERATURE_RANGE`. The AC entity then shows no temperature target in that
    mode, and sends none.
- **ENT-FEAT-2**<a id="ent-feat-2"></a> A source is "with low/high" in the mode `m` when it
  declares the feature `TARGET_TEMPERATURE_RANGE`.
  - If it declares only `TARGET_TEMPERATURE_RANGE`, that is enough.
  - If it also declares `TARGET_TEMPERATURE`, one more condition is
    needed: it has already shown numeric low/high values while running
    in `m` (`low_high_seen`, [SRC-DATA-8](#src-data-8)).
  - The condition is judged per mode, from what the source showed in
    that mode.

  > **Why:** some sources declare both features but only use the single
  > temperature target, or only use low/high in some modes. For example,
  > a template climate with only `set_temperature`, or a thermostat that
  > declares both features in every mode and uses low/high only in
  > `heat_cool` or `auto`: in `heat`, it shows no low/high, so it gets
  > the single target. Offering a mode such as `heat_cool` says nothing
  > about the other modes.

> **Note — known limitation:** if the device behind a source entity is
> replaced, and the entity id stays the same, the source keeps its
> `low_high_seen`. Only deleting the entry clears it ([END-3](#end-3)).

- **ENT-FEAT-3**<a id="ent-feat-3"></a> Features declared by the AC entity:
  - it always declares `TURN_ON` and `TURN_OFF`;
  - it declares `TARGET_TEMPERATURE` when at least one configured mode
    shows a single temperature target (`temperature`);
  - it declares `TARGET_TEMPERATURE_RANGE` when at least one configured
    mode shows low/high;
  - these features do not change with the current mode. They follow
    what the modes show in the table above:
    - a mode not discovered yet counts with its provisional capabilities
      ([ENT-FEAT-5](#ent-feat-5));
    - a mode whose source changes case (`low_high_seen` set, [ENT-FEAT-2](#ent-feat-2)) is
      judged again ([ENT-CAP-7](#ent-cap-7));
  - it declares `TARGET_HUMIDITY` as [ENT-HUM-5](#ent-hum-5) says;
  - the presets of the sources are not exposed.
- **ENT-FEAT-4**<a id="ent-feat-4"></a> A mono-source mode uses the temperature targets of its
  source, whatever the mode, `heat` and `cool` included: T with a
  single temperature target, low and high with low/high.
  - The modes whose sources have a single temperature target therefore
    share T: a target set in `heat` is the target of `cool` too.
  - Only a bi-source `heat_cool` splits the pair between its two
    sources: the heat source gets low, the cool source gets high. A
    phase source with low/high in the mode of its phase gets both
    ([ENT-TGT-8](#ent-tgt-8)).
  - A mode starts to show low/high at its discovery ([ENT-CAP-6](#ent-cap-6)), or once
    `low_high_seen` is set ([ENT-FEAT-2](#ent-feat-2)). It then shows low and high as
    kept, brought back in line ([ENT-TGT-4](#ent-tgt-4)): they do not take the value of
    T. This happens once per mode, at its first use ([SRC-DATA-8](#src-data-8)).
- **ENT-FEAT-5**<a id="ent-feat-5"></a> A mono-source mode not discovered yet ([ENT-CAP-4](#ent-cap-4)) uses
  the temperature targets of the case its provisional capabilities give:
  they are shown, nothing is sent ([ENT-CAP-5](#ent-cap-5)).
  - The temperature targets the user sets meanwhile go through the
    service ([ENT-FEAT-3](#ent-feat-3), [ENT-TGT-7](#ent-tgt-7)): a single `temperature` sets T,
    `target_temp_low` / `target_temp_high` set low / high. They are kept,
    and the ones the mode uses are sent at the discovery ([ENT-CAP-6](#ent-cap-6)).
  - At the discovery, the case may differ from the provisional one: the
    mode then shows the targets of its real case ([ENT-CAP-6](#ent-cap-6)).
  - A bi-source `heat_cool` always shows low and high: they choose the
    phase ([§1.3.3.3.2](#13332-wanted-phase)). The source of a phase whose mode is not
    discovered yet gets only the mode ([ENT-CAP-5](#ent-cap-5)).

##### 1.3.4.4 Temperature step

- **ENT-STEP-1**<a id="ent-step-1"></a> The AC entity has one temperature step (`target_temp_step`). It is
  computed from the temperature steps of all the sources, in all their discovered
  modes, and from the provisional temperature step of a source while one of its
  configured modes is not discovered yet ([ENT-CAP-4](#ent-cap-4)).
  - The temperature step of the AC entity is the largest value that divides every temperature step
    of the sources exactly.
  - Examples: temperature steps 0.5 and 1 give 0.5. Temperature steps 0.5 and 0.2 give 0.1.
  - A source without temperature step counts as 0.5 °C (1 °F), as the Home Assistant
    card does.
  - If no temperature step is known yet, it is 0.5 °C (1 °F).
- **ENT-STEP-2**<a id="ent-step-2"></a> The temperature step does not change with the state or the mode. So a
  temperature target keeps the same value when the mode changes.

##### 1.3.4.5 Range

- **ENT-RANGE-1**<a id="ent-range-1"></a> The range of a mode comes from its source.
  - It is the `min_temp` / `max_temp` of the source in that mode, minus the
    offset of the mode ([CFG-SENS-1](#cfg-sens-1)).
  - For a bi-source `heat_cool`, it goes from the minimum of the heat
    source in `heat` to the maximum of the cool source in `cool`. The low
    target goes to the heat source and the high one to the cool source.
    Each is brought into the range of its phase when it is sent
    ([ENT-RANGE-4](#ent-range-4)).
  - For a mode not discovered yet, it is the provisional range of its
    source, minus the offset. For a source never seen usable, it is
    7–35 °C ([ENT-CAP-4](#ent-cap-4)).
- **ENT-RANGE-2**<a id="ent-range-2"></a> The range shown by the AC entity:
  - in `ON(m)` and `WAITING(m)`: the range of `m`;
  - in `OFF`: the widest range of the modes that use a temperature
    target ([§1.3.4.3](#1343-temperature-targets-used-by-each-mode)), provisionally or not. With no such mode, the
    widest range of all the modes.

  > **Why:** the range of a mode without temperature target, such as
  > `fan_only`, bounds no target.
- **ENT-RANGE-3**<a id="ent-range-3"></a> The limits `min_temp` / `max_temp` ([§3.1.6](#316-temperature-limits-and-gap)):
  - they can only narrow the range, never widen it;
  - a limit outside the range is ignored;
  - they apply to the reference temperature, before the offset.
- **ENT-RANGE-4**<a id="ent-range-4"></a> When the AC entity sends a temperature target to the source
  of a mode, it first brings it into the range of that mode
  ([ENT-RANGE-1](#ent-range-1), [ENT-RANGE-3](#ent-range-3)).
  - A value below the minimum is sent as the minimum, and a value above
    the maximum is sent as the maximum.
  - The value and the range are both on the scale of the AC entity: the
    offset is added after ([ENT-TGT-8](#ent-tgt-8)).
  - The value kept by the AC entity does not change.
- **ENT-RANGE-5**<a id="ent-range-5"></a> A temperature target set by the user is kept within the
  widest range of all the modes that use it ([§1.3.4.3](#1343-temperature-targets-used-by-each-mode)).
  - A temperature target that no mode uses, even provisionally
    ([ENT-FEAT-5](#ent-feat-5)), is kept within the range shown in `OFF` ([ENT-RANGE-2](#ent-range-2)).
  - A value taken from a source by a takeover can be outside
    ([ENT-TGT-9](#ent-tgt-9)).

  > **Why:** a value is not lost because one mode cannot reach it.

  Example: T is used by `heat` and `cool` when their sources have a
  single temperature target, so T can take any value that at least one
  of them accepts. With a radiator at 5–30 °C for `heat` and an AC unit
  at 16–30 °C for `cool`, a target T of 14 °C is kept at 14 °C. The
  radiator gets 14 °C, and the AC unit gets 16 °C.

##### 1.3.4.6 Fan and swing

The three settings `fan_mode`, `swing_mode` and `swing_horizontal_mode` are
handled the same way. This section only covers their options; the values
remembered for each mode are in [§1.3.5.4](#1354-fan-and-swing-values).

- **ENT-FAN-1**<a id="ent-fan-1"></a> The options of a mode for a setting are the options its
  source showed while running in that mode (`fan_modes`, `swing_modes`,
  `swing_horizontal_modes`), when it declares the matching feature in
  that mode.
  - For a bi-source `heat_cool`, they are the options of the source of
    the current phase.
  - A mode not discovered yet has no option ([ENT-CAP-4](#ent-cap-4)), except in `OFF`
    for an AC entity with a single configured mode: the provisional options
    of its source ([ENT-FAN-3](#ent-fan-3)).
- **ENT-FAN-2**<a id="ent-fan-2"></a> The AC entity declares the features `FAN_MODE`, `SWING_MODE`
  and `SWING_HORIZONTAL_MODE` as soon as at least one configured mode has
  that capability discovered ([ENT-FAN-4](#ent-fan-4)), even without option.
  - With a single configured mode not discovered yet, it declares them as
    soon as its source has them provisionally ([ENT-FAN-3](#ent-fan-3)).
  - These features do not change with the mode.

  > **Why:** the card keeps the same size.
- **ENT-FAN-3**<a id="ent-fan-3"></a> The options shown by the AC entity depend on its state:
  - in `ON(m)` and `WAITING(m)`, it shows all the options of `m`, the
    ones known last in `WAITING(m)`. It shows them even when `m` is in
    `sync_modes`: an option not shared can be chosen, it is just not
    remembered ([ENT-FANV-3](#ent-fanv-3));
  - in `ON(heat_cool)` bi-source, it shows the options of the current
    phase, with or without `bi_source_sync` ([ENT-FAN-8](#ent-fan-8));
  - in `OFF`:
    - when **every** configured mode is in `sync_modes` ([ENT-FAN-6](#ent-fan-6)), it
      shows the options shared by the synchronized modes. A bi-source
      `heat_cool` is not counted: it cannot be listed ([ENT-FAN-7](#ent-fan-7));
    - with a single configured mode, it shows the options of that mode,
      the only one `turn_on` can start, as if it were synchronized with
      itself. Before its discovery, it shows the provisional options of
      its source ([SRC-DATA-13](#src-data-13)). A value chosen then is remembered
      ([ENT-FANV-9](#ent-fanv-9)), and sent at the discovery if the mode offers it
      ([ENT-CAP-6](#ent-cap-6), [ENT-FANV-3](#ent-fanv-3));
    - with several configured modes, a mode not discovered yet adds
      nothing, even to the options shared by synchronized modes
      ([ENT-FAN-6](#ent-fan-6));
    - otherwise, it shows none. It does not show the options of the mode
      `turn_on` would start.
- **ENT-FAN-4**<a id="ent-fan-4"></a> A setting is shown and set only from what is discovered.
  The capability is the setting itself, and its options are the values
  offered:
  - **capability not discovered**: the source never ran in the mode, or
    does not declare the setting in it. The setting is not shown, and a
    user request for it is refused with a clear error. Only exception: in
    `OFF`, with a single configured mode not discovered yet, the
    provisional capability and options of its source ([ENT-FAN-3](#ent-fan-3));
  - **capability discovered**: the setting is shown, with its discovered
    options ([ENT-FAN-1](#ent-fan-1)), which may be none;
  - only a value among the options shown can be set. Any other value is
    refused with a clear error. With no option shown, every user request
    is refused.

  Home Assistant makes this check itself, before it calls the AC entity: a
  `set_fan_mode`, `set_swing_mode` or `set_swing_horizontal_mode` whose
  value is not exactly one of the options shown, case included, is
  refused with an error that lists them. The AC entity checks the same. So
  the user only sees and sets discovered options, written as shown. In
  `OFF`, what is shown is given by [ENT-FAN-3](#ent-fan-3).
- **ENT-FAN-5**<a id="ent-fan-5"></a> Between the AC entity and its sources, values are compared
  without taking the case into account: `Low` and `low` are the same
  value. This holds for:
  - a remembered value and the options of a mode;
  - the shared options;
  - a value reported by a source ([SRC-SET-4](#src-set-4)).

  Each source gets the value written as it writes it, and the AC entity
  shows a value written as the options it shows. Other names are not
  matched: `1` is not `low`. A user request needs no such comparison: it
  is one of the options shown, as written ([ENT-FAN-4](#ent-fan-4)).
- **ENT-FAN-6**<a id="ent-fan-6"></a> The options shared by the synchronized modes (`sync_modes`,
  [§3.1.7](#317-fan-and-swing)) are the options offered by **all** of them, without taking the
  case into account. They are written as the first synchronized mode
  writes them, in mode order.
  - A mode not discovered yet ([ENT-CAP-4](#ent-cap-4)) is left out until its
    discovery: it does not block the sharing between the others. With no
    synchronized mode discovered, there is no shared option.
  - Its discovery may reduce the shared options: the memory is then
    checked ([ENT-CAP-7](#ent-cap-7), [ENT-FANV-3](#ent-fanv-3)).
- **ENT-FAN-7**<a id="ent-fan-7"></a> Each configuration error of `sync_modes` is reported by a
  warning and a Repairs issue. The issue is removed once the cause is
  gone, with a line at info level. It is also removed, without a log,
  when the entry unloads ([END-1](#end-1)). The errors:
  - a synchronized mode whose source does not have a setting at all, such
    as a radiator without fan. That mode is ignored for that setting, and
    the others still share their options.
    - It is judged once the mode is discovered: its source does not
      declare the feature in that mode ([ENT-FAN-1](#ent-fan-1)). A mode not discovered
      yet is not judged: it is left out ([ENT-FAN-6](#ent-fan-6)).
    - It is reported only when another synchronized mode, discovered, has
      that setting. When none has it, such as AC units without horizontal
      swing, there is nothing to share, and nothing is reported.
    - The check is made at each rebuild of the capabilities ([ENT-CAP-7](#ent-cap-7)),
      and at start with the stored capabilities;
  - `heat_cool` listed while it is bi-source: it is ignored in
    `sync_modes`. A bi-source `heat_cool` is synchronized with
    `bi_source_sync` instead ([ENT-FAN-8](#ent-fan-8)). `heat_cool` always stays in the
    list of choices of `sync_modes`.
- **ENT-FAN-8**<a id="ent-fan-8"></a> `bi_source_sync` ([§3.1.7](#317-fan-and-swing)) synchronizes the two phases of a
  bi-source `heat_cool`, with the same principle as `sync_modes`:
  - the shared options are the options offered by both phase sources,
    the heat source in `heat` and the cool source in `cool`, without
    taking the case into account. Only they are remembered ([ENT-FANV-3](#ent-fanv-3));
  - the options shown in `ON(heat_cool)` are all the options of the
    current phase ([ENT-FAN-3](#ent-fan-3));
  - a phase not discovered yet is left out, like a mode in [ENT-FAN-6](#ent-fan-6);
  - a phase source that does not have a setting at all, while the other
    phase source has it, is reported like in [ENT-FAN-7](#ent-fan-7), and ignored for
    that setting. It is judged once the phase is discovered.

#### 1.3.5 Settings management

- **ENT-SET-1**<a id="ent-set-1"></a> `U=>AC_set_settings(s)`: the fan/swing values asked are
  checked first ([ENT-FAN-4](#ent-fan-4)). The AC entity then:
  - keeps the temperature targets ([ENT-TGT-7](#ent-tgt-7)) and the target humidity
    ([ENT-HUM-9](#ent-hum-9));
  - remembers the fan/swing values of the current mode ([ENT-FANV-4](#ent-fanv-4)). In
    `OFF`, it remembers them only when they are shown ([ENT-FAN-3](#ent-fan-3),
    [ENT-FANV-9](#ent-fanv-9)).

  The settings are sent:
  - In `ON(m)`, they are sent to the active source (`AC=>S_settings(s)`).
  - In `WAITING(m)` and `WAITING_PHASE(p)`, they are sent too: the source
    is `UNUSABLE` and keeps them ([SRC-SET-1](#src-set-1)), then sends them when it
    comes back ([SRC-STATE-7](#src-state-7)).
- **ENT-SET-2**<a id="ent-set-2"></a> `S=>AC_settings(s)` from the active source, after a
  takeover of a setting or of the mode ([SRC-SET-11](#src-set-11), [SRC-SET-15](#src-set-15)): the AC entity
  adopts them. From any other source, they are ignored: neither adopted,
  nor written in `expected(S)` or `sent(S)` ([ENT-SEND-2](#ent-send-2)). The other sources
  are a source tolerated in a foreign mode ([ENT-STATE-5](#ent-state-5)), and any source
  while the AC entity is `OFF`.
- Temperature targets: [§1.3.5.3](#1353-temperature-targets). Fan and swing values: [§1.3.5.4](#1354-fan-and-swing-values).
  Humidity: [§1.3.5.5](#1355-humidity).

##### 1.3.5.1 Reference temperature

The temperature the AC entity regulates on, and shows as its current
temperature.

```mermaid
flowchart TD
    S{temperature_sensor configured<br/>and its value valid?} -- yes --> V[value of the sensor<br/>converted to the unit of Home Assistant]
    S -- no --> B{"bi-source heat_cool?<br/>(in OFF: the last used mode)"}
    B -- yes --> BR{"readings of the heat and cool sources<br/>(current temperature − offset)"}
    BR -- both --> M[mean of the two readings]
    BR -- one --> O[that reading]
    BR -- none --> N
    B -- no --> A{"reading of the active source?<br/>in OFF: of the last used source,<br/>or of the first available source<br/>if no mode was ever used"}
    A -- yes --> R[that reading]
    A -- no --> N[no reference temperature]
```

- **ENT-REF-1**<a id="ent-ref-1"></a> With `temperature_sensor` ([§3.1.3](#313-temperature-readings)), the reference
  temperature is its value (`temperature@T`), converted to the unit of
  Home Assistant. A value is no value (`None`) when it is not a valid
  number, such as `unavailable`, `unknown`, a text or an infinite number,
  or when its unit is not a temperature ([CFG-SENS-6](#cfg-sens-6)).
- **ENT-REF-2**<a id="ent-ref-2"></a> Without `temperature_sensor`, or while it has no valid
  value, the reference temperature is the current temperature
  (`temperature@S`) minus the offset of its mode ([CFG-SENS-1](#cfg-sens-1)) of:
  - the active source, in `ON(m)` and `WAITING(m)`;
  - the **last used source** in `OFF`: the source of the last used mode
    ([ENT-STATE-2](#ent-state-2)), saved across restarts. For a bi-source `heat_cool`,
    both phase sources, as in `ON(heat_cool)` below: the phase is
    forgotten in `OFF` ([ENT-PHASE-1](#ent-phase-1));
  - in `OFF` when no mode was ever used, or when the last used mode is no
    longer configured ([ENT-INIT-4](#ent-init-4)): the **first available source**, in
    mode order. It is not a fallback: when the last used source has no
    reading, there is no reference temperature ([ENT-REF-3](#ent-ref-3));
  - in `ON(heat_cool)` and `WAITING(heat_cool)` **bi-source**, from the
    readings of the heat and cool sources ([ENT-REF-5](#ent-ref-5)):
    - both readings known: their **mean**;
    - only one, when the other source is `UNUSABLE` or without current
      temperature: that one;
    - none: no reference temperature ([ENT-REF-3](#ent-ref-3)).
- **ENT-REF-3**<a id="ent-ref-3"></a> Without reference temperature, the AC entity shows no
  current temperature (`None`). This happens when the sensor has no valid
  value and the source gives no reading: it is not available, or has no
  `current_temperature`. The users of the reference temperature handle
  its absence, such as the phase choice ([ENT-WANT-4](#ent-want-4), [ENT-WANT-6](#ent-want-6)).
- **ENT-REF-4**<a id="ent-ref-4"></a> The AC entity shows the reference temperature as its
  `current_temperature`, in every sub-state of `OPER`. In `INIT` and
  `NO_SOURCE`, the AC entity is `unavailable`.
- **ENT-REF-5**<a id="ent-ref-5"></a> The reading of a source is its current temperature
  (`temperature@S`) minus the offset of the mode it serves ([CFG-SENS-1](#cfg-sens-1)): a
  well set offset makes the source read the reference temperature.
- **ENT-REF-6**<a id="ent-ref-6"></a> Bi-source mode without valid sensor:
  - the AC entity shows the reference temperature, the mean of the two
    readings. It is also used when entering `heat_cool` ([ENT-WANT-1](#ent-want-1));
  - to switch phase, the AC entity uses the local low and high temperatures
    instead, the lowest and the highest of the two readings ([ENT-WANT-1](#ent-want-1)).

  > **Why:** two sources that disagree do not make the phase oscillate.
- **ENT-REF-7**<a id="ent-ref-7"></a> The reference temperature is computed from the data
  (`temperature@T`, `temperature@S`), read at each computation. It is
  computed again on every event that can change it:
  - a value changed: `T=>AC_temperature`, `S=>AC_temperature`, `None`
    included when the value is gone;
  - the readings used changed: entry of `OPER`, change of mode or of
    phase, a source that becomes available or `UNUSABLE`.

  > **Why:** a value that does not change is never missing. At start, at
  > the discovery of a source or at its return from `UNUSABLE`, the value
  > is read at once, without waiting for a change.

##### 1.3.5.2 External sensors

- **ENT-EXT-1**<a id="ent-ext-1"></a> For each external sensor entity (`<mode>_external_sensor`,
  [CFG-SENS-2](#cfg-sens-2), [CFG-SENS-4](#cfg-sens-4)), the AC entity writes the value of the temperature
  sensor to that entity (`AC=>XS_set_value(v)`) **on every
  `T=>AC_temperature` event with a valid value**.
  - It writes whatever the state of the AC entity and of the source: even
    off, even when the mode is not the current one.
  - At `HA=>AC_start`, the current value (`temperature@T`) is written at
    once if it is valid.
  - An external sensor entity named by several modes is kept once when
    the configuration is read: each value is written to it once.
  - The write is sent at once, not when the queues are empty
    ([ENT-SEND-3](#ent-send-3)).

  > **Why at once:** the value written, `temperature@T`, cannot change
  > during a step, and each write is wanted, even unchanged ([ENT-EXT-4](#ent-ext-4)).
- **ENT-EXT-2**<a id="ent-ext-2"></a> The value is converted to the unit of the external sensor
  entity and rounded to its temperature step (`attributes@XS`).
  - It is not written when the external sensor entity is not usable
    (`attributes@XS` `None`), or when the value is out of its range.
  - A warning is logged when the value goes out of the range, not again
    while it stays out. The next write in the range is logged at info
    level, and a new exit logs a new warning.
  - A write error (`XS=>AC_call_failed`) is logged.

  > **Why a single warning:** each change of the temperature and each
  > rewrite would repeat it.
- **ENT-EXT-3**<a id="ent-ext-3"></a> The offset of a mode with an external sensor is 0: its
  source regulates on the reference temperature ([CFG-SENS-2](#cfg-sens-2)).
- **ENT-EXT-4**<a id="ent-ext-4"></a> While the temperature sensor has a valid value
  (`temperature@T`), that value is written again every
  `external_sensor_resend_timer` ([§3.1.4](#314-timers-and-durations)), even unchanged. This timer
  belongs to the settings management, and its end is
  `ACsem_resend_timeout`.

  > **Why:** some devices, such as thermostatic valves, go back to their
  > own sensor when the external temperature is not updated for a while.
- **ENT-EXT-5**<a id="ent-ext-5"></a> On `T=>AC_temperature(None)`, or with `temperature@T`
  `None` at `HA=>AC_start`, the temperature sensor has no valid value
  ([ENT-REF-1](#ent-ref-1)). Nothing is written, and the periodic rewrite stops.
  Writing resumes with the next valid value. The monitoring reports the
  sensor ([MON-TEMP-4](#mon-temp-4)).

  > **Why:** the device does not regulate on a stale value: a device that
  > watches the updates goes back to its own sensor. Stopping the writes
  > is the only way: an external sensor entity cannot be made invalid from
  > Home Assistant, since a `number` only takes a number in its range.
- **ENT-EXT-6**<a id="ent-ext-6"></a> When an external sensor entity becomes usable
  (`XS=>AC_usable`), the current value (`temperature@T`) is written to it
  at once if it is valid, as at `HA=>AC_start`. It becomes usable when it
  appears in Home Assistant, or leaves `unavailable` / `unknown`.

  > **Why:** an external sensor entity loaded after the integration when
  > Home Assistant starts gets the value at once, without waiting for the
  > next change of the temperature sensor or for
  > `external_sensor_resend_timer`.

##### 1.3.5.3 Temperature targets

The temperature targets used and shown by each mode are listed in
[§1.3.4.3](#1343-temperature-targets-used-by-each-mode) (low, high, T).

**What the AC entity keeps**

- **ENT-TGT-1**<a id="ent-tgt-1"></a> The temperature targets belong to the AC entity, not to the
  sources.
  - Switching mode keeps them, and the source of the new mode gets them.
  - They are temperatures of the reference ([§1.3.5.1](#1351-reference-temperature)): the offset is only
    added when a temperature target is sent to a source ([ENT-TGT-8](#ent-tgt-8)).
  - The `saved_targets` attribute shows the three values as kept.
- **ENT-TGT-2**<a id="ent-tgt-2"></a> The temperature targets are kept:
  - across restarts;
  - while the AC entity is `OFF`, in `fan_only`, in a mode without
    temperature target, and in `WAITING(m)`.
- **ENT-TGT-3**<a id="ent-tgt-3"></a> A value kept is always on the temperature step of the AC entity
  ([ENT-STEP-1](#ent-step-1)). Its range depends on who set it:
  - set by the user, or taken as a first target ([ENT-TGT-10](#ent-tgt-10)): it is within
    the range of the temperature target ([ENT-RANGE-5](#ent-range-5));
  - taken from the source by a takeover ([ENT-TGT-9](#ent-tgt-9)): it is kept as it
    is, even outside that range. The source wins.

  A value outside the range stays until the user or a source sets the
  target again, or until the capabilities change ([ENT-TGT-4](#ent-tgt-4)).

**Capabilities changed**

- **ENT-TGT-4**<a id="ent-tgt-4"></a> The AC entity takes back control of its kept targets when
  the capabilities of a mode change (`S=>AC_capabilities`, [ENT-CAP-7](#ent-cap-7)), and
  when it leaves `INIT`.
  - The capabilities change at the discovery of the source ([SRC-DATA-12](#src-data-12))
    or of the mode ([ENT-CAP-6](#ent-cap-6)), or on a later update of the temperature step or the
    range read on the source ([SRC-DATA-6](#src-data-6), [SRC-DATA-10](#src-data-10)), even when the
    limits `min_temp` / `max_temp` hide it ([ENT-RANGE-3](#ent-range-3)).
  - When the AC entity leaves `INIT`, the temperature step or the range may have changed
    since the targets were saved: a source added or removed by a
    configuration change ([ENT-INIT-4](#ent-init-4)).

  The AC entity then:
  - every kept target is rounded to the temperature step of the AC entity ([ENT-STEP-1](#ent-step-1));
  - every kept target is brought into the range of the temperature target
    ([ENT-RANGE-5](#ent-range-5)), not into the range of the mode alone.
    This includes a value taken from a source outside the range
    ([ENT-TGT-9](#ent-tgt-9)): the takeover does not survive a change of the
    capabilities;
  - the gap is applied again ([ENT-TGT-5](#ent-tgt-5)), also when a takeover broke it
    ([ENT-TGT-9](#ent-tgt-9)). The high target moves, as when the user changes both
    ([ENT-TGT-6](#ent-tgt-6)). If it cannot, at the end of its range, the low target
    moves instead;
  - what is sent to the active source follows [ENT-CAP-7](#ent-cap-7);
  - a takeover of a target in the same update of the source arrives
    after, and wins ([EXEC-2](#exec-2)): the target brought back in line is not sent
    yet ([ENT-SEND-3](#ent-send-3)), and the value adopted is not sent back;
  - in a bi-source `heat_cool`, the phase is checked on the targets
    brought back in line ([ENT-PHASE-2](#ent-phase-2)).

**Gap between low and high**

- **ENT-TGT-5**<a id="ent-tgt-5"></a> The low target stays at least `min_gap` ([§3.1.6](#316-temperature-limits-and-gap)) below the
  high target, when the AC entity has low/high: a configured mode shows them
  ([ENT-FEAT-3](#ent-feat-3)).
  - Without, no mode uses low and high: they are only kept, and one
    never moves the other.
  - When a mode starts to show low/high, at its discovery or once
    `low_high_seen` is set, the gap is applied on the change of
    capabilities ([ENT-TGT-4](#ent-tgt-4)).
  - The ranges may leave no room for the gap: the low target cannot go
    below the high one by `min_gap` within their ranges. Only the ranges
    of the sources can cause this ([CFG-LIM-1](#cfg-lim-1)). The low target then goes to
    the minimum of its range and the high target to the maximum of its
    range: the gap is as large as they allow.
- **ENT-TGT-6**<a id="ent-tgt-6"></a> The user sets low and high together: Home Assistant asks
  for both. A target the user changes is one whose value asked differs
  from the value shown ([ENT-TGT-11](#ent-tgt-11)); the card changes one at a time. When
  they are closer than the gap ([ENT-TGT-5](#ent-tgt-5)):
  - one target changed: it is kept, and the other one moves away from it
    to keep the gap, on the temperature step of the AC entity, rounded away from it. This
    is the same rule as a takeover ([ENT-TGT-9](#ent-tgt-9)). If the other one cannot
    move far enough, it stops at the end of its range, and the target
    changed gives way: it stops at the gap from the other one;
  - both changed, or none: the high target moves up to keep the gap, on
    the temperature step of the AC entity, rounded away from the low one. If it cannot
    move, at the end of its range, the low target moves down instead.

  Example with `min_gap` 2 °C and a range 16–30 °C: from 22 / 24, high
  lowered to 23 gives 21 / 23. From 28 / 30, low raised to 29 stays
  28 / 30.

**Set by the user**

- **ENT-TGT-7**<a id="ent-tgt-7"></a> `U=>AC_set_settings` with temperature targets:
  - these values are refused with an error, and nothing is kept or sent:
    - a value outside the range shown by the AC entity now ([ENT-RANGE-2](#ent-range-2)).
      It is the range of the current state, even with an `hvac_mode` in
      the request;
    - a `target_temp_low` above `target_temp_high`;
    - a `temperature` while the AC entity does not declare
      `TARGET_TEMPERATURE`, or a `target_temp_low` / `target_temp_high`
      while it does not declare `TARGET_TEMPERATURE_RANGE` ([ENT-FEAT-3](#ent-feat-3)).

    Home Assistant makes these checks itself, before it calls the
    AC entity; the AC entity checks the same. In a new entry, the features come
    from the provisional capabilities of the sources ([ENT-CAP-4](#ent-cap-4)).
    `temperature` is accepted as soon as a mode shows a single
    temperature target, provisionally or not, and low/high as soon as a
    mode shows them. A bi-source `heat_cool` always does ([ENT-FEAT-5](#ent-feat-5));
  - a value within the range shown, but outside the range of the
    temperature target it sets ([ENT-RANGE-5](#ent-range-5)), is brought to the nearest
    end of that range, without error. The gap is then applied
    ([ENT-TGT-6](#ent-tgt-6)). This happens:
    - in `OFF`, where the range shown is the widest of the modes with a
      temperature target ([ENT-RANGE-2](#ent-range-2));
    - with `target_temp_low` / `target_temp_high` in a mode that shows
      `temperature`, such as `target_temp_low` in `cool`;
    - in a mode not discovered yet, shown in its provisional range
      ([ENT-CAP-4](#ent-cap-4));
    - with an `hvac_mode`, since the range checked is the one of the
      current state;
  - a single `temperature` sets T, the temperature target every mode
    shows as `temperature` ([§1.3.4.3](#1343-temperature-targets-used-by-each-mode)). This holds too in `OFF`, and when
    the current mode does not use T, as long as the AC entity declares
    `TARGET_TEMPERATURE` because another mode shows it. T is then kept,
    not sent. The current mode does not use T when its source has no
    temperature target, or has low/high, provisionally or not
    ([ENT-FEAT-5](#ent-feat-5));
  - `target_temp_low` / `target_temp_high` set low / high;
  - when the values kept are not the ones asked, because of the gap, the
    range or the temperature step, the AC entity writes its state in Home Assistant even
    when it did not change. The card then shows the values kept, not the
    ones it asked. Example with a range 16–30 °C and `min_gap` 2 °C: from
    28 / 30, low raised to 29 stays 28 / 30, and the card goes back to 28;
  - with an `hvac_mode` in the same user request, the mode and the temperature
    targets are handled together: the AC entity switches to the new mode
    (`U=>AC_set_mode`), and the temperature targets are set for that new
    mode ([§1.3.4.3](#1343-temperature-targets-used-by-each-mode)). The source of the new mode gets the mode and the
    temperature targets in the same `AC.apply` (`AC=>S_request` then
    `AC=>S_settings`). If the mode is refused ([ENT-STATE-4](#ent-state-4)), the whole
    request is refused: no temperature target is kept either.

**Sent to the source**

- **ENT-TGT-8**<a id="ent-tgt-8"></a> The AC entity sends to the active source the temperature targets its
  mode sends (`AC=>S_settings`, [§1.3.4.3](#1343-temperature-targets-used-by-each-mode)), each one, in this order:
  - brought into the range of the mode ([ENT-RANGE-4](#ent-range-4)), on the scale of
    the AC entity ([CFG-SENS-1](#cfg-sens-1));
  - for low and high, the gap is applied again (`min_gap`, [ENT-TGT-5](#ent-tgt-5)) on
    the values sent. The high target moves up. If it is at the maximum
    of the range, the low target moves down instead. In the phase `cool`
    of a bi-source `heat_cool`, to a source with low/high ([ENT-FEAT-4](#ent-feat-4)),
    the low target moves first: high, the target of the phase, is kept.
    A range of the mode narrower than `min_gap` cannot hold the gap: the
    two ends of the range are sent;
  - converted for the source, last: plus the offset of the mode
    ([CFG-SENS-1](#cfg-sens-1));
  - rounded to the temperature step of that source, not the one of the AC entity. A
    source without temperature step uses the Home Assistant default, 0.5 °C (1 °F),
    as in [ENT-STEP-1](#ent-step-1). For low and high, the target moved for the gap is
    rounded away from the other one, as in [ENT-TGT-6](#ent-tgt-6). The value sent
    never leaves the `min_temp` / `max_temp` of the source: when a limit
    is not on that temperature step, a value that rounding would take out is rounded
    toward the inside.

  The values kept by the AC entity do not change. Low and high are sent
  together. Example: with a radiator at a temperature step of 0.5 and an AC at 1, a
  target of 24.5 °C stays 24.5 °C in the AC entity, and the AC gets 25 °C.

  For a bi-source `heat_cool`, the active source is the source of the
  phase, and it gets what the mode of its phase sends ([§1.3.4.3](#1343-temperature-targets-used-by-each-mode)): in
  phase `heat`, the heat source gets low; in phase `cool`, the cool
  source gets high. A phase source with low/high in the mode of its
  phase gets the pair ([ENT-FEAT-4](#ent-feat-4)); a phase source without temperature
  target gets none.

  > **Why the gap again:** each target is brought into the range of the
  > mode on its own, so the pair sent can lose its gap, even when the
  > values kept have it. A device with its own minimum gap could then
  > refuse or correct the pair, and the setting would never be applied
  > ([MON-SRC-4](#mon-src-4)). Example with a `heat_cool` source at 16–28 °C and
  > `min_gap` 2 °C: the source gets 26 / 28 in every case below.
  > - kept 27 / 29, in the wider range of the targets ([ENT-RANGE-5](#ent-range-5));
  > - kept 30 / 30, with a gap broken by a takeover ([ENT-TGT-9](#ent-tgt-9));
  > - kept 31 / 33, taken outside the range.

**Changed on the source (takeover)**

- **ENT-TGT-9**<a id="ent-tgt-9"></a> A temperature target changed on the active source (`S=>AC_settings`)
  becomes the temperature target of the AC entity. The source wins:
  - the value taken is the value of the source minus the offset of its
    mode, rounded to the temperature step of the AC entity;
  - it is kept even outside the limits and the range of the AC entity, until
    the capabilities change ([ENT-TGT-4](#ent-tgt-4));
  - it is not sent back to the source;
  - the other temperature target moves to keep the gap ([ENT-TGT-5](#ent-tgt-5)), as
    when the user changes one ([ENT-TGT-6](#ent-tgt-6)). Unlike the user, the
    temperature target taken never gives way. If the other one cannot
    move, at the end of its range, the gap is broken: [ENT-TGT-5](#ent-tgt-5) does not
    hold until the next change of a target by the user ([ENT-TGT-6](#ent-tgt-6)) or of
    the capabilities ([ENT-TGT-4](#ent-tgt-4)). Example: low taken at 30 °C from the
    radiator of a bi-source `heat_cool`, with high at the maximum of its
    range, 30 °C, gives low 30, high 30;
  - the target moved for the gap is sent to the active source when it
    uses it ([ENT-TGT-8](#ent-tgt-8)): low and high go together, the one taken with
    the value the source shows. Example: source at 19 / 24, `min_gap`
    2 °C, low set to 23 on the source: the AC entity keeps 23 / 25, and the
    source gets 23 / 25;
  - when the source changes both low and high, both are taken as they
    are, gap included;
  - in a bi-source `heat_cool`, the phase is checked on the targets
    taken ([ENT-PHASE-2](#ent-phase-2)).

**First temperature targets**

- **ENT-TGT-10**<a id="ent-tgt-10"></a> A temperature target not stored is taken from the
  settings the sources show (`settings@S`). It is not stored at the first
  start, or when the stored data is lost ([ENT-DATA-1](#ent-data-1)).
  - It is taken when the AC entity enters `OPER`, from `INIT`, or from
    `NO_SOURCE` if it went there first, before the choice `resume`. At
    least one source is then available, and the first `AC.apply` sends
    the targets so taken.
  - Each value is minus the offset of its source ([CFG-SENS-4](#cfg-sens-4)), rounded
    to the temperature step of the AC entity, and kept within the range of its
    temperature target ([ENT-RANGE-5](#ent-range-5)).
  - The sources are looked at in mode order of the first mode each one
    serves ([§0](#0-glossary)). A source that shows nothing is skipped: it is not
    available, or shows no target.
  - T: the single target (`temperature`) of the first source that shows
    one. Else, the middle of the range shown in `OFF` ([ENT-RANGE-2](#ent-range-2)): 21 °C
    with the Home Assistant default range 7–35 °C.
  - low and high: the low/high targets of the first source that shows
    them. Else, in a bi-source `heat_cool`, low from the single target of
    its heat source and high from the single target of its cool source.
    For the missing ones, T − 1 °C and T + 1 °C (2 °F, [CFG-UNIT-1](#cfg-unit-1)).
  - The targets restored are kept as they are: only the missing ones are
    taken. The gap is then applied ([ENT-TGT-5](#ent-tgt-5)), as when the user changes
    both ([ENT-TGT-6](#ent-tgt-6)).

**Shown**

- **ENT-TGT-11**<a id="ent-tgt-11"></a> The AC entity shows the temperature targets of its current mode
  ([§1.3.4.3](#1343-temperature-targets-used-by-each-mode)). In `OFF`:
  - if the AC entity has low/high ([ENT-FEAT-3](#ent-feat-3)), it shows low and high;
  - otherwise, it shows the temperature targets of the mode `turn_on` would start.

  > **Why low and high in `OFF`:** they can be set before turning on.
- **ENT-TGT-12**<a id="ent-tgt-12"></a> A temperature target is shown within what can be reached:
  - in `ON(m)` and `WAITING(m)`, within the range of `m`: the range of its
    source minus the offset of the mode ([ENT-RANGE-1](#ent-range-1)), narrowed by
    `min_temp` / `max_temp` ([ENT-RANGE-3](#ent-range-3));
  - in `OFF`, within the range of the temperature target ([ENT-RANGE-5](#ent-range-5)),
    narrowed by `min_temp` / `max_temp`;
  - beyond, the temperature target cannot be reached, so it is not shown
    beyond. The value kept does not change: it may be outside, for
    example after a takeover ([ENT-TGT-9](#ent-tgt-9)).
- **ENT-TGT-13**<a id="ent-tgt-13"></a> The `target_gaps` attribute of the AC entity lists the
  temperature targets shown otherwise than they are kept: the target
  kept cannot be reached by the current mode, and the AC entity shows it
  within what can be reached ([ENT-TGT-12](#ent-tgt-12)).
  - Each entry gives:
    - `attribute`;
    - `saved`: the value kept;
    - `shown`: the value shown.
  - The list is empty when every target is shown as kept.
  - Example: a low target kept at 14 °C, in `heat_cool` on a heat pump
    whose minimum is 18 °C: the AC entity shows 18 °C, and `target_gaps`
    holds `{attribute: target_temp_low, saved: 14, shown: 18}`.
  - It is informative, not a problem: the temperature target comes back
    when a mode that can reach it runs.

##### 1.3.5.4 Fan and swing values

The options of each mode are in [§1.3.4.6](#1346-fan-and-swing). This section covers the values
the AC entity remembers, shows and sends for `fan_mode`, `swing_mode` and
`swing_horizontal_mode`.

**Memory**

- **ENT-FANV-1**<a id="ent-fanv-1"></a> The AC entity remembers the fan and swing values of each
  mode. The memory is saved across restarts, for the configured modes
  only. The `saved_settings` attribute shows it.

  > **Why:** a mode finds the values it was left with.
- **ENT-FANV-2**<a id="ent-fanv-2"></a> Each mode has its own memory, except:
  - the modes in `sync_modes` share one memory: a fan speed chosen in
    `cool` is used in `dry` too;
  - for a bi-source `heat_cool`, the phase `heat` uses the memory of the
    `heat` mode, and the phase `cool` the memory of the `cool` mode;
  - with `bi_source_sync`, the two phases share one memory of their own.
- **ENT-FANV-3**<a id="ent-fanv-3"></a> A memory only holds a value its modes offer:
  - a memory of its own: a value offered by its mode ([ENT-FAN-1](#ent-fan-1));
  - a shared memory: a value offered by all the modes that share it, the
    shared options ([ENT-FAN-6](#ent-fan-6), [ENT-FAN-8](#ent-fan-8)).

  A value offered by some of them only, such as a `turbo` speed:
  - It is shown and can be chosen in a mode that offers it ([ENT-FAN-3](#ent-fan-3)),
    by the user or on the source by a takeover ([ENT-FANV-4](#ent-fanv-4)). It is sent
    and shown ([ENT-FANV-8](#ent-fanv-8)), but not remembered: the shared memory holds
    its previous value.
  - It is not saved either. It stays the value of the mode until another
    value is chosen, or until the AC entity sends the values of a mode again
    ([ENT-FANV-6](#ent-fanv-6)): an `AC.apply` for another mode, a phase change or a
    restart. The remembered value is then sent and shown.

  A remembered value that is no longer offered, by its mode or by one of
  the modes that share it, is removed: the memory is empty for that
  setting. This happens when a mode is discovered, or when the options of
  a source change (`S=>AC_capabilities`, [ENT-CAP-7](#ent-cap-7)). The same treatment
  applies to a memory of its own and to a shared memory. For a bi-source
  `heat_cool`, the current mode is the mode of the current phase. Three
  cases:
  - the current mode still offers it, because another mode of a shared
    memory lost it: it stays the value shown, as a value not shared
    (above);
  - the current mode no longer offers it: the AC entity takes the value
    its source entity shows now (`settings@S`), as a mode that starts
    with an empty memory ([ENT-FANV-5](#ent-fanv-5)). It is shown, and remembered if
    the memory can hold it. It becomes the value expected from the
    source ([ENT-SEND-1](#ent-send-1)): the source keeps it instead of the value
    removed, and nothing reaches the device, which already shows it
    ([SRC-SET-2](#src-set-2));
  - the mode concerned is not the current one: nothing is sent. The
    next time a mode starts with this empty memory, it takes the value
    of its source ([ENT-FANV-5](#ent-fanv-5)).

**Filled**

- **ENT-FANV-4**<a id="ent-fanv-4"></a> The memory of a mode is updated:
  - when the user sets a value (`U=>AC_set_settings`);
  - when a value is changed on the active source by a takeover
    (`S=>AC_settings`): the source wins;
  - when a mode starts with an empty memory for a setting, with the value
    its source already has ([ENT-FANV-5](#ent-fanv-5)).
- **ENT-FANV-5**<a id="ent-fanv-5"></a> The memory decides what a mode starts with:
  - **empty memory**: nothing is sent, the value of the source is taken.
    - A memory is empty when its mode was not used yet, for a shared
      memory while no synchronized mode was used yet, and after a value
      removed ([ENT-FANV-3](#ent-fanv-3)).
    - The source reports the value its source entity shows, and each
      change of it, without waiting for the end of the settle time
      (`S=>AC_settings`, [SRC-SET-12](#src-set-12)).
    - The AC entity adopts it, and remembers it for that mode. A shared
      memory only holds a shared value ([ENT-FANV-3](#ent-fanv-3));
  - **remembered value**: it is sent ([ENT-FANV-6](#ent-fanv-6)), also at the discovery of
    the mode, once the capability is discovered ([ENT-CAP-7](#ent-cap-7)).
    - For example, a synchronized mode whose shared memory has a value
      ([ENT-FANV-2](#ent-fanv-2)), or a value set in `OFF` ([ENT-FANV-9](#ent-fanv-9)).
    - The value the source reports before getting it ([SRC-SET-12](#src-set-12)) is not
      adopted: it only tells what the source has (`sent(S)`, [ENT-SEND-2](#ent-send-2)),
      and the remembered value is sent.

  Until a synchronized mode is used, its discoveries only change the
  shared options ([ENT-FAN-6](#ent-fan-6)): the shared memory stays empty, and nothing
  is decided for it, except a value set by the user in `OFF`
  ([ENT-FANV-9](#ent-fanv-9)).

**Sent**

- **ENT-FANV-6**<a id="ent-fanv-6"></a> On entering a mode (`AC.apply`), the AC entity sends the
  remembered values of that mode to its source (`AC=>S_settings`). For a
  mode not discovered yet, they are sent at its discovery ([ENT-CAP-5](#ent-cap-5),
  [ENT-CAP-7](#ent-cap-7)).
  - A setting without remembered value is not sent: the source keeps its
    own value, which the AC entity takes ([ENT-FANV-5](#ent-fanv-5)).
- **ENT-FANV-7**<a id="ent-fanv-7"></a> A value set by the user is sent to the active source in
  `ON(m)`, and in `WAITING(m)` / `WAITING_PHASE(p)` ([ENT-SET-1](#ent-set-1)).

**Shown**

- **ENT-FANV-8**<a id="ent-fanv-8"></a> The AC entity shows:
  - in `ON(m)` and `WAITING(m)`: the value remembered for `m`, or the
    value not shared chosen in `m` ([ENT-FANV-3](#ent-fanv-3)). For a bi-source
    `heat_cool`, it is the memory of the current phase ([ENT-FANV-2](#ent-fanv-2)). It is
    the value the AC entity imposes, as for the temperature targets
    ([ENT-TGT-11](#ent-tgt-11)):
    - a takeover is adopted ([ENT-FANV-4](#ent-fanv-4)), so the value shown is then the
      one of the source;
    - a setting not applied by the source keeps the value of the AC entity
      ([SRC-SET-10](#src-set-10)); the gap with the device is reported by the monitoring
      ([MON-SRC-4](#mon-src-4));
    - a mode not discovered yet shows nothing ([ENT-CAP-4](#ent-cap-4)). A setting
      with an empty memory shows nothing until the source reports its
      value ([ENT-FANV-5](#ent-fanv-5));
  - in `OFF` ([ENT-FAN-3](#ent-fan-3)):
    - when every configured mode is in `sync_modes`, the value of the
      shared memory;
    - with a single configured mode, the value remembered for that mode;
    - otherwise, none.
- **ENT-FANV-9**<a id="ent-fanv-9"></a> In `OFF` with every mode synchronized, a value set by the
  user is remembered in the shared memory, and sent when a mode starts.
  With a single configured mode, it is remembered for that mode, and sent
  when it starts.

##### 1.3.5.5 Humidity

The AC entity shows a current humidity, and keeps one target humidity for
all its modes. Unlike the temperature, nothing depends on the mode, and
there is no offset and no external sensor.

**Reference humidity**

- **ENT-HUM-1**<a id="ent-hum-1"></a> With `humidity_sensor` ([§3.1.8](#318-humidity)), the reference
  humidity is its value (`humidity@H`). A value that is not a valid
  number, or whose unit is not `%` ([CFG-HUM-1](#cfg-hum-1)), is no value.
- **ENT-HUM-2**<a id="ent-hum-2"></a> Without `humidity_sensor`, or while it has no valid value,
  the reference humidity follows `humidity_reference` ([§3.1.8](#318-humidity)):
  - `mean`: the mean of the readings of the source entities. Each source
    entity counts once, even when it serves several modes. A source
    counts when it shows a current humidity (`humidity@S`), whatever its
    state, `OFF` included, and whatever the current mode;
  - a mode: the current humidity of the source entity of that mode.

  > **Why:** the current humidity does not depend on the mode. What
  > matters is that the reading is valid.

- **ENT-HUM-3**<a id="ent-hum-3"></a> Without reading, there is no reference humidity (`None`):
  no source is counted, or the chosen source shows no current humidity.
  A chosen source without reading does not fall back to the mean.
- **ENT-HUM-4**<a id="ent-hum-4"></a> The AC entity shows the reference humidity as its
  `current_humidity`, in every sub-state of `OPER`. It is computed again
  on every event that can change it, as in [ENT-REF-7](#ent-ref-7): `H=>AC_humidity`,
  `S=>AC_humidity`, entry of `OPER`, a source that becomes available or
  `UNUSABLE`.

**Feature, range and humidity step**

- **ENT-HUM-5**<a id="ent-hum-5"></a> The AC entity declares `TARGET_HUMIDITY` when at least one
  source declares it ([SRC-DATA-14](#src-data-14)). It does not change with the current mode.
- **ENT-HUM-6**<a id="ent-hum-6"></a> The range of the target humidity goes from the lowest
  `min_humidity` to the highest `max_humidity` of the sources that
  declare `TARGET_HUMIDITY`. The options `min_humidity` and
  `max_humidity` ([§3.1.8](#318-humidity)) can only narrow it. It does not change with
  the current mode, nor in `OFF`.

  > **Why:** the target is the same for all modes: the user can set it
  > over the whole range, whatever the current mode.

- **ENT-HUM-7**<a id="ent-hum-7"></a> The humidity step is the largest value that
  divides exactly the humidity step of every source that declares
  `TARGET_HUMIDITY`. A source without humidity step counts as 1 %. It does not
  change with the current mode.

**Target humidity**

- **ENT-HUM-8**<a id="ent-hum-8"></a> The target humidity belongs to the AC entity, not to the
  sources.
  - It is kept when the mode changes, in `OFF`, in `WAITING(m)`, in a
    mode whose source does not declare `TARGET_HUMIDITY`, and across
    restarts ([§1.3.6](#136-stored-data)).
  - It is always on the humidity step of the AC entity.
  - Set by the user or taken as a first value, it is within the range.
    Taken from a source, it is kept as it is, even outside the range
    ([ENT-HUM-11](#ent-hum-11)).
- **ENT-HUM-9**<a id="ent-hum-9"></a> Set by the user (`set_humidity`): accepted in every state
  of `OPER` while the AC entity declares `TARGET_HUMIDITY`, refused with an
  error otherwise. A value outside the range shown is refused with an
  error. Another value is rounded to the humidity step of the AC entity, and kept.
- **ENT-HUM-10**<a id="ent-hum-10"></a> Sent: the active source gets the target humidity when it
  declares `TARGET_HUMIDITY`, as the temperature targets
  ([ENT-SET-1](#ent-set-1), [ENT-TGT-8](#ent-tgt-8)). In a bi-source `heat_cool`, it is the source
  of the current phase. At each change of mode or phase, the new active
  source gets it. In `OFF`, nothing is sent.
  - The value sent is brought into the range of that source, then
    rounded to its humidity step, toward the inside of its range.
  - The value kept by the AC entity does not change.

  > **Why:** a value is not lost because one source cannot reach it.
- **ENT-HUM-11**<a id="ent-hum-11"></a> Takeover: a target humidity changed on the active source
  ([SRC-SET-11](#src-set-11)) becomes the target humidity of the AC entity. The source
  wins.
  - It is rounded to the humidity step of the AC entity, and kept as it is, even
    outside the range and the limits, until the capabilities change
    ([ENT-HUM-12](#ent-hum-12)).
  - It is not sent back.
  - From another source, or while the AC entity is `OFF`, it is ignored
    ([ENT-SET-2](#ent-set-2)).
- **ENT-HUM-12**<a id="ent-hum-12"></a> On a change of the humidity capabilities ([ENT-CAP-7](#ent-cap-7)),
  and when the AC entity leaves `INIT`:
  - the target humidity is rounded to the humidity step of the AC entity, then
    brought into the range. A takeover does not survive a change of the
    capabilities;
  - the value expected by the active source is computed again, and sent
    if it differs ([ENT-SEND-3](#ent-send-3)). A source that starts to declare
    `TARGET_HUMIDITY` gets it.
- **ENT-HUM-13**<a id="ent-hum-13"></a> First value: when no target humidity is stored, it is
  taken when the AC entity enters `OPER`, or later, when the AC entity starts
  to declare `TARGET_HUMIDITY`.
  - It is the target humidity (`humidity`) shown by the first source
    that shows one, the sources taken in mode order of the first mode
    each one serves ([§0](#0-glossary)).
  - Else, it is the middle of the range.
  - It is rounded to the humidity step of the AC entity, to the nearest value, down
    when it is exactly between two. It is kept within the range.
  - A target humidity restored is kept as it is ([ENT-HUM-12](#ent-hum-12)).

  > **Why:** the AC entity starts from what the device already does, and
  > sends it nothing new at the first start.

- **ENT-HUM-14**<a id="ent-hum-14"></a> Shown: while the AC entity declares `TARGET_HUMIDITY`, it
  shows the target humidity (`humidity`) as kept, with its range and humidity step
  (`min_humidity`, `max_humidity`, `target_humidity_step`). It does so
  whatever its state and its mode, `OFF` included.

  > **Why:** there is one value for all modes. The humidity control stays
  > usable, and does not change from one mode to another.

##### 1.3.5.6 Outside temperature

The AC entity reads an outside temperature. The mono-source mode
([§1.3.3.2](#1332-mono-source-mode)) and the bi-source mode ([ENT-WANT-5](#ent-want-5)) use it to put
their sources at rest.

- **ENT-OUT-1**<a id="ent-out-1"></a> With `outside_temperature_sensor` ([§3.1.3](#313-temperature-readings)), the
  outside temperature is:
  - for a sensor, `temperature@O` ([§1.1.2](#112-events-and-data));
  - for a weather entity, its forecast `outside_forecast` ahead ([ENT-OUT-2](#ent-out-2)),
    or `temperature@O` with `outside_forecast` 0.

  It is computed at the start (`HA=>AC_start`), then again on every event
  that can change it: `O=>AC_temperature`, `O=>AC_forecast`. The
  AC entity shows it in `outside_temperature` ([§2.2](#22-attributes-of-the-ac-entity)).

  > **Why:** no filtering. A sensor that needs one (in the sun, noisy) is
  > smoothed by a *Statistics* helper of Home Assistant, chosen as
  > `outside_temperature_sensor`.

- **ENT-OUT-2**<a id="ent-out-2"></a> **Forecast.** The forecast `outside_forecast` ahead is the
  temperature of the last forecast received (`O=>AC_forecast(f)`) at that
  time, interpolated between the two points around it. Example: at 7:30
  with `outside_forecast` 2 h, points 9:00 at 12 °C and 10:00 at 16 °C:
  14 °C.
  - The AC entity asks for the forecast (`AC=>O_get_forecast`) at the start
    (`HA=>AC_start`), on every `O=>AC_temperature`, and every 30 min from
    the start (`ACsem_forecast_timeout`).
  - Without a point on each side of that time, the outside temperature
    is `temperature@O`. This happens when no forecast was received yet,
    or when it is empty or too short.

  > **Why:** the building is slow: heating now serves the comfort of the
  > next hours. A source can rest before the outside warms up. If the
  > forecast is wrong, the room leaves its zone and the source runs again.
  >
  > The forecast is asked on `O=>AC_temperature`: a weather entity loaded
  > after the start gives its forecast with its first value, without
  > waiting for the timer. A provider updates its temperature and its
  > forecast together.

- **ENT-OUT-3**<a id="ent-out-3"></a> **Outside control switch.** `switch.<name>_outside_control`
  ([§2.1](#21-entities-created)) turns the outside control on or off. Its state is
  stored across restarts. It is on by default.
- **ENT-OUT-4**<a id="ent-out-4"></a> **Usable.** The outside temperature is usable when:
  - `outside_temperature_sensor` is set;
  - `rest_management` and the outside control ([ENT-OUT-3](#ent-out-3)) are on;
  - the outside and the reference temperatures have a value ([ENT-REF-3](#ent-ref-3)).

  Not usable, no source rests on it: a resting source runs again.

  > **Why:** without a value, nothing shows that the source is useless.
  > Comfort comes first.

#### 1.3.6 Stored data

Stored data of the AC entity, saved across restarts at each change
(`save`, [END-1](#end-1)):

| Data | Content | Rules |
|---|---|---|
| Mode | `off` or `m`: the mode of `OFF`, `ON(m)` or `WAITING(m)`; `INIT` and `NO_SOURCE` keep it. | [ENT-STATE-1](#ent-state-1) |
| Last used mode | The mode of the last `ON(m)`. | [ENT-STATE-2](#ent-state-2) |
| Phase | The current phase of a bi-source `heat_cool`, only while the stored mode is `heat_cool`. | [ENT-PHASE-1](#ent-phase-1) |
| Temperature targets | low, high and T, as kept. | [ENT-TGT-1](#ent-tgt-1), [ENT-TGT-2](#ent-tgt-2) |
| Target humidity | As kept. | [ENT-HUM-8](#ent-hum-8) |
| Outside control | The state of the outside control switch. | [ENT-OUT-3](#ent-out-3) |
| Forced | Whether the active source of the stored mode is forced (`forced`), only while the stored mode is that mode. | [ENT-MONO-3](#ent-mono-3), [ENT-PHASE-9](#ent-phase-9), [ENT-TYPE-7](#ent-type-7) |
| Fan/swing memory | The remembered values of each memory (of a mode, of `sync_modes`, of `bi_source_sync`), for the configured modes only. | [ENT-FANV-1](#ent-fanv-1), [ENT-FANV-2](#ent-fanv-2) |

- **ENT-DATA-1**<a id="ent-data-1"></a> At `HA=>AC_start`, the stored data is read and restored.
  Each missing value is handled alone, as for a source ([SRC-DATA-4](#src-data-4)):
  - no stored mode, or a mode no longer configured → `off`, with the
    choice `resume` ([ENT-INIT-1](#ent-init-1));
  - no last used mode, or a mode no longer configured → none: as if no
    mode was ever used ([ENT-STATE-2](#ent-state-2), [ENT-INIT-4](#ent-init-4));
  - no phase → none: the phase is then chosen without it ([ENT-WANT-6](#ent-want-6));
  - a temperature target missing → taken from the sources when the
    AC entity enters `OPER` ([ENT-TGT-10](#ent-tgt-10));
  - no target humidity → taken as a first value ([ENT-HUM-13](#ent-hum-13));
  - no outside control → on ([ENT-OUT-3](#ent-out-3));
  - no `forced` → false;
  - no remembered value in a memory → empty memory ([ENT-FANV-5](#ent-fanv-5)); the
    memory of a mode no longer configured is dropped ([ENT-FANV-1](#ent-fanv-1)).
- **ENT-DATA-2**<a id="ent-data-2"></a> A stored value that is not valid is dropped, and handled
  as missing ([ENT-DATA-1](#ent-data-1)). The other stored data is restored.
  - A value is not valid when it is corrupted, or not of its type: a
    temperature target or a target humidity that is not a number, a
    fan/swing value that is not text.
  - The stored data of the AC entity and that of its sources are
    independent: a loss on one side changes nothing on the other.

## 2. Entities and attributes

### 2.1 Entities created

Each config entry creates one AC entity, two monitoring binary
sensors (never `unavailable` while the entry is loaded, [MON-SENS-4](#mon-sens-4)),
and, with `outside_temperature_sensor` and `rest_management` on, a switch.
Their names come from the
`name` of the entry ([§3.1.1](#311-general)).

```mermaid
flowchart LR
    subgraph Entry["Config entry 'Living room'"]
        C[climate.living_room<br/>AC entity]
        S["binary_sensor.living_room_monitoring_sources<br/>device class problem"]
        T["binary_sensor.living_room_monitoring_temperatures<br/>device class problem"]
        W["switch.living_room_outside_control<br/>with rest_management"]
    end
    C --> S & T
    W --> C
```

| Entity | Role | Detail |
|---|---|---|
| `climate.<name>` | The AC entity. | [§1.3](#13-ac-entity-behavior), [§2.2](#22-attributes-of-the-ac-entity) |
| `binary_sensor.<name>_monitoring_sources` | On while the source devices do not respond or do not obey (device class problem). | [§4.2](#42-sources-monitoring_sources) |
| `binary_sensor.<name>_monitoring_temperatures` | On while the temperature readings are not consistent (device class problem). | [§4.3](#43-temperatures-monitoring_temperatures) |
| `switch.<name>_outside_control` | The outside control, on or off. Only with `outside_temperature_sensor` and `rest_management` on. | [ENT-OUT-3](#ent-out-3) |

- **ENT-LANG-1**<a id="ent-lang-1"></a> The entity ids come from the `name` of the entry, and do
  not follow the language of Home Assistant. Only the names shown follow
  it, in English or French.

### 2.2 Attributes of the AC entity

Standard attributes of a Home Assistant `climate` entity:

| Attribute | Content | Detail |
|---|---|---|
| `hvac_mode` | The current mode; unknown in `WAITING(m)`. | [§1.3.2](#132-state-management) |
| `hvac_modes` | `off` and the configured modes. | [ENT-HVAC-1](#ent-hvac-1) |
| `hvac_action` | In `ON(m)`, the action of the active source (`None` when it has none); `off` in `OFF`; `None` in `WAITING(m)`. | [ENT-OFF-1](#ent-off-1), [ENT-ON-1](#ent-on-1), [ENT-ON-2](#ent-on-2), [ENT-WAIT-2](#ent-wait-2) |
| `current_temperature` | The reference temperature. | [§1.3.5.1](#1351-reference-temperature) |
| `temperature`, `target_temp_low`, `target_temp_high` | The temperature targets shown by the current mode. | [§1.3.4.3](#1343-temperature-targets-used-by-each-mode), [ENT-TGT-11](#ent-tgt-11) |
| `min_temp`, `max_temp` | The range shown. | [ENT-RANGE-2](#ent-range-2) |
| `target_temp_step` | The temperature step of the AC entity. | [ENT-STEP-1](#ent-step-1) |
| `current_humidity` | The reference humidity; absent when there is none. | [ENT-HUM-4](#ent-hum-4) |
| `humidity` | The target humidity, while the AC entity declares `TARGET_HUMIDITY`. | [ENT-HUM-14](#ent-hum-14) |
| `min_humidity`, `max_humidity`, `target_humidity_step` | The range of the target humidity and its humidity step, while the AC entity declares `TARGET_HUMIDITY`. | [ENT-HUM-6](#ent-hum-6), [ENT-HUM-7](#ent-hum-7) |
| `fan_mode(s)`, `swing_mode(s)`, `swing_horizontal_mode(s)` | The fan and swing options and values. | [§1.3.4.6](#1346-fan-and-swing), [§1.3.5.4](#1354-fan-and-swing-values) |

Extra attributes:

| Attribute | Content | Detail |
|---|---|---|
| `active_entity_id` | The active source, or `None`. | [§0](#0-glossary) |
| `phase` | The current phase of a bi-source `heat_cool` (`heat` or `cool`, also in `WAITING(heat_cool)` entered from `ON(heat_cool)`, where it is kept), else `None`. After a restart that resumes in `WAITING(heat_cool)`, no phase is chosen yet: `None` until a phase source comes back ([ENT-TYPE-7](#ent-type-7)). It tells the phase also when both phases use the same source entity. | [§1.3.3.3](#1333-bi-source-mode) |
| `mode_entity_ids` | `{mode: source entity}` of each mode with its own source entity (`<mode>_entity`), as configured. A bi-source `heat_cool` has none, so it is not listed: its phases use the sources listed for `heat` and `cool`. | [§3.1.2](#312-modes) |
| `unavailable_modes` | The modes listed but not available. | [ENT-HVAC-4](#ent-hvac-4) |
| `foreign_modes` | `{source: mode}` of the sources running a mode they do not serve. | [ENT-STATE-5](#ent-state-5) |
| `saved_targets` | The three temperature targets, as kept. | [ENT-TGT-1](#ent-tgt-1) |
| `saved_settings` | The fan and swing values remembered for each mode (not recorded in the history). | [ENT-FANV-1](#ent-fanv-1) |
| `target_gaps` | The temperature targets shown otherwise than they are kept. | [ENT-TGT-13](#ent-tgt-13) |
| `min_gap` | The smallest gap between the low and high targets, as configured ([§3.1.6](#316-temperature-limits-and-gap)). | [ENT-TGT-5](#ent-tgt-5) |
| `outside_temperature` | The outside temperature, or `None`. Only with `outside_temperature_sensor`. | [ENT-OUT-1](#ent-out-1) |
| `outside_rest` | `true` while the source rests because of the outside temperature. Only with `outside_temperature_sensor` and `rest_management` on. | [ENT-MONO-2](#ent-mono-2), [ENT-PHASE-8](#ent-phase-8) |

- **ENT-LANG-2**<a id="ent-lang-2"></a> Home Assistant shows in the language of the user, English
  or French:
  - the names of the extra attributes;
  - the values of `phase` and `unavailable_modes`;
  - the names of the attributes of the monitoring sensors.

The attributes of the monitoring sensors are in [§4](#4-monitoring).

### 2.3 Home Assistant versions

- **ENT-HA-1**<a id="ent-ha-1"></a> The entities work with Home Assistant before and after
  2026.11. From 2026.11, Home Assistant reads the temperature properties
  of a `climate` entity under new names (`native_temperature_unit`,
  `native_current_temperature`, `native_target_temperature`,
  `native_target_temperature_low`, `native_target_temperature_high`);
  before, it reads them without `native_`. The AC entity provides both.
- **ENT-HA-2**<a id="ent-ha-2"></a> The tests run on a version before 2026.11 and on a version
  from 2026.11.

  > **Why:** both paths are checked.
- **ENT-HA-3**<a id="ent-ha-3"></a> The integration needs Home Assistant
  2026.6 or later.

  > **Why:** the AC card needs it, and the integration keeps the same
  > minimum.

### 2.4 Dashboard card

The card that shows an AC entity has its own spec:
[CARD_SPEC.md](CARD_SPEC.md).

- **ENT-CARD-1**<a id="ent-card-1"></a> The integration provides the card to
  the dashboards. Nothing else is installed.

## 3. Configuration

The configuration of an entry is set in the UI (config flow, options
flow) or in the YAML ([§3.2](#32-yaml)). Each option is named in the tables of [§3.1](#31-configuration-parameters),
each constraint is a rule, and the checks are gathered in [§3.3](#33-checks). The
*Required* column tells whether an option must be set: only `name` is,
and at least one `<mode>_entity` ([CFG-MODE-4](#cfg-mode-4)); an option not set takes
its default.

What the configuration changes elsewhere:

- a change of the configuration reloads the entry and sets the AC entity to
  `OFF` ([ENT-INIT-4](#ent-init-4)); the modes listed, and whether a mode is mono-source
  or bi-source, follow it ([ENT-HVAC-1](#ent-hvac-1), [ENT-TYPE-1](#ent-type-1));
- a source entity removed from the configuration is no longer managed,
  and loses its stored data ([SRC-DATA-9](#src-data-9));
- deleting the entry erases all its stored data ([END-3](#end-3)).

### 3.1 Configuration parameters

- **CFG-UNIT-1**<a id="cfg-unit-1"></a> The temperature options are in the unit of Home
  Assistant. A *temperature* is a value on the scale. A *temperature
  gap* is a difference, such as an offset, an anticipation or a gap.
  - The tables give their bounds and defaults in °C, with the °F value
    in parentheses.
  - For a temperature gap, the °F value is the gap times 1.8, rounded to
    the whole °F, as for the temperature step ([§1.3.4.4](#1344-temperature-step)).

#### 3.1.1 General

| Option | Required | Type | Default | Effect |
|---|---|---|---|---|
| `name` | yes | string, unique | — | Title of the entry, and name of the AC entity (the monitoring sensors are named after it, [§2.1](#21-entities-created)). In YAML, it identifies the entry ([CFG-YAML-2](#cfg-yaml-2)). |

- **CFG-NAME-1**<a id="cfg-name-1"></a> `name` is unique among all the entries of the
  integration, created from the UI or from the YAML alike, ignoring case:
  `Living room` and `living room` are the same name.
  - An entry whose name is already used is refused ([CFG-CHECK-1](#cfg-check-1)).
  - A YAML entry whose name is used by an entry of the UI is not
    imported, and the error is logged ([CFG-YAML-5](#cfg-yaml-5)).
- **CFG-NAME-2**<a id="cfg-name-2"></a> In the YAML, the name identifies the entry
  ([CFG-YAML-2](#cfg-yaml-2)). Renaming a YAML entry:
  - deletes the entry of the old name, with all its stored data
    ([CFG-YAML-3](#cfg-yaml-3), [END-3](#end-3));
  - creates a new entry, which starts as at a first start:
    - no stored mode;
    - first temperature targets taken from the sources ([ENT-TGT-10](#ent-tgt-10));
    - sources not discovered until their source entity is read
      ([SRC-DATA-4](#src-data-4)).

#### 3.1.2 Modes

| Option | Required | Type | Default | Effect |
|---|---|---|---|---|
| `heat_entity` | one at least ([CFG-MODE-4](#cfg-mode-4)) | `climate.*` | none | Source entity of the `heat` mode. |
| `cool_entity` | one at least ([CFG-MODE-4](#cfg-mode-4)) | `climate.*` | none | Source entity of the `cool` mode. |
| `heat_cool_entity` | one at least ([CFG-MODE-4](#cfg-mode-4)) | `climate.*` | none | Source entity of the `heat_cool` mode (mono-source). |
| `auto_entity` | one at least ([CFG-MODE-4](#cfg-mode-4)) | `climate.*` | none | Source entity of the `auto` mode. |
| `dry_entity` | one at least ([CFG-MODE-4](#cfg-mode-4)) | `climate.*` | none | Source entity of the `dry` mode. |
| `fan_only_entity` | one at least ([CFG-MODE-4](#cfg-mode-4)) | `climate.*` | none | Source entity of the `fan_only` mode. |

- **CFG-MODE-1**<a id="cfg-mode-1"></a> Each mode has at most one source entity of its own
  (`<mode>_entity`). A source entity can serve several modes, in one
  entry or in several; its options must then be consistent ([CFG-SENS-4](#cfg-sens-4),
  [CFG-SENS-5](#cfg-sens-5)).
- **CFG-MODE-2**<a id="cfg-mode-2"></a> A source entity cannot be an AC entity, created by
  Adaptative Climate in this entry or in another. Such a configuration is
  refused.

  > **Why:** the calls would loop.
- **CFG-MODE-3**<a id="cfg-mode-3"></a> Declaring `heat_entity` and `cool_entity` gives a
  **bi-source** `heat_cool` mode, unless `heat_cool_entity` is also
  declared: `heat_cool` is then mono-source, with that source. A mode
  without source entity is not configured, and not listed ([ENT-HVAC-1](#ent-hvac-1)).
  The modes and their sources: [§1.3.3.1](#1331-mode-algorithms), [ENT-TYPE-1](#ent-type-1).
- **CFG-MODE-4**<a id="cfg-mode-4"></a> At least one mode has a source entity: a configuration
  without any is refused.
- **CFG-MODE-5**<a id="cfg-mode-5"></a> When an entry is created or its configuration changed,
  from the UI or the YAML, each source entity is checked against the
  source modes it serves:
  - it shows its `hvac_modes` and one of them is missing: the
    configuration is refused;
  - it does not show them, because it is `unavailable`, `unknown` or not
    loaded yet: the configuration is accepted. The state machine
    protects: if the source entity, once seen, does not offer the mode,
    the source is `UNUSABLE` ([SRC-UNUS-2](#src-unus-2)) and a Repairs issue is raised
    ([ENT-HVAC-5](#ent-hvac-5)).

  At a start with an unchanged configuration, when the YAML is imported
  again ([CFG-YAML-1](#cfg-yaml-1)), nothing is refused: a mode lost meanwhile is
  handled while running ([SRC-UNUS-2](#src-unus-2)).

  > **Why nothing at a start:** the entry and its stored data are kept.

#### 3.1.3 Temperature readings

The temperature sensor, the offsets and the external sensors of the
sources, the anticipation of the phase switch, and the outside
temperature.

| Option | Required | Type | Default | Effect |
|---|---|---|---|---|
| `temperature_sensor` | no | `sensor.*`, a temperature ([CFG-SENS-6](#cfg-sens-6)) | none | Reference temperature: read by the AC entity (`temperature@T`, [§1.1.2](#112-events-and-data)), its changes sent as `T=>AC_temperature`, converted to the unit of Home Assistant. Without it, the readings of the sources are used ([§1.3.5.1](#1351-reference-temperature)). |
| `heat_offset` | no | temperature gap, -10 to 10 °C (-18 to 18 °F) | 0 | Offset of the source of the `heat` mode ([CFG-SENS-1](#cfg-sens-1)). |
| `cool_offset` | no | temperature gap, -10 to 10 °C (-18 to 18 °F) | 0 | Offset of the source of the `cool` mode ([CFG-SENS-1](#cfg-sens-1)). |
| `heat_cool_offset` | no | temperature gap, -10 to 10 °C (-18 to 18 °F) | 0 | Offset of the source of the `heat_cool` mode ([CFG-SENS-1](#cfg-sens-1); no effect when bi-source, [CFG-SENS-3](#cfg-sens-3)). |
| `auto_offset` | no | temperature gap, -10 to 10 °C (-18 to 18 °F) | 0 | Offset of the source of the `auto` mode ([CFG-SENS-1](#cfg-sens-1)). |
| `dry_offset` | no | temperature gap, -10 to 10 °C (-18 to 18 °F) | 0 | Offset of the source of the `dry` mode ([CFG-SENS-1](#cfg-sens-1)). |
| `fan_only_offset` | no | temperature gap, -10 to 10 °C (-18 to 18 °F) | 0 | Offset of the source of the `fan_only` mode ([CFG-SENS-1](#cfg-sens-1)). |
| `heat_external_sensor` | no | `number.*` / `input_number.*` | none | External temperature input of the source of the `heat` mode ([§1.3.5.2](#1352-external-sensors)). Needs `temperature_sensor` ([CFG-SENS-2](#cfg-sens-2)). |
| `cool_external_sensor` | no | `number.*` / `input_number.*` | none | External temperature input of the source of the `cool` mode ([§1.3.5.2](#1352-external-sensors)). Needs `temperature_sensor` ([CFG-SENS-2](#cfg-sens-2)). |
| `heat_cool_external_sensor` | no | `number.*` / `input_number.*` | none | External temperature input of the source of the `heat_cool` mode ([§1.3.5.2](#1352-external-sensors)). Needs `temperature_sensor` ([CFG-SENS-2](#cfg-sens-2)). No effect when bi-source ([CFG-SENS-3](#cfg-sens-3)). |
| `auto_external_sensor` | no | `number.*` / `input_number.*` | none | External temperature input of the source of the `auto` mode ([§1.3.5.2](#1352-external-sensors)). Needs `temperature_sensor` ([CFG-SENS-2](#cfg-sens-2)). |
| `dry_external_sensor` | no | `number.*` / `input_number.*` | none | External temperature input of the source of the `dry` mode ([§1.3.5.2](#1352-external-sensors)). Needs `temperature_sensor` ([CFG-SENS-2](#cfg-sens-2)). |
| `fan_only_external_sensor` | no | `number.*` / `input_number.*` | none | External temperature input of the source of the `fan_only` mode ([§1.3.5.2](#1352-external-sensors)). Needs `temperature_sensor` ([CFG-SENS-2](#cfg-sens-2)). |
| `phase_anticipation` | no | temperature gap, ≥ 0 | 0 | Bi-source mode: how far inside the temperature targets the phase switches ([ENT-WANT-2](#ent-want-2)), so that the source of the other phase is in place before the temperature reaches its target. At most half of the gap between the targets minus `min_gap`. 0: switch as soon as a temperature target is passed. |
| `outside_temperature_sensor` | no | `sensor.*`, a temperature ([CFG-SENS-6](#cfg-sens-6)), or `weather.*` | none | Outside temperature ([ENT-OUT-1](#ent-out-1)). |
| `outside_forecast` | no | hours, 0 to 24 | 0 | How far ahead the outside temperature is read in the hourly forecast of the weather entity ([ENT-OUT-2](#ent-out-2)). 0: its current temperature. Above 0, needs a weather entity with an hourly forecast ([CFG-SENS-7](#cfg-sens-7)). |
| `rest_management` | no | boolean | on | With `outside_temperature_sensor`: the rest of the sources from the outside temperature, in the mono-source mode ([§1.3.3.2](#1332-mono-source-mode)) and the bi-source mode ([ENT-WANT-5](#ent-want-5)), and the switch ([ENT-OUT-3](#ent-out-3)). Off: never at rest. |
| `outside_gap` | no | temperature gap, ≥ 0 | 1 °C (2 °F) | Rest zone of `heat` and `cool` ([ENT-MONO-1](#ent-mono-1)), and of the bi-source `heat_cool` ([ENT-WANT-3](#ent-want-3)). |
| `room_gap` | no | temperature gap, ≥ 0 | 1.5 °C (3 °F) | Room zone of `heat` and `cool`: the margin left to the device past the target ([ENT-MONO-1](#ent-mono-1)). Keep it above `rest_hysteresis`: the source then runs again before the room gets back to its target. In the bi-source `heat_cool`, the heat and cool thresholds play this role ([ENT-WANT-3](#ent-want-3)). |
| `rest_hysteresis` | no | temperature gap, > 0 | 1 °C (2 °F) | How far out of a zone a temperature must be to change the decision ([§1.3.3.2](#1332-mono-source-mode), [ENT-WANT-5](#ent-want-5)). |

- **CFG-SENS-1**<a id="cfg-sens-1"></a> Offset (`<mode>_offset`, [§0](#0-glossary)): the AC entity is the
  reference, and computes everything on its own scale: the ranges, the
  limits, the gaps and the targets. A negative offset reads colder.
  - What it reads from a source is converted at once to that scale,
    minus the offset: the current temperature, the settings, and
    `min_temp` / `max_temp`. The reading of a source is so a reference
    temperature ([ENT-REF-5](#ent-ref-5)).
  - What it sends is converted last, when it is written: plus the offset.
  - The offset is set per mode, but a source entity has only one
    ([CFG-SENS-4](#cfg-sens-4)). An external sensor forces it to 0 ([CFG-SENS-2](#cfg-sens-2)).
- **CFG-SENS-2**<a id="cfg-sens-2"></a> External sensor (`<mode>_external_sensor`): some source
  devices can regulate with an external temperature, such as a
  thermostatic valve with an "external temperature" number entity, or a
  thermostat following a probe. That entity gets the reference
  temperature, so the source regulates on it ([§1.3.5.2](#1352-external-sensors)).
  - It needs `temperature_sensor`: a configuration that sets an external
    sensor without `temperature_sensor` is refused.
  - The offset of that mode is then 0 ([ENT-EXT-3](#ent-ext-3)). A configuration that
    sets, for the same mode, an external sensor and a `<mode>_offset`
    other than 0 is refused. This holds for a mode with its own source
    entity ([CFG-SENS-3](#cfg-sens-3)).
  - It is set per mode, but a source entity has only one ([CFG-SENS-4](#cfg-sens-4)).
    An external sensor entity named by several modes is written once
    ([ENT-EXT-1](#ent-ext-1)).

  > **Why the offset refused:** an offset never looks set while it has
  > no effect.
- **CFG-SENS-3**<a id="cfg-sens-3"></a> `<mode>_offset` and `<mode>_external_sensor` act on the
  source entity of the mode (`<mode>_entity`). For a mode without its own
  source entity, they have no effect: a mode not configured, or a
  bi-source `heat_cool`. The phases of a bi-source `heat_cool` use the
  options of `heat` and `cool`, the modes their sources serve
  ([ENT-REF-5](#ent-ref-5)).
- **CFG-SENS-4**<a id="cfg-sens-4"></a> The options of a source entity must be consistent: it
  has one external sensor and one offset, whatever the mode.
  - The modes it serves must have the same `<mode>_external_sensor`, or
    none of them.
  - Without external sensor, they must have the same `<mode>_offset`.
    With one, the offset is 0 for all of them ([CFG-SENS-2](#cfg-sens-2)).

  A configuration that breaks it is refused, with an error naming the
  modes. The modes without their own source entity are not counted
  ([CFG-SENS-3](#cfg-sens-3)).

  > **Why:** a source entity has one thermometer and one external input,
  > and its readings and targets must not depend on the mode it is read
  > in. A source `OFF` is in no mode.
- **CFG-SENS-5**<a id="cfg-sens-5"></a> The same holds between entries: a source entity
  declared in several entries must have the same external sensor, or
  none, and, without one, the same offset in all of them. A
  configuration that breaks it is refused, with an error naming the
  other entry and its modes.

  > **Note — known limitation:** two entries with different
  > `temperature_sensor` each write their own value to that external
  > sensor ([ENT-EXT-1](#ent-ext-1)). No real use case: two entries sharing a source
  > entity already fight over its mode and settings.
- **CFG-SENS-6**<a id="cfg-sens-6"></a> `temperature_sensor`, and `outside_temperature_sensor` when it
  is a sensor, give a temperature: their unit
  (`unit_of_measurement`) is a temperature unit (°C, °F, K), converted
  to the unit of Home Assistant.
  - A sensor that shows another unit when the configuration is checked,
    such as a humidity sensor chosen by mistake, is refused.
  - A sensor without unit, such as a template sensor, is accepted: its
    value is read in the unit of Home Assistant.
  - While running, a value with a unit that is not a temperature is not
    valid (`temperature@T` or `temperature@O` `None`, [ENT-REF-1](#ent-ref-1)): the sensor
    is reported as without valid value ([MON-TEMP-4](#mon-temp-4), [MON-TEMP-6](#mon-temp-6)).
- **CFG-SENS-7**<a id="cfg-sens-7"></a> `outside_forecast` above 0 needs a weather entity as
  `outside_temperature_sensor`, with an hourly forecast. A configuration
  with a sensor, or with a weather entity that shows no hourly forecast
  when the configuration is checked, is refused.

  > **Why:** `outside_forecast` would have no effect.

#### 3.1.4 Timers and durations

Every configurable duration is in seconds, and named `<what>_timer`
(the one of the monitoring, `monitoring_delay_timer`, is in [§3.1.5](#315-monitoring)).
`outside_forecast` is not one: a time ahead in the forecast, in hours
([§3.1.3](#313-temperature-readings)).

| Option | Required | Type / range | Default | Effect |
|---|---|---|---|---|
| `removal_confirmation_timer` | no | seconds, ≥ 0 | 60 | How long a capability no longer shown by a source entity stays stored before it is removed ([SRC-DATA-10](#src-data-10)). 0: removed at once. |
| `request_confirmation_timer` | no | seconds, > 0 | 30 | How long a source waits for its source entity to show the state asked before the monitoring reports it out of sync ([§1.2.4](#124-mode-request-confirmation)). |
| `settle_timer` | no | seconds, > 0 | 12 | After the source entity enters a mode asked, how long the settings it shows are ignored ([§1.2.5](#125-setting-request-management)). 12 s by default: integrations that poll their device usually refresh right after a command, then at most every 10 s (Home Assistant debounce of refresh requests); a value reported late by the device arrives within that time, plus a margin. |
| `external_sensor_resend_timer` | no | seconds, > 0 | 900 | How often the value of the temperature sensor is written again to the external sensors, even unchanged ([ENT-EXT-4](#ent-ext-4)). 15 min by default: a margin for devices that need an update at least every 30 min, without loading battery devices. |
| `request_retry_timer` | no | seconds, ≥ `request_confirmation_timer` | 300 | How long a source waits, after a mode request confirmation timed out, before sending the state asked again ([§1.2.4](#124-mode-request-confirmation)). |
| `resync_timer` | no | seconds, ≥ 30 | 1800 | How often a source sends again the settings its source entity does not show ([SRC-SET-8](#src-set-8)). 30 min by default: a background check that catches a lost command or a device back to its own value, without loading the devices. At least 30 s: well above the send retry (5 s, [SRC-SET-7](#src-set-7)). |

- **CFG-TIMER-1**<a id="cfg-timer-1"></a> `request_retry_timer` must be greater than or equal to
  `request_confirmation_timer`: a configuration that breaks it is refused.

  > **Why:** a device is given `request_confirmation_timer` to follow a
  > command. Sending it again sooner, while it does not follow, would
  > only load the device and its cloud, often rate-limited, without
  > giving it more chance to follow.
- **CFG-TIMER-2**<a id="cfg-timer-2"></a> Fixed durations, not configurable. The table gives the
  why of each value.

  | Duration | Value | Rule | Why |
  |---|---|---|---|
  | Send retry timer | 5 s | [SRC-SET-7](#src-set-7) | A failed call is often a short error (device busy, network): one retry soon after; the resync covers a longer one. |
  | Minimum delay of a setting not applied | 30 s | [MON-SRC-4](#mon-src-4) | A device may take that long to show a setting: below it, `monitoring_delay_timer` would report normal delays. |

  > **Why fixed:** they are internal margins, with no use to tune per
  > installation.

#### 3.1.5 Monitoring

| Option | Required | Type / range | Default | Effect |
|---|---|---|---|---|
| `monitoring_gap` | no | temperature gap, > 0 | 2 °C (4 °F) | Largest gap between two temperature readings before it is a problem ([MON-TEMP-1](#mon-temp-1)). |
| `monitoring_delay_timer` | no | seconds, ≥ 0 | 900 | How long a problem lasts before the monitoring reports it ([MON-SRC-1](#mon-src-1), [MON-SRC-4](#mon-src-4), [MON-SRC-5](#mon-src-5), [MON-TEMP-1](#mon-temp-1), [MON-TEMP-4](#mon-temp-4), [MON-TEMP-6](#mon-temp-6); 30 s at least for a setting not applied). 0: at once. |

#### 3.1.6 Temperature limits and gap

| Option | Required | Type | Default | Effect |
|---|---|---|---|---|
| `min_temp` | no | temperature | none | Lowest temperature of the AC entity: narrows the range of the sources ([ENT-RANGE-3](#ent-range-3)). |
| `max_temp` | no | temperature | none | Highest temperature of the AC entity: narrows the range of the sources ([ENT-RANGE-3](#ent-range-3)). |
| `min_gap` | no | temperature gap, ≥ 1 °C (2 °F) | 1 °C (2 °F) | Smallest gap between the low and high targets ([ENT-TGT-5](#ent-tgt-5)). |

- **CFG-LIM-1**<a id="cfg-lim-1"></a> When both are set, `max_temp` must be at least `min_gap`
  above `min_temp`: a configuration that breaks it is refused. The ranges
  of the sources can still be narrower than `min_gap`: [ENT-TGT-5](#ent-tgt-5) and
  [ENT-TGT-8](#ent-tgt-8) handle it.

  > **Why:** the low and high targets can keep their gap ([ENT-TGT-5](#ent-tgt-5)).

#### 3.1.7 Fan and swing

| Option | Required | Type | Default | Effect |
|---|---|---|---|---|
| `sync_modes` | no | list of modes | empty | The modes listed share their fan and swing values: a fan speed chosen in one of them is used in the others ([ENT-FAN-6](#ent-fan-6), [CFG-FAN-1](#cfg-fan-1)). |
| `bi_source_sync` | no | boolean | off | Bi-source `heat_cool` only: its two phases share their fan and swing values, for the options offered by both ([ENT-FAN-8](#ent-fan-8), [CFG-FAN-2](#cfg-fan-2)). |

- **CFG-FAN-1**<a id="cfg-fan-1"></a> `sync_modes`: a mode listed without a source entity is
  ignored. A synchronized mode whose source does not have a setting, and
  a bi-source `heat_cool` listed, are not refused: they are configuration
  errors, judged while running and reported by a warning and a Repairs
  issue ([ENT-FAN-7](#ent-fan-7)).
- **CFG-FAN-2**<a id="cfg-fan-2"></a> `bi_source_sync` only acts on a bi-source `heat_cool`
  ([ENT-FAN-8](#ent-fan-8)): without one, it has no effect. A phase source that does
  not have a setting is reported as in [CFG-FAN-1](#cfg-fan-1) ([ENT-FAN-8](#ent-fan-8)).

#### 3.1.8 Humidity

| Option | Required | Type | Default | Effect |
|---|---|---|---|---|
| `humidity_sensor` | no | `sensor.*`, a humidity ([CFG-HUM-1](#cfg-hum-1)) | none | Reference humidity while it has a valid value (`humidity@H`, [ENT-HUM-1](#ent-hum-1)). |
| `humidity_reference` | no | `mean`, or a mode ([CFG-HUM-2](#cfg-hum-2)) | `mean` | Without valid sensor value: the mean of the sources, or the source of that mode ([ENT-HUM-2](#ent-hum-2)). |
| `min_humidity` | no | %, 0 to 100 | none | Lowest target humidity: narrows the range of the sources ([ENT-HUM-6](#ent-hum-6)). |
| `max_humidity` | no | %, 0 to 100 | none | Highest target humidity: narrows the range of the sources ([ENT-HUM-6](#ent-hum-6)). |

- **CFG-HUM-1**<a id="cfg-hum-1"></a> `humidity_sensor` gives a humidity: its unit is `%`. A
  sensor that shows another unit when the configuration is checked, such
  as a temperature sensor chosen by mistake, is refused. A sensor without
  unit is accepted. While running, a value with another unit is not
  valid ([ENT-HUM-1](#ent-hum-1)).
- **CFG-HUM-2**<a id="cfg-hum-2"></a> `humidity_reference` names a mode with its own source
  entity (`<mode>_entity`). A mode without one is refused: a mode not
  configured, or a bi-source `heat_cool`, which has two. A source entity
  that has no humidity is accepted: the reference humidity is then
  `None` ([ENT-HUM-3](#ent-hum-3)).

  > **Why:** choosing a mode is easier than choosing an entity among
  > many. The mean of several sources is `mean`.

- **CFG-HUM-3**<a id="cfg-hum-3"></a> When both are set, `max_humidity` must be above
  `min_humidity`: a configuration that breaks it is refused.

### 3.2 YAML

The entries can also be declared in `configuration.yaml`:

```yaml
adaptative_climate:
  - name: Living room
    heat_entity: climate.heater
    cool_entity: climate.air_conditioner
    temperature_sensor: sensor.living_room_temperature
```

- **CFG-YAML-1**<a id="cfg-yaml-1"></a> Each YAML entry is imported as a config entry when Home
  Assistant starts. The options are those of [§3.1](#31-configuration-parameters).
- **CFG-YAML-2**<a id="cfg-yaml-2"></a> The `name` identifies the entry, so it must be unique in
  the YAML: two entries with the same name, ignoring case, are refused.
  It must be unique with the entries of the UI too ([CFG-NAME-1](#cfg-name-1)). Renaming:
  [CFG-NAME-2](#cfg-name-2).
- **CFG-YAML-3**<a id="cfg-yaml-3"></a> YAML wins over the UI:
  - an entry changed in the YAML is updated, as by the options in the
    UI ([ENT-INIT-4](#ent-init-4)), when it is valid ([CFG-YAML-5](#cfg-yaml-5));
  - an entry removed from the YAML is deleted ([END-3](#end-3)); an entry still in
    the YAML but invalid is not ([CFG-YAML-5](#cfg-yaml-5));
  - an imported entry has no options in the UI: they would be
    overwritten by the YAML.
- **CFG-YAML-4**<a id="cfg-yaml-4"></a> The entries created from the UI are not affected by the
  YAML. Their options flow saves every option at once: the options
  replace the whole configuration of the entry.
- **CFG-YAML-5**<a id="cfg-yaml-5"></a> The same checks apply to the YAML and to the UI ([§3.3](#33-checks)).
  An invalid YAML entry is an error: it is not imported, and the error is
  logged. An entry is invalid when [CFG-CHECK-1](#cfg-check-1) refuses it, or when its
  name is used twice in the YAML ([CFG-YAML-2](#cfg-yaml-2)).
  - An imported entry of that name is kept, with its stored data, but
    not loaded: Home Assistant shows it in error, with the message, and
    its entities are `unavailable`. As after an unload ([END-1](#end-1)), its source
    entities are left as they are, no longer managed.
  - It is loaded at the next start where its YAML entry is valid: updated
    if its configuration changed ([ENT-INIT-4](#ent-init-4)), resumed as at a restart
    otherwise ([END-2](#end-2)).
  - An entry of the UI is not affected ([CFG-YAML-4](#cfg-yaml-4)).

### 3.3 Checks

- **CFG-CHECK-1**<a id="cfg-check-1"></a> When an entry is created, or its configuration changed
  by the options in the UI or in the YAML, the configuration is refused
  when:
  - an option is outside the type or the range its table gives ([§3.1](#31-configuration-parameters));
  - `name` is not unique, among the entries of the UI and of the YAML
    ([CFG-NAME-1](#cfg-name-1), [CFG-YAML-2](#cfg-yaml-2));
  - `temperature_sensor` or `outside_temperature_sensor` shows a unit
    that is not a temperature ([CFG-SENS-6](#cfg-sens-6));
  - `outside_forecast` is above 0 without a weather entity with an
    hourly forecast ([CFG-SENS-7](#cfg-sens-7));
  - a source entity is an AC entity ([CFG-MODE-2](#cfg-mode-2));
  - no mode has a source entity ([CFG-MODE-4](#cfg-mode-4));
  - a source entity shows its `hvac_modes`, and a source mode it serves
    is missing ([CFG-MODE-5](#cfg-mode-5));
  - an external sensor is set without `temperature_sensor`, or with an
    offset other than 0 for the same mode ([CFG-SENS-2](#cfg-sens-2));
  - the options of a source entity are not consistent, in the entry
    ([CFG-SENS-4](#cfg-sens-4)) or with another entry ([CFG-SENS-5](#cfg-sens-5));
  - `request_retry_timer` is lower than `request_confirmation_timer`
    ([CFG-TIMER-1](#cfg-timer-1));
  - `max_temp` is less than `min_gap` above `min_temp` ([CFG-LIM-1](#cfg-lim-1));
  - `humidity_sensor` shows a unit that is not `%` ([CFG-HUM-1](#cfg-hum-1));
  - `humidity_reference` names a mode without its own source entity
    ([CFG-HUM-2](#cfg-hum-2));
  - `max_humidity` is not above `min_humidity` ([CFG-HUM-3](#cfg-hum-3)).

  A refused configuration is not applied: the UI shows the error, and an
  invalid YAML entry is handled as in [CFG-YAML-5](#cfg-yaml-5). At a start with an
  unchanged configuration, nothing is refused ([CFG-MODE-5](#cfg-mode-5)).
- **CFG-CHECK-2**<a id="cfg-check-2"></a> Accepted, with no effect:
  - the offset and the external sensor of a mode without its own source
    entity: a mode not configured, a bi-source `heat_cool` ([CFG-SENS-3](#cfg-sens-3));
  - a mode of `sync_modes` without source entity ([CFG-FAN-1](#cfg-fan-1));
  - `bi_source_sync` while `heat_cool` is not bi-source ([CFG-FAN-2](#cfg-fan-2));
  - `rest_management`, `outside_gap`, `room_gap` and `rest_hysteresis`
    without `outside_temperature_sensor`, and the last three with
    `rest_management` off.
- **CFG-CHECK-3**<a id="cfg-check-3"></a> Accepted, then judged while running and reported, not
  refused, since it depends on what the source entities show:
  - a source entity that does not offer a source mode it serves, not
    known at the check ([CFG-MODE-5](#cfg-mode-5)): the source is `UNUSABLE`, with a
    warning and a Repairs issue ([ENT-HVAC-5](#ent-hvac-5));
  - a source entity never seen usable, such as a wrong entity id or a
    missing integration: the source stays `UNDISCOVERED`, reported by the
    monitoring ([MON-SRC-5](#mon-src-5));
  - a synchronized mode, or a phase source with `bi_source_sync`, whose
    source does not have a setting, and a bi-source `heat_cool` in
    `sync_modes`: warning and Repairs issue ([ENT-FAN-7](#ent-fan-7), [ENT-FAN-8](#ent-fan-8)).

## 4. Monitoring

- **MON-ROLE-1**<a id="mon-role-1"></a> The monitoring (`M`) is an actor of the config entry
  ([§1.1.2](#112-events-and-data), [EXEC-1](#exec-1)). It judges nothing itself:
  - each problem is judged by the actor that has what it needs: the
    source for its own problems, the AC entity for the others. The column
    "Judged by" of [§4.2](#42-sources-monitoring_sources) and [§4.3](#43-temperatures-monitoring_temperatures) gives it;
  - that actor tells the monitoring when the problem begins and when it
    ends ([MON-SEND-1](#mon-send-1));
  - the monitoring waits for the delay of the problem, reports it and
    shows it ([§4.4](#44-problem-lifecycle-logs-and-events)).

  Nothing the other actors do depends on it: it sends nothing to them,
  reads none of their data and makes none readable ([EVT-3](#evt-3)).

> **Note — Repairs issues:** the configuration problems found while
> running are Repairs issues, not monitoring problems
> ([ENT-HVAC-5](#ent-hvac-5), [ENT-FAN-7](#ent-fan-7), [ENT-FAN-8](#ent-fan-8)). They end with a change of the
> configuration or of the device, not with time. So they have no delay,
> and they do not turn a monitoring sensor on. A source that does not
> offer a mode it serves is also `UNUSABLE`, and can be reported as such
> ([MON-SRC-1](#mon-src-1)).

### 4.1 Monitoring sensors

The monitoring uses two binary sensors ([§2.1](#21-entities-created)), grouped by what the user
has to do when one turns on:

| Binary sensor | Device class | Groups | What to do |
|---|---|---|---|
| `binary_sensor.<name>_monitoring_sources` | problem | The source devices do not respond or do not obey: source unusable, source not discovered, source out of sync, setting not applied ([§4.2](#42-sources-monitoring_sources)). | Check the device: connection, integration, state. |
| `binary_sensor.<name>_monitoring_temperatures` | problem | The temperature readings are not consistent: gaps between the sensor and the sources, or between sources; sensor or outside sensor without valid value ([§4.3](#43-temperatures-monitoring_temperatures)). | Set the offsets, move or repair the sensor. |

- **MON-SENS-1**<a id="mon-sens-1"></a> A sensor is on while at least one of its problems is
  reported ([§4.4](#44-problem-lifecycle-logs-and-events)).
- **MON-SENS-2**<a id="mon-sens-2"></a> Attributes of both sensors:
  - `problems`: one entry per problem reported, with its `type` and what
    it is about: entity ids and values;
  - `max_gap`, on `monitoring_temperatures` only: the value of
    `monitoring_gap`.

  | `type` | Problem | Other keys |
  |---|---|---|
  | `source_unusable` | [MON-SRC-1](#mon-src-1) | `source` |
  | `source_not_discovered` | [MON-SRC-5](#mon-src-5) | `source` |
  | `source_out_of_sync` | [MON-SRC-3](#mon-src-3) | `source`, `requested` (the state asked) |
  | `setting_not_applied` | [MON-SRC-4](#mon-src-4) | `source`, `setting` (its attribute name), `sent`, `shown` |
  | `gap_sensor_source` | [MON-TEMP-1](#mon-temp-1) | `sensor`, `source`, `temperatures` (sensor, reading), `gap` |
  | `gap_sources` | [MON-TEMP-1](#mon-temp-1) | `sources`, `temperatures` (their readings), `gap` |
  | `sensor_without_value` | [MON-TEMP-4](#mon-temp-4), [MON-TEMP-6](#mon-temp-6) | `sensor` |

- **MON-SENS-3**<a id="mon-sens-3"></a> Each problem keeps its own delay before it is reported,
  given in [§4.2](#42-sources-monitoring_sources) and [§4.3](#43-temperatures-monitoring_temperatures).
- **MON-SENS-4**<a id="mon-sens-4"></a> While the entry is loaded, the two monitoring binary
  sensors are never `unavailable`, even when the AC entity is, or when
  its sources are not available: they report on them. When the entry
  unloads, Home Assistant makes them `unavailable`, like the AC entity
  ([END-1](#end-1)).

### 4.2 Sources (`monitoring_sources`)

| Problem | Judged by | Up (reported) | Down |
|---|---|---|---|
| Source unusable (per source, [MON-SRC-1](#mon-src-1)) | entity: state, phase | the AC entity waits for that source, `UNUSABLE` (`WAITING(m)`; in `ON(heat_cool)` bi-source: `WAITING_PHASE(p)`, the source of the current phase), for `monitoring_delay_timer` ([§3.1.5](#315-monitoring)) | the source is available again, or the AC entity no longer waits for it (another mode or phase, `OFF`, `NO_SOURCE`) |
| Source not discovered (per source, [MON-SRC-5](#mon-src-5)) | source: its state | the source is `UNDISCOVERED` for `monitoring_delay_timer` ([§3.1.5](#315-monitoring)), whatever the stored mode | the source is discovered ([SRC-STATE-8](#src-state-8)) |
| Source out of sync (per source, [MON-SRC-3](#mon-src-3)) | source: mode request confirmation ([SRC-REQ-9](#src-req-9)) | timeout of a mode request confirmation: the source entity does not show the state asked after `request_confirmation_timer` ([SRC-REQ-5](#src-req-5)) | the source entity shows the state asked; or the retries stop: new request, `SE=>S_unavailable` / `SE=>S_unknown` / `Sdsm=>Sx_served_mode_lost`, change of the source entity during the retry wait ([SRC-REQ-7](#src-req-7)) |
| Setting not applied (per source and setting, [MON-SRC-4](#mon-src-4)) | source: setting request management ([SRC-SET-9](#src-set-9)) | the source entity in `ON(m)` shows another setting (temperature target, target humidity, fan, swing) than the one sent, outside the settle time and the mode request confirmation, for `monitoring_delay_timer` ([§3.1.5](#315-monitoring), 900 s by default, 30 s at least) | the source entity shows the setting sent, or the source leaves `ACTIVE` ([SRC-SET-9](#src-set-9)) |

- **MON-SRC-1**<a id="mon-src-1"></a> Source unusable: reported after `monitoring_delay_timer`
  while the AC entity waits for an `UNUSABLE` source. The sources reported:
  - the source of the current mode, in `WAITING(m)` ([§1.3.2.5](#1325-waitingm-state));
  - in `ON(heat_cool)` bi-source, only the source of the current phase,
    in `WAITING_PHASE(p)`. The source of the other phase is not reported,
    even `UNUSABLE` ([MON-SRC-2](#mon-src-2));
  - in `WAITING(heat_cool)`, every `UNUSABLE` phase source, as for a
    mode, even if the mode management keeps a phase ([ENT-PHASE-6](#ent-phase-6)). An
    `UNUSABLE` source stopped for the season is then reported only while
    the other one is not available either.

  > **Why the delay:** it absorbs a source entity loaded after the
  > integration when Home Assistant starts, and short outages of a
  > device, such as Wi-Fi or cloud. The state is already shown meanwhile,
  > by `WAITING(m)` and `unavailable_modes`.
- **MON-SRC-2**<a id="mon-src-2"></a> Source unusable is reported only in `WAITING`. The
  monitoring only reports a source that is in the way, and that the
  AC entity does not already show. It reports nothing:
  - in `OFF`: the AC entity asks nothing of its sources, so a source
    `UNUSABLE` blocks nothing. It is only met when its mode is asked:
    the user request is refused, and the mode is listed in
    `unavailable_modes` ([ENT-HVAC-4](#ent-hvac-4));
  - in `NO_SOURCE`: no source is available, and the AC entity is
    `unavailable` ([ENT-NOSRC-2](#ent-nosrc-2)), which already says it. An AC entity with a
    single source entity is never in `WAITING`: when that source is
    `UNUSABLE`, the AC entity is `unavailable`, and nothing is reported;
  - for the sources of the other modes, or, in `ON(heat_cool)`
    bi-source, for the source of the other phase: it may be stopped for
    the season ([MON-SRC-1](#mon-src-1)).

  > **Why:** a device unplugged for the season, such as a radiator in
  > summer or an AC at the breaker in winter, is normal. Reported in
  > `OFF`, it would keep `monitoring_sources` on for months, and the
  > sensor would no longer mean anything.
- **MON-SRC-3**<a id="mon-src-3"></a> Source out of sync, judged by the source ([SRC-REQ-9](#src-req-9)):
  - reported at the first timeout of a mode request confirmation where the
    source entity does not show the state asked ([SRC-REQ-5](#src-req-5));
  - it stays reported during the retries, every `request_retry_timer`;
  - it ends on every exit of the confirmation or of the retry wait:
    - the source entity shows the state asked;
    - a new request: a new confirmation starts, and the problem is
      reported again at its timeout if needed;
    - `SE=>S_unavailable` / `SE=>S_unknown` / `Sdsm=>Sx_served_mode_lost`;
    - a change of the source entity during the retry wait, followed as a
      takeover.
- **MON-SRC-4**<a id="mon-src-4"></a> Setting not applied: the source entity shows another
  setting than the one sent to it ([§1.2.5](#125-setting-request-management)), and it is not a takeover. The
  settings are the temperature targets, the target humidity, fan and
  swing, compared as in [SRC-SET-4](#src-set-4).
  - It is reported after `monitoring_delay_timer`, 30 s at least
    ([CFG-TIMER-2](#cfg-timer-2)).
  - It ends when the source entity shows the setting sent, or when the
    source leaves `ACTIVE` ([SRC-SET-9](#src-set-9)).
- **MON-SRC-5**<a id="mon-src-5"></a> Source not discovered: a source that stays `UNDISCOVERED`
  ([§1.2.3.2](#1232-undiscovered-state)) for `monitoring_delay_timer` is reported, whatever the state
  of the AC entity, `OFF` and `NO_SOURCE` included, unlike [MON-SRC-2](#mon-src-2). It ends
  when the source is discovered.

  > **Why:** its source entity was never seen usable. It is more likely
  > a configuration error, such as a wrong entity id or an integration
  > missing or not loaded, than a device away for a while. The delay lets
  > a source entity loaded after the integration be discovered without a
  > report.

### 4.3 Temperatures (`monitoring_temperatures`)

| Problem | Judged by | Up (reported) | Down |
|---|---|---|---|
| Gap between the sensor and a source (per reading, [MON-TEMP-1](#mon-temp-1)) | entity ([MON-TEMP-5](#mon-temp-5)) | the temperature sensor and a source reading differ by more than `monitoring_gap`, for `monitoring_delay_timer` ([§3.1.5](#315-monitoring)) | the gap is back below `monitoring_gap` |
| Gap between two sources (per pair of readings, [MON-TEMP-1](#mon-temp-1)) | entity ([MON-TEMP-5](#mon-temp-5)) | two readings of different source entities differ by more than `monitoring_gap`, for `monitoring_delay_timer` | the gap is back below `monitoring_gap` |
| Sensor without valid value ([MON-TEMP-4](#mon-temp-4)) | entity ([MON-TEMP-5](#mon-temp-5)) | `temperature_sensor` is configured and has no valid value (`unavailable`, `unknown`, not a number) for `monitoring_delay_timer` | the sensor has a valid value again |
| Outside sensor without valid value ([MON-TEMP-6](#mon-temp-6)) | entity ([MON-TEMP-5](#mon-temp-5)) | `outside_temperature_sensor` is configured and has no valid value for `monitoring_delay_timer` | the sensor has a valid value again |

- **MON-TEMP-1**<a id="mon-temp-1"></a> Temperature gaps: the monitoring compares the temperature
  sensor (`temperature@T`) with each source reading, and the readings of
  two **different** source entities with each other. A gap is reported
  when it stays above `monitoring_gap` for `monitoring_delay_timer`, and
  ends when it is back below.

  > **Why:** a source that does not read the reference temperature keeps
  > the room away from the temperature target.
- **MON-TEMP-2**<a id="mon-temp-2"></a> Readings compared:
  - each source entity gives one reading: its current temperature
    (`temperature@S`) minus its offset ([CFG-SENS-1](#cfg-sens-1), [CFG-SENS-4](#cfg-sens-4)). A well set
    offset clears the problem;
  - a source `UNUSABLE`, or without current temperature, gives no
    reading.
- **MON-TEMP-3**<a id="mon-temp-3"></a> The readings of sources that are `OFF` are compared too.
- **MON-TEMP-4**<a id="mon-temp-4"></a> Sensor without valid value: reported when
  `temperature_sensor` ([§3.1.3](#313-temperature-readings)) has no valid value for
  `monitoring_delay_timer`. `temperature@T` is then `None`, after
  `T=>AC_temperature(None)` or already at `HA=>AC_start`. It ends as soon
  as the sensor has a valid value again.
  Meanwhile, the external sensors are not written ([ENT-EXT-5](#ent-ext-5)), and the
  reference temperature comes from the sources ([ENT-REF-2](#ent-ref-2)).
- **MON-TEMP-5**<a id="mon-temp-5"></a> The AC entity judges the temperature problems at the end of
  each of its steps ([MON-SEND-1](#mon-send-1)), from the data (`temperature@T`,
  `temperature@S`) read then. A value that does not change is compared
  from `HA=>AC_start`. A change is seen at the end of the step of the
  event that brings it: `T=>AC_temperature`, `S=>AC_temperature`, or a
  source that becomes available or `UNUSABLE`.
- **MON-TEMP-6**<a id="mon-temp-6"></a> Outside sensor without valid value: reported as
  [MON-TEMP-4](#mon-temp-4), for `outside_temperature_sensor`. Meanwhile, no source
  rests on it ([ENT-OUT-4](#ent-out-4)). The outside temperature is never compared with
  the readings ([MON-TEMP-1](#mon-temp-1)).

### 4.4 Problem lifecycle, logs and events

- **MON-SEND-1**<a id="mon-send-1"></a> Each source, and the AC entity, judges its problems when its
  queues are empty, at the end of each step ([EXEC-1](#exec-1)), as it sends to the
  sources ([ENT-SEND-3](#ent-send-3)). The column "Judged by" of [§4.2](#42-sources-monitoring_sources) and [§4.3](#43-temperatures-monitoring_temperatures)
  gives its problems.
  - It keeps the problems it has told the monitoring, and sends the
    difference: `X=>M_up(p)` for a problem that began, `X=>M_down(p)`
    for a problem that ended.
  - A problem that begins and ends within one step is not sent.
- **MON-SEND-2**<a id="mon-send-2"></a> `p` is the problem: its type and its subject, such as the
  source, the setting or the readings compared, with what the monitoring
  needs to log it and show it ([MON-SENS-2](#mon-sens-2), [MON-LIFE-3](#mon-life-3)). The monitoring
  reads no data.
- **MON-SEND-3**<a id="mon-send-3"></a> At start, no problem has been told the monitoring: a
  problem still there is sent at the end of the first step, and its delay
  starts from zero ([MON-LIFE-1](#mon-life-1), [END-2](#end-2)).

Events of the monitoring (described in [§1.1.2](#112-events-and-data)):

| Event | From → To | Meaning |
|---|---|---|
| `HA=>M_start`, `HA=>M_unload` | Home Assistant → monitoring | See [§1.1.2](#112-events-and-data). |
| `S=>M_up(p)`, `AC=>M_up(p)`, `S=>M_down(p)`, `AC=>M_down(p)` | source or AC entity → monitoring | See [§1.1.2](#112-events-and-data). Written `X=>M_up(p)`, `X=>M_down(p)` below. |

Timer of the monitoring:

| Event | Timer of | Meaning |
|---|---|---|
| `M_delay_timeout` | monitoring | End of the delay of the problem `p` ([§4.2](#42-sources-monitoring_sources), [§4.3](#43-temperatures-monitoring_temperatures), [MON-SENS-3](#mon-sens-3)), one timer per problem ([MON-LIFE-1](#mon-life-1)). |

One machine per problem `p`. A `X=>M_down(p)` for a problem the
monitoring does not have is ignored.

```mermaid
stateDiagram-v2
    direction LR
    state "Seen" as S
    state "Reported" as R
    [*] --> S : X=>M_up(p) / since ← now, start delay timer
    S --> [*] : X=>M_down(p) / cancel delay timer (forgotten)
    S --> R : M_delay_timeout / log a warning, event started
    R --> [*] : X=>M_down(p) / log at info level, event ended
```

- **MON-LIFE-1**<a id="mon-life-1"></a> A problem is reported once it lasted its delay ([§4.2](#42-sources-monitoring_sources),
  [§4.3](#43-temperatures-monitoring_temperatures)). A problem that goes away starts again from zero when it comes
  back, and after a restart.
- **MON-LIFE-2**<a id="mon-life-2"></a> When a problem is reported, a warning is logged, and an
  `adaptative_climate_problem` event is fired with `status: started`. When
  it ends, it is logged at info level, and the event is fired with
  `status: ended`.
- **MON-LIFE-3**<a id="mon-life-3"></a> Event data:
  - `entry_id`, `name` and `status`;
  - `entity_id`: the monitoring sensor of the problem;
  - `message`: as logged;
  - `problem`: as in the `problems` attribute.

  Automations can use it to send notifications.

## 5. Sequence examples (informative)

These sequences illustrate the execution model ([§1.1.3](#113-execution-model)), the functions
of a source ([§1.2](#12-source-behavior)) and those of the AC entity ([§1.3](#13-ac-entity-behavior)).

Notation:

- An arrow is an event. All events are asynchronous (open arrowhead,
  [§1.1.2](#112-events-and-data)). An arrow is drawn when its receiver handles the event; when it
  was sent earlier, the note of the sender says so ("sends …").
- An external event given to several functions of an actor is framed in
  grey: it is one event, with one number per function ([EXEC-1](#exec-1)). A
  function that does nothing with it is not drawn.
- Reading a data item is not an event: it is written in the note of the
  reader ("reads …").

### 5.1 Mode change by the user

**SEQ-1**<a id="seq-1"></a> A source `S` (an AC unit) is off; `cool` is already discovered. The AC entity
is `OFF`; its target T is 24, its memory for `cool`: fan `low`.

```mermaid
sequenceDiagram
    autonumber
    participant U as User
    participant AC as AC entity
    box Source S
        participant Sstm as Sstm<br/>state
        participant Smrc as Smrc<br/>confirmation
        participant Ssrm as Ssrm<br/>settings
    end
    participant SE as Source entity

    Note over Ssrm: HOLD (source OFF)
    U-)AC: U=>AC_set_mode(cool)
    Note over AC: OFF → ON(cool), reads action@S, AC.apply(cool)<br/>queues empty: sends AC=>S_request, then AC=>S_settings
    AC-)Sstm: AC=>S_request(cool)
    Note over Sstm: OFF → ON(cool)<br/>entry: the source entity shows off
    Sstm-)Ssrm: Sstm=>Ssrm_mode_changed(cool)
    Note over Ssrm: kept ← none<br/>HOLD → HOLD
    Sstm-)Smrc: Sstm=>Smrc_send(cool)
    Note over Smrc: IDLE → CONFIRMING(cool)
    Smrc-)SE: S=>SE_set_hvac_mode(cool)
    AC-)Ssrm: AC=>S_settings(temperature 24, fan low)
    Note over Ssrm: HOLD: keeps 24 / low, sends nothing
    rect rgba(127, 127, 127, 0.12)
        Note over Sstm,Smrc: one external event, given to each function (EXEC-1)
        SE-)Sstm: SE=>S_on(cool)
        Note over Sstm: already ON(cool): no transition
        SE-)Smrc: SE=>S_on(cool)
        Note over Smrc: CONFIRMING(cool) → IDLE<br/>sends Smrc=>Ssrm_confirmed(cool)
    end
    Smrc-)Ssrm: Smrc=>Ssrm_confirmed(cool)
    Note over Ssrm: HOLD → SETTLE, starts the settle timer<br/>sends what the source entity does not show
    Ssrm-)SE: S=>SE_set_temperature(24)
    Ssrm-)SE: S=>SE_set_fan_mode(low)
    SE-)Ssrm: SE=>S_attributes (24, low)
    Note over Ssrm: SETTLE: the kept values are shown, nothing
    Ssrm-)Ssrm: Ssrm_settle_timeout
    Note over Ssrm: SETTLE → ACTIVE<br/>nothing else shown: nothing to send again
```

- **Messages 3 and 4 before 6.** The source handles 2 to the end, its
  internal events included ([EXEC-1](#exec-1)), before 6, already in its queue
  ([EXEC-2](#exec-2)). If 6 came before 3, the new settings would be withdrawn.
- **Message 7.** `SE=>S_on(cool)` in `ON(cool)` has no transition.
- **Message 8.** The mode request confirmation is over: the setting
  request management takes over, with `SETTLE`.
- **Messages 12 and 13.** `SETTLE` lasts the whole settle timer
  ([SRC-SET-14](#src-set-14)), even when the source entity shows the settings sent.
- **Target humidity.** When the source declares `TARGET_HUMIDITY`, the
  target humidity takes the same path as T: in `AC=>S_settings`, then
  `S=>SE_set_humidity` ([ENT-HUM-10](#ent-hum-10)).

### 5.2 Takeover on the device

**SEQ-2**<a id="seq-2"></a> The source `S` runs `cool`, the AC entity is `ON(cool)`, no mode request
confirmation is running; `dry` is already discovered. Someone sets the AC
unit to `dry` with its remote.

```mermaid
sequenceDiagram
    autonumber
    participant AC as AC entity
    box Source S
        participant Sstm as Sstm<br/>state
        participant Smrc as Smrc<br/>confirmation
        participant Ssrm as Ssrm<br/>settings
    end
    participant SE as Source entity

    Note over Smrc: IDLE
    Note over Ssrm: ACTIVE, kept for cool: 24 / fan low
    Note over SE: remote: dry<br/>the device shows 22 / fan auto
    rect rgba(127, 127, 127, 0.12)
        Note over Sstm,Ssrm: one external event, given to each function (EXEC-1)
        SE-)Sstm: SE=>S_on(dry)
        Note over Sstm: [followed]: Smrc is IDLE<br/>ON(cool) → ON(dry), sends S=>AC_on(dry)
        SE-)Ssrm: SE=>S_on(dry)
        Note over Ssrm: a mode change is not judged here: nothing
    end
    Sstm-)Ssrm: Sstm=>Ssrm_takeover(dry)
    Note over Ssrm: kept ← shown (22 / auto), sends S=>AC_settings<br/>ACTIVE → ACTIVE
    Sstm-)AC: S=>AC_on(dry)
    Note over AC: served: ON(cool) → ON(dry), reads action@S<br/>AC.follow(S): no other source to turn off
    Ssrm-)AC: S=>AC_settings(temperature 22, fan auto)
    Note over AC: active source: adopts 22 / auto for dry<br/>queues empty: nothing to send (ENT-SEND-2)
    Note over SE: 3 s later, fan low
    SE-)Ssrm: SE=>S_attributes (fan low)
    Note over Ssrm: ACTIVE: takeover, keeps low
    Ssrm-)AC: S=>AC_settings(fan low)
    Note over AC: adopts fan low for dry
```

- **A mode change is judged by `Sstm`, a setting by `Ssrm`.** Only `Sstm`
  knows whether a change of mode is followed. `Ssrm` gets
  `SE=>S_on(dry)` (message 2) and does nothing with it; it changes on the
  event of `Sstm` (message 3).
- **Message 4 before 5.** The settings are reported on an internal event
  (message 3), handled after the external one in which `Sstm` sent
  `S=>AC_on` ([EXEC-1](#exec-1)); both come from the same sender ([EXEC-2](#exec-2)). The AC entity
  is in `ON(dry)` when it gets them.
- **No settle time** on a takeover ([SRC-SET-13](#src-set-13)): the values the device
  shows next are adopted (messages 6 and 7).

### 5.3 The device shows its own value during the settle time

**SEQ-3**<a id="seq-3"></a> Just after message 11 of [SEQ-1](#seq-1). The setting request management keeps
24 / `low` / swing `off`; on entry of `SETTLE`, it sent 24 and `low` (the
swing `off` was already shown). The device applies them and, in the same
change of state, puts back its own swing for `cool`.

```mermaid
sequenceDiagram
    autonumber
    participant AC as AC entity
    box Source S
        participant Smrc as Smrc<br/>confirmation
        participant Ssrm as Ssrm<br/>settings
    end
    participant SE as Source entity

    Note over Smrc: IDLE
    Note over Ssrm: SETTLE, kept: 24 / low / swing off<br/>sent: 24 / low
    Note over SE: the device applies 24 / low<br/>and puts back its own swing: vertical
    SE-)Ssrm: SE=>S_attributes (24, low, swing vertical)
    Note over Ssrm: SETTLE: swing vertical ignored<br/>other_shown ← true
    Ssrm-)Ssrm: Ssrm_settle_timeout
    Note over Ssrm: SETTLE → ACTIVE<br/>other_shown: Ssrm.send sends the kept swing off again
    Ssrm-)SE: S=>SE_set_swing_mode(off)
    Note over AC,SE: the AC entity shows off, the device goes back to off
```

- `SETTLE` ignores the own value of the device, then sends the kept value
  again ([SRC-SET-5](#src-set-5), [SRC-SET-6](#src-set-6)). One function judges the event: `Smrc`, in
  `IDLE`, does nothing with it.
- If the integration shows `vertical` again when it reads the device
  (less than 10 s later), the setting request management is still in
  `SETTLE`: ignored, then replaced at the end. After `settle_timer`, a
  change on the device is a takeover ([SRC-SET-11](#src-set-11)).

### 5.4 Discovery of a mode

**SEQ-4**<a id="seq-4"></a> The same AC unit is off. `dry` is not discovered yet: it never ran, no
capability is stored for it.
`dry` is not in `sync_modes`: its fan memory is empty. The AC entity is
`OFF`; its target T is 22. The device starts in `dry` with 25 and fan
`auto`.

```mermaid
sequenceDiagram
    autonumber
    participant U as User
    participant AC as AC entity
    box Source S
        participant Sdsm as Sdsm<br/>data
        participant Sstm as Sstm<br/>state
        participant Smrc as Smrc<br/>confirmation
        participant Ssrm as Ssrm<br/>settings
    end
    participant SE as Source entity

    Note over Ssrm: HOLD (source OFF)
    U-)AC: U=>AC_set_mode(dry)
    Note over AC: OFF → ON(dry), reads action@S, AC.apply(dry)<br/>mode not discovered: the mode only (ENT-CAP-5)
    AC-)Sstm: AC=>S_request(dry)
    Note over Sstm: OFF → ON(dry)
    Sstm-)Ssrm: Sstm=>Ssrm_mode_changed(dry)
    Note over Ssrm: HOLD → HOLD
    Sstm-)Smrc: Sstm=>Smrc_send(dry)
    Note over Smrc: IDLE → CONFIRMING(dry)
    Smrc-)SE: S=>SE_set_hvac_mode(dry)
    Note over SE: the device starts in dry<br/>it shows 25 / fan auto
    rect rgba(127, 127, 127, 0.12)
        Note over Sdsm,Smrc: one external event, given to each function (EXEC-1)
        SE-)Sdsm: SE=>S_on(dry)
        Note over Sdsm: first capabilities of dry: stored<br/>provisional ones not shown: held (SRC-DATA-13)<br/>sends S=>AC_capabilities
        SE-)Sstm: SE=>S_on(dry)
        Note over Sstm: already ON(dry): no transition
        SE-)Smrc: SE=>S_on(dry)
        Note over Smrc: CONFIRMING(dry) → IDLE<br/>sends Smrc=>Ssrm_confirmed(dry)
    end
    Smrc-)Ssrm: Smrc=>Ssrm_confirmed(dry)
    Note over Ssrm: HOLD → SETTLE, starts the settle timer<br/>nothing kept: nothing to send<br/>fan without kept value: sends S=>AC_settings
    Sdsm-)AC: S=>AC_capabilities
    Note over AC: reads capabilities@S, rebuilds its capabilities<br/>T brought back in line (22) through ACcam=>ACsem_capabilities_changed
    Ssrm-)AC: S=>AC_settings(fan auto)
    Note over AC: adopts fan auto for dry<br/>queues empty: sends T, not the fan adopted
    AC-)Ssrm: AC=>S_settings(temperature 22)
    Note over Ssrm: SETTLE: keeps 22, sends it
    Ssrm-)SE: S=>SE_set_temperature(22)
```

- **Message 10 before 11.** `S=>AC_capabilities` is sent by `Sdsm` on
  the external event (message 6), `S=>AC_settings` by `Ssrm` on the
  internal event (message 9), handled after ([EXEC-1](#exec-1)); both come from the
  same sender ([EXEC-2](#exec-2)). The AC entity knows the fan of `dry` when it gets
  its value ([ENT-FAN-4](#ent-fan-4)). The same holds for `low_high_seen`.
- **Message 12.** The target arrives once `SETTLE` has started: it is
  sent at once, under the protection of `SETTLE` ([SRC-SET-2](#src-set-2)). The fan
  adopted from the source is not sent back ([ENT-SEND-2](#ent-send-2)).
- The data storage management goes first ([EXEC-1](#exec-1)). It only matters when
  one `SE=>S_attributes` in `SETTLE` brings both a new capability and a
  fan/swing without kept value.

### 5.5 Bi-source `heat_cool`: a target change switches the phase

**SEQ-5**<a id="seq-5"></a> A radiator `R` (`heat_entity`) and an AC unit `C` (`cool_entity`), no
`heat_cool_entity`. The AC entity is `ON(heat_cool)`, its mode management in
`PHASE(heat)`: `R` runs, `C` is off. Targets 19 / 24, reference
temperature 22. The user sets 17 / 20. The functions of the sources are
not drawn.

```mermaid
sequenceDiagram
    autonumber
    participant U as User
    box AC entity
        participant ACmom as ACmom<br/>modes, phases
        participant ACsem as ACsem<br/>settings
        participant AC as AC<br/>sending (ENT-SEND)
    end
    participant R as Source R<br/>radiator (heat)
    participant C as Source C<br/>AC unit (cool)

    Note over ACmom: PHASE(heat), reference 22
    Note over ACsem: targets 19 / 24
    U-)ACsem: U=>AC_set_settings(low 17, high 20)
    Note over ACsem: keeps 17 / 20<br/>sends ACsem=>ACmom_targets_changed
    ACsem-)ACmom: ACsem=>ACmom_targets_changed
    Note over ACmom: reads the reference (22) and the targets (17 / 20)<br/>22 above the cool threshold 20 (phase_anticipation 0)<br/>PHASE(heat) → PHASE(cool), AC.apply(cool)
    Note over AC: queues empty: sends what changed<br/>C: cool and its settings, R: off
    AC-)C: AC=>S_request(cool)
    Note over C: OFF → ON(cool), CONFIRMING(cool)<br/>S=>SE_set_hvac_mode(cool) to the AC unit
    AC-)C: AC=>S_settings(temperature 20, fan low)
    Note over C: HOLD: kept, sent on entry of SETTLE
    AC-)R: AC=>S_request(off)
    Note over R: ON(heat) → OFF, settings withdrawn<br/>S=>SE_set_hvac_mode(off) to the radiator
```

- **Message 2: the settings, then the phase ([EXEC-1](#exec-1)).** The mode
  management does not react to `U=>AC_set_settings` itself: it waits for
  `ACsem=>ACmom_targets_changed`, sent once 17 / 20 are kept, and handled
  after the external event. It judges the phase on the new targets
  ([ENT-PHASE-2](#ent-phase-2)), with no order between functions.
- **Messages 3 to 5: the sending ([ENT-SEND-3](#ent-send-3))**, from the final state.
  `C` gets its request, then its settings; `R` only gets `off`: the
  target 17 expected from `R` before the phase switch is not sent. `R`
  and `C` are separate actors: only the order of the events of one sender
  to one actor counts ([EXEC-2](#exec-2)).

### 5.6 Restart, source entity already loaded

**SEQ-6**<a id="seq-6"></a> A source `S`, stored state `ON(cool)`, kept settings 24 / fan `low`
([SRC-SET-1](#src-set-1)). The AC entity has `cool` as stored mode; its memory for `cool`:
24, fan `low`. The AC unit still runs `cool` at 24, but its fan was set to
`auto` while Home Assistant was stopped. The start is a single stimulus
([EXEC-3](#exec-3)).

```mermaid
sequenceDiagram
    autonumber
    participant HA as Home Assistant
    participant AC as AC entity
    box Source S
        participant Sdsm as Sdsm<br/>data
        participant Sstm as Sstm<br/>state
        participant Ssrm as Ssrm<br/>settings
    end
    participant SE as Source entity

    Note over SE: shows cool, 24, fan auto
    HA-)AC: HA=>AC_start
    Note over AC: INIT
    rect rgba(127, 127, 127, 0.12)
        Note over Sdsm,Ssrm: one external event, given to each function (EXEC-1)
        HA-)Sdsm: HA=>S_start
        Note over Sdsm: restores the state ON(cool), hvac_modes, the kept settings<br/>reads the source entity (SRC-DATA-4): nothing new<br/>sends Sdsm=>Sstm_restored
        HA-)Ssrm: HA=>S_start
        Note over Ssrm: HOLD, starts the resync timer<br/>kept settings restored: 24 / low
    end
    Sdsm-)Sstm: Sdsm=>Sstm_restored
    Note over Sstm: discovered, source entity usable<br/>→ ON(cool), sends S=>AC_on(cool), Sstm=>Ssrm_restored(cool)<br/>entry: the source entity shows cool, nothing sent
    Sstm-)Ssrm: Sstm=>Ssrm_restored(cool)
    Note over Ssrm: HOLD → ACTIVE
    Sstm-)AC: S=>AC_on(cool)
    Note over AC: every source gave its state<br/>reads capabilities@S, targets brought back in line (ENT-INIT-1)<br/>INIT → ON(cool), reads action@S, AC.apply(cool)<br/>queues empty: sent(S) is empty, everything is sent
    AC-)Sstm: AC=>S_request(cool)
    Note over Sstm: already ON(cool): no effect (SRC-STATE-3)
    AC-)Ssrm: AC=>S_settings(temperature 24, fan low)
    Note over Ssrm: ACTIVE: keeps 24 / low<br/>sends what the source entity does not show
    Ssrm-)SE: S=>SE_set_fan_mode(low)
```

- **Message 1 before 6.** `HA=>AC_start` comes from Home Assistant,
  `S=>AC_on(cool)` from the source: [EXEC-2](#exec-2) does not order them. [EXEC-4](#exec-4)
  does: the AC entity starts before its sources, and is in `INIT` when their
  first states arrive.
- **Message 5.** The device is already in `cool`, in a stable state: no
  settle time ([SRC-SET-13](#src-set-13)). The setting request management goes straight
  to `ACTIVE`.
- **Message 7.** A request for the state the source is already in has no
  effect ([SRC-STATE-3](#src-state-3)): no confirmation, no `SETTLE`. The fan goes at
  once.
- **Message 4.** At start, the data storage management sends only
  `Sdsm=>Sstm_restored` ([SRC-DATA-4](#src-data-4)): the choice `first` reads the data,
  the source is discovered.

### 5.7 Restart, source entity loaded later

**SEQ-7**<a id="seq-7"></a> The same situation, but the integration of the AC unit loads after
Adaptative Climate. At start, the source is `UNUSABLE` and, as it is the
only one, the AC entity is `NO_SOURCE`. The setting request management is in
`HOLD`, with its kept settings restored ([SRC-SET-1](#src-set-1)). Then the source
entity appears.

```mermaid
sequenceDiagram
    autonumber
    participant AC as AC entity
    box Source S
        participant Sstm as Sstm<br/>state
        participant Ssrm as Ssrm<br/>settings
    end
    participant SE as Source entity

    Note over AC: NO_SOURCE, stored mode cool<br/>memory for cool: 24 / fan low
    Note over Sstm: UNUSABLE, stored state ON(cool)
    Note over Ssrm: HOLD, kept settings restored: 24 / low
    Note over SE: the device appears<br/>it shows cool, 24, fan auto
    SE-)Sstm: SE=>S_on(cool)
    Note over Sstm: UNUSABLE → ON(cool), sends S=>AC_usable, Sstm=>Ssrm_back(cool)<br/>entry: the source entity already shows cool
    Sstm-)Ssrm: Sstm=>Ssrm_back(cool)
    Note over Ssrm: HOLD → SETTLE, starts the settle timer<br/>sends what the source entity does not show<br/>every setting has a kept value: nothing to report
    Ssrm-)SE: S=>SE_set_fan_mode(low)
    Sstm-)AC: S=>AC_usable
    Note over AC: NO_SOURCE → ON(cool), reads action@S, AC.apply(cool)<br/>queues empty: sends its memory, 24 / low
    AC-)Sstm: AC=>S_request(cool)
    Note over Sstm: already ON(cool): no effect (SRC-STATE-3)
    AC-)Ssrm: AC=>S_settings(temperature 24, fan low)
    Note over Ssrm: SETTLE: keeps 24 / low, the same<br/>sends low again if the source entity does not show it yet
    Note over AC,SE: the AC entity and the device are in low
```

- **Home Assistant wins on the return** ([SRC-STATE-10](#src-state-10)). The setting
  request management finds its kept settings, sends `low` on entry of
  `SETTLE` (message 3), and reports nothing, since every setting has a
  kept value.
- **Message 6.** The settings of the AC entity are the same: `low` may go a
  second time if the device does not show it yet, without effect.
- **Why the kept settings are saved** ([SRC-SET-1](#src-set-1)). Without them, the
  setting request management would take the fan of the device for a
  setting the AC entity never sent ([SRC-SET-12](#src-set-12)) and report it, while the AC entity sends its own in
  the same stimulus: each one would take the value of the other.

### 5.8 One update changes a capability and a target

**SEQ-8**<a id="seq-8"></a> The AC unit runs `cool`, the AC entity is `ON(cool)`; its target T is 27.
The range of the AC unit in `cool` is 16–30. The device switches to a profile that limits its range to 26 and
lowers its temperature target to 25: a single change of state of the source entity
brings both. No offset.

```mermaid
sequenceDiagram
    autonumber
    participant AC as AC entity
    box Source S
        participant Sdsm as Sdsm<br/>data
        participant Ssrm as Ssrm<br/>settings
    end
    participant SE as Source entity

    Note over AC: ON(cool), T 27
    Note over Ssrm: ACTIVE, kept: 27
    Note over SE: profile of the device<br/>max_temp 30 → 26, target 27 → 25
    rect rgba(127, 127, 127, 0.12)
        Note over Sdsm,Ssrm: one external event, given to each function (EXEC-1)
        SE-)Sdsm: SE=>S_attributes (max_temp 26, temperature 25)
        Note over Sdsm: max_temp of cool: 26, stored<br/>sends S=>AC_capabilities
        SE-)Ssrm: SE=>S_attributes (max_temp 26, temperature 25)
        Note over Ssrm: ACTIVE: the target changed, takeover<br/>keeps 25, sends S=>AC_settings
    end
    Sdsm-)AC: S=>AC_capabilities
    Note over AC: reads capabilities@S, range of cool: 16–26<br/>ENT-TGT-4: T 27 → 26, expected, not sent yet
    Ssrm-)AC: S=>AC_settings(temperature 25)
    Note over AC: active source: adopts T 25 (ENT-TGT-9)<br/>queues empty: 25 comes from the source, nothing to send
    Note over AC,SE: 25 everywhere
```

- **The AC entity decides once it has seen both** ([ENT-SEND-3](#ent-send-3)). The target
  brought back in line (26) is replaced by the takeover (25) before the
  queues are empty; 25 comes from the source, so nothing is sent
  ([ENT-SEND-2](#ent-send-2)). The last information wins ([ENT-TGT-4](#ent-tgt-4)).
- **If the AC entity sent at once**, it would send 26 at message 3, before
  seeing the takeover at 25 (message 4), and the source would apply 26
  after reporting 25: each one would end with the value of the other,
  and nothing would detect it.

### 5.9 Mono-source `heat`: rest, then the device turned back on

**SEQ-9**<a id="seq-9"></a> A radiator `R` (`heat_entity`) and an outside temperature sensor `O`. The
AC entity is `ON(heat)`, its mode management in `RUN`. Target 20,
`room_gap` 1.5, `outside_gap` 3, `rest_hysteresis` 0.5 (example of
[§1.3.3.2.1](#13321-concepts)). Reference temperature 22, outside 22. The functions of
the source are not drawn, nor the settings it reports on the takeover
([SEQ-2](#seq-2)).

```mermaid
sequenceDiagram
    autonumber
    participant O as O<br/>outside sensor
    box AC entity
        participant ACstm as ACstm<br/>states
        participant ACmom as ACmom<br/>modes
        participant AC as AC<br/>sending (ENT-SEND)
    end
    participant R as Source R<br/>radiator (heat)
    participant SE as Radiator entity

    Note over ACmom: ON(heat): RUN, reference 22, outside 22
    O-)ACmom: O=>AC_temperature(23.5)
    Note over ACmom: outside 23.5 in the rest zone (23 and above)<br/>reference 22 in the room zone (21.5 and above)<br/>RUN → REST, AC.rest: R is to be turned off
    Note over AC: the event is handled: sends it to R
    AC-)R: AC=>S_request(off)
    Note over R: ON(heat) → OFF, settings withdrawn<br/>S=>SE_set_hvac_mode(off) to the radiator<br/>no S=>AC_off: the AC entity asked for it
    Note over SE: 10 min later, remote: heat
    SE-)R: SE=>S_on(heat)
    Note over R: [followed]: OFF → ON(heat)<br/>sends S=>AC_on(heat)
    R-)ACstm: S=>AC_on(heat)
    Note over ACstm: served, from the active source: takeover<br/>leaves ON(heat) and enters it again, AC.follow(R)<br/>sends ACstm=>ACmom_left, ACstm=>ACmom_entered(takeover)
    ACstm-)ACmom: ACstm=>ACmom_left
    Note over ACmom: the algorithm stops
    ACstm-)ACmom: ACstm=>ACmom_entered(takeover)
    Note over ACmom: entry: a takeover, and rest is true<br/>FORCED, AC.run: R is to run heat<br/>forced ← true, save
    Note over AC: the events are handled<br/>R already runs heat: nothing to send
```

- **Message 1: one check of both zones.** The outside and the room are
  judged together (guard **rest**, [§1.3.3.2.2](#13322-algorithm)).
- **Messages 1 and 2: decide, then send.** `AC.rest` is a decision of
  the mode management, not a message. The AC entity sends it to `R` once it
  has handled the event (message 2, [ENT-SEND-3](#ent-send-3)).
- **Message 2: no echo.** The source does not report a change asked by
  the AC entity (`S=>AC_off`, [§1.1.2](#112-events-and-data)). The AC entity stays `ON(heat)`. It
  shows `hvac_action` `idle` and `outside_rest` `true` ([ENT-TYPE-6](#ent-type-6),
  [ENT-MONO-2](#ent-mono-2)).
- **Messages 4 to 6: a takeover in the same mode.** `ON(heat)` is left
  and entered again ([ENT-STATE-5](#ent-state-5)), so the algorithm starts again from its
  entry. There, **rest** is still true, but the entry is a takeover:
  `FORCED` ([ENT-MONO-4](#ent-mono-4)). Otherwise the radiator would be turned
  off again at once. The forcing ends when the outside or the room leaves
  its zone by `rest_hysteresis` ([ENT-MONO-3](#ent-mono-3)).

## 6. Retired rules (informative)

| Rule | Replaced by | Date |
|---|---|---|
| **ENT-RANGE-6**<a id="ent-range-6"></a> | The Why and the example of [ENT-RANGE-5](#ent-range-5) | 2026-12-11 |
