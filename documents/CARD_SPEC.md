# Adaptative Climate card — Specification

Status: **agreed** (2026-12-12, after 1 review)

This spec follows the [spec standard](SPEC_STANDARD.md).

## Table of contents

- [0. Terms](#0-terms)
- [1. General](#1-general)
- [2. Layout and look](#2-layout-and-look)
- [3. Phase](#3-phase)
- [4. Device line](#4-device-line)
- [5. Features](#5-features)
  - [5.1 Mode bar](#51-mode-bar)
  - [5.2 Lists](#52-lists)
  - [5.3 Target humidity](#53-target-humidity)
- [6. Monitoring](#6-monitoring)
- [7. Missing data](#7-missing-data)
- [8. Configuration](#8-configuration)
- [9. Languages](#9-languages)
- [10. Features in Home Assistant cards](#10-features-in-home-assistant-cards)

## 0. Terms

The words of the integration have the meaning of its
[glossary](SPEC.md#0-glossary). These terms are the card's own.

| Term | Meaning |
|---|---|
| **Card** | This dashboard card. It shows one [AC entity](SPEC.md#0-glossary). |
| **Thermostat card** | The thermostat card of Home Assistant. The card is built on it. |
| **Header** | The top of the card: title, monitoring indicators, ⋮ button. |
| **Feature** | A row under the dial, chosen and ordered in the configuration ([§8](#8-configuration)): the device line, the mode bar, a list or the target humidity. |
| **Automatic height** | The height of the card when the dashboard does not set it: outside a section of a sections view, or in a section with its rows on automatic. The card then takes the height of its content. |
| **Room in height** | The card has room in height when the height the dashboard gives it holds the dial at its size and each list on its own row ([CARD-LOOK-4](#card-look-4)). |
| **Dial** | The round control of the card: the arc, its handles, and the numbers in its center. |
| **Handle** | A point of the dial the user drags to set a target. With two targets, the **low handle** sets low and the **high handle** sets high. |
| **Monitoring sensors** | The two [monitoring sensors](SPEC.md#41-monitoring-sensors) of the entry of the AC entity. |

## 1. General

The integration provides the card ([ENT-CARD-1](SPEC.md#ent-card-1)).

- **CARD-GEN-1**<a id="card-gen-1"></a> The card shows an AC entity only.
  Another entity gives an error message in the card.
- **CARD-GEN-2**<a id="card-gen-2"></a> When the AC entity does not exist, the
  card says so.
- **CARD-GEN-3**<a id="card-gen-3"></a> The card needs Home Assistant 2026.6
  or later ([ENT-HA-3](SPEC.md#ent-ha-3)).
- **CARD-GEN-4**<a id="card-gen-4"></a> The card bases what it shows and
  how it reacts on the state of the AC entity, of its monitoring sensors and
  of its source entities. It does not duplicate the logic of the integration.

  > **Why:** the AC entity is the model, the card the view and the controller.
  > The card stays valid when the integration changes.

- **CARD-GEN-5**<a id="card-gen-5"></a> Each user action calls a standard
  service of the AC entity: `climate.set_hvac_mode`,
  `climate.set_temperature`, `climate.set_humidity`, `climate.set_preset_mode`,
  `climate.set_fan_mode`, `climate.set_swing_mode` or
  `climate.set_swing_horizontal_mode`.

## 2. Layout and look

A mono-source `heat`, with a radiator, and all the features, in the order
the editor proposes them ([CARD-CONF-4](#card-conf-4)). Lowercase is a mode not
selected, capitals the selected one. `*` is the icon of the current mode,
`◇` the icon of a list, `⌂` the room temperature, `☁` the outside
temperature. The radiator has a humidity sensor and a humidity target, the
AC entity an outside temperature sensor.

```text
┌────────────────────────────────────────────┐
│ (✓) (✓)          Living room             ⋮ │  ① header
├────────────────────────────────────────────┤
│                 ╭─────────╮                │
│            ╭────╯ ☁ 12 °C ╰────╮           │
│            │      Heating      │           │
│            │      21.5 °C      │           │  ② dial
│            │⌂ 20.3 °C · 💧 45 %│           │
│            ╰──╮  (−)    (+)  ╭─╯           │
│               ╰──────────○───╯             │
├────────────────────────────────────────────┤
│          * Radiator living room            │  ③ features: ac-device
│  off │ HEAT │ cool │ h/c │ auto │ dry      │     ac-hvac-modes
│  ◇ Eco                                  ▾  │     ac-preset-modes
│  ◇ Auto           ▾ │  ◇ Off            ▾  │     ac-fan-modes, ac-swing-modes
│  ◇ Off            ▾ │  💧 ━━ 50 % ━○───    │     ac-swing-horizontal-modes, ac-target-humidity
└────────────────────────────────────────────┘
```

- **CARD-LOOK-1**<a id="card-look-1"></a> From top to bottom, the card shows
  the header, the dial, then the features in the order of the configuration.
- **CARD-LOOK-2**<a id="card-look-2"></a> The device line keeps its height
  when it is empty. Another feature with nothing to show takes no space.

  > **Why:** the dial does not jump when a device starts or stops.

- **CARD-LOOK-3**<a id="card-look-3"></a> The card uses the colors, fonts
  and icons of the Home Assistant theme, light and dark. A mode has the
  color and the icon Home Assistant gives it.
- **CARD-LOOK-4**<a id="card-look-4"></a> List features in `dropdown` style,
  and the target humidity in any style ([§5.3](#53-target-humidity)), that follow each
  other form a **group**. "List" in [CARD-LOOK-5](#card-look-5) to
  [CARD-LOOK-7](#card-look-7) means any feature of a group.
- **CARD-LOOK-5**<a id="card-look-5"></a> When the card has room in height,
  each list of a group takes a full row.
- **CARD-LOOK-6**<a id="card-look-6"></a> When it has not, or when its height
  is automatic, a group is packed two per row:

  | Lists in the group | Rows |
  |---|---|
  | 1 | one row with 1 list |
  | 2 | one row with 2 lists |
  | 3 | a row with 1 list, then a row with 2 lists |
  | 4 | two rows with 2 lists each |
  | 5 | a row with 1 list, then two rows with 2 lists each |

  > **Why:** the dial keeps its size in a small card.

- **CARD-LOOK-7**<a id="card-look-7"></a> When the card is too narrow for two
  lists side by side, each list takes a full row, whatever the height.
- **CARD-LOOK-8**<a id="card-look-8"></a> The card can be styled with
  [UIX](https://github.com/Lint-Free-Technology/uix), as the cards of Home
  Assistant: the `uix` key of its configuration applies to it, in a
  dashboard and inside another card. The editor keeps that key.

  > **Why:** UIX, the successor of card-mod, is the usual way to style a
  > dashboard.

- **CARD-LOOK-9**<a id="card-look-9"></a> The card works inside
  [Expander Card](https://github.com/MelleD/lovelace-expander-card), as the
  cards of Home Assistant. When the expander opens, the card shows the
  current state, at its size.

  > **Why:** Expander Card is the usual way to fold part of a dashboard.

- **CARD-DIAL-1**<a id="card-dial-1"></a> The header and the dial look and
  work as on the thermostat card:
  - the title;
  - the dial;
  - the ⋮ button, which opens the details of the AC entity.

  This spec only says what differs.

  > **Why:** users already know them.

- **CARD-DIAL-2**<a id="card-dial-2"></a> In a mode without a target, for
  example `fan_only`, the state in the center of the dial is smaller than
  on the thermostat card, centered, and stays inside the circle.

  > **Why:** on the thermostat card, a long state ("Fan only" in French:
  > "Ventilation uniquement") fills the dial.

- **CARD-DIAL-3**<a id="card-dial-3"></a> When the AC entity has a current
  humidity ([ENT-HUM-4](SPEC.md#ent-hum-4)), the dial shows it on its
  secondary line, after what that line shows: a drop icon and the value in
  %. It adds no line: the lines of the center keep their place, as on the
  thermostat card.
- **CARD-DIAL-4**<a id="card-dial-4"></a> With `show_current_as_primary`
  and two targets, the dial does not show the current humidity.

  > **Why:** the secondary line then shows the two targets, and has no room
  > left. The current humidity stays in the details of the AC entity (⋮).

- **CARD-DIAL-5**<a id="card-dial-5"></a> When the AC entity has an outside
  temperature (`outside_temperature`, [ENT-OUT-1](SPEC.md#ent-out-1)) and
  `show_outside_temperature` is on, the dial shows it on a line of its own,
  just above the state: a cloud icon (`mdi:weather-cloudy`) and the value.
  - The state, the target and the secondary line keep their place.
  - On a small dial, where the thermostat card makes its target smaller,
    the line is smaller too.

  > **Why:** the outside temperature explains why a device rests
  > ([ENT-MONO-2](SPEC.md#ent-mono-2), [ENT-PHASE-8](SPEC.md#ent-phase-8)): on the dial, the user compares it
  > with the room temperature at a glance. The secondary line has no room
  > left for it, and the +/− buttons are under it.

- **CARD-DIAL-6**<a id="card-dial-6"></a> The secondary line and the
  outside line stay whole: when one does not fit inside the ring, its text
  and its icons get smaller.

  > **Why:** with the current humidity, or long values (100 %, -12.5 °C), a
  > line can be longer than the room the ring leaves.

## 3. Phase

This section applies when the AC entity runs a
[bi-source](SPEC.md#0-glossary) `heat_cool`. The current phase is the
[`phase` attribute](SPEC.md#22-attributes-of-the-ac-entity).

The dial in phase `cool`. `●` is an inverted handle: its center in its
color, its ring white. `○` is a handle as on the thermostat card: its ring in
its color, its center white.

```text
                 ╭─────────────●─╮       ● high handle: inverted, cool color
            ╭────╯   Cooling     ╰────╮
            │    19 °C  ·  24 °C      │
            │   ⌂ 25.1 °C             │
            ╰──╮  (−)    (+)       ╭──╯
               ╰──○────────────────╯     ○ low handle: as on the thermostat card
```

- **CARD-PHASE-1**<a id="card-phase-1"></a> The handle of the current phase
  is inverted: its center has the color of the phase, its ring is white. It is
  the low handle for `heat`, the high handle for `cool`.

  > **Why:** the two targets drive two devices. The user sees at a glance
  > which one runs.

- **CARD-PHASE-2**<a id="card-phase-2"></a> The handle of the other phase
  looks as on the thermostat card.
- **CARD-PHASE-3**<a id="card-phase-3"></a> When `phase` is `None`, no handle
  is inverted.
- **CARD-PHASE-4**<a id="card-phase-4"></a> At rest, when `outside_rest` is
  `true` ([ENT-PHASE-8](SPEC.md#ent-phase-8)), no handle is inverted.

  > **Why:** no device runs.

The phase changes nothing else: the user sets both targets as on the
thermostat card. The integration decides what to do with them.

## 4. Device line

The device line is the feature `ac-device`. It names the device that runs. A device is named by the name
of its source entity.

`*` is the icon of the current mode, `§` the status icon.

```text
normal       │          * Radiator living room            │
unavailable  │          * Radiator living room §          │  name and § in error color, § = sync alert
off          │          * No active device                │  no active source
foreign      │          * Radiator living room §          │  § in warning color, § = remote control
                                               └─ tooltip: "Air conditioner runs dry · not managed"
rest         │          * Radiator living room §          │  § in secondary color, § = at rest
                                               └─ tooltip: "Radiator living room at rest · outside 24 °C"
```

- **CARD-DEV-1**<a id="card-dev-1"></a> The device line shows the icon of
  the current mode, then the name of the device of the
  [active source](SPEC.md#0-glossary) (`active_entity_id`).
- **CARD-DEV-2**<a id="card-dev-2"></a> The device line stays on one line. A
  name too long for it ends with an ellipsis.
- **CARD-DEV-3**<a id="card-dev-3"></a> The line ends with a status icon
  when one of the reasons below holds. The status icon takes the color of the
  reason. The name takes it only when the active source is `unavailable`.
  The mode icon keeps the color of the mode.

  | Reason | Status icon | Color |
  |---|---|---|
  | The source entity of the active source is `unavailable`. | sync alert (`mdi:sync-alert`), as for the sources in the monitoring ([CARD-MON-3](#card-mon-3)) | error (`--error-color`, red) |
  | A device runs a [foreign](SPEC.md#0-glossary) mode (`foreign_modes`). | remote control (`mdi:remote`) | warning (`--warning-color`, amber) |
  | The active source rests because of the outside temperature (`outside_rest`, [ENT-MONO-2](SPEC.md#ent-mono-2), [ENT-PHASE-8](SPEC.md#ent-phase-8)). | pause (`mdi:pause-circle-outline`) | secondary text (`--secondary-text-color`, grey) |

  > **Why:** red when the current mode cannot run, amber when a device runs
  > outside the integration, grey when nothing is wrong ([ENT-STATE-5](SPEC.md#ent-state-5)).
  > Red matches the monitoring indicators ([§6](#6-monitoring)). A foreign
  > mode runs on another device than the one named: its name in amber would
  > blame the wrong device. The tooltip names the right one
  > ([CARD-DEV-5](#card-dev-5)).

- **CARD-DEV-4**<a id="card-dev-4"></a> When several reasons hold, the line
  shows the first one of the table.
- **CARD-DEV-5**<a id="card-dev-5"></a> The tooltip of the status icon gives
  each reason on its own line:
  - "<device> unavailable";
  - "<device> runs <mode> · not managed";
  - "<device> at rest · outside <temperature>", with `outside_temperature`.
- **CARD-DEV-6**<a id="card-dev-6"></a> Pressing the status icon shows the
  same text.

  > **Why:** a touch screen has no tooltip.

- **CARD-DEV-7**<a id="card-dev-7"></a> Without an active source, when
  `active_entity_id` is `None`, the line shows the icon of the current
  mode, then "No active device", then the status icon when there is a reason
  for it.

  > **Why:** an empty line looks broken, above all in a tile. "Off" would
  > repeat the state, shown by the dial or the tile. "Active" is meant as
  > for the integration: a device may run a [foreign](SPEC.md#0-glossary)
  > mode, which the status icon tells.

## 5. Features

The features of the card replace those of the thermostat card. The device
line is in [§4](#4-device-line).

### 5.1 Mode bar

The mode bar is the feature `ac-hvac-modes`.

Capitals: the current mode. `( )`: a mode in `unavailable_modes`. `░`: a
pale fill, at rest.

```text
┌──────┬──────┬──────┬──────┬──────┬──────┐
│ off  │ HEAT │ cool │ h/c  │(auto)│ dry  │
└──────┴──────┴──────┴──────┴──────┴──────┘
          └─ tooltip: "Heat · Radiator living room"

at rest
┌──────┬──────┬──────┬──────┬──────┬──────┐
│ off  │░HEAT░│ cool │ h/c  │(auto)│ dry  │
└──────┴──────┴──────┴──────┴──────┴──────┘
          └─ tooltip: "Heat · Radiator living room · at rest · press to run"
```

- **CARD-MODE-1**<a id="card-mode-1"></a> The mode bar has one button per
  mode, with the icon of the mode. Pressing a button sets that mode.
- **CARD-MODE-2**<a id="card-mode-2"></a> The modes are those of the
  `hvac_modes` option of the feature, in its order. Without it, they are
  those of the `hvac_modes` attribute, in its order. A mode the AC entity
  does not list is not shown.
- **CARD-MODE-3**<a id="card-mode-3"></a> The button of the current mode is
  filled with the color of the mode.
- **CARD-MODE-4**<a id="card-mode-4"></a> The button of a mode in
  `unavailable_modes` is greyed out. Pressing it does not ask for the mode: a
  bubble says that the device of the mode is not available.

  > **Why:** the AC entity tells that it would refuse the mode
  > ([ENT-STATE-4](SPEC.md#ent-state-4)). The bubble says why, where a
  > refused request would only leave an error in the logs.

- **CARD-MODE-5**<a id="card-mode-5"></a> The tooltip of a mode button gives
  the mode and its device (`mode_entity_ids`). For a bi-source `heat_cool`,
  it gives both phase devices.
- **CARD-MODE-6**<a id="card-mode-6"></a> Pressing the button of the current
  mode does nothing, except at rest, when `outside_rest` is `true`: it asks
  for the mode again, which forces the device to run
  ([ENT-MONO-3](SPEC.md#ent-mono-3), [ENT-PHASE-9](SPEC.md#ent-phase-9)).

  > **Why:** the cards of Home Assistant send nothing for the current
  > mode. The mode bar is the way to force from a dashboard, in the card and
  > in a tile ([CARD-HAF-4](#card-haf-4)).

- **CARD-MODE-7**<a id="card-mode-7"></a> At rest, the tooltip of the
  current mode adds "at rest · press to run".
- **CARD-MODE-8**<a id="card-mode-8"></a> At rest, the button of the current
  mode has a pale fill of the color of the mode, and its icon keeps that
  color.

  > **Why:** the mode stays selected, but its device does not run. A pale
  > fill is how the mode bar of Home Assistant shows what is not active: its
  > background is the color at low opacity.

### 5.2 Lists

The lists are the features `ac-preset-modes`, `ac-fan-modes`,
`ac-swing-modes` and `ac-swing-horizontal-modes`.

In `dropdown` style, a closed list, then an open one. `◇` is the icon of the
list:

```text
┌──────────────────────┐     ┌──────────────────────┐
│  ◇ Auto            ▾ │     │  ◇ Auto            ▴ │
└──────────────────────┘     ├──────────────────────┤
                             │  ✓ Auto              │
                             │    Low               │
                             │    Medium            │
                             │    High              │
                             └──────────────────────┘
```

In `icons` style:

```text
┌──────┬──────┬──────┬──────┐
│ AUTO │ low  │ med. │ high │
└──────┴──────┴──────┴──────┘
```

- **CARD-LIST-1**<a id="card-list-1"></a> A list shows when the AC entity
  declares its setting ([ENT-FAN-2](SPEC.md#ent-fan-2)). It is
  greyed out when the current mode offers no option for it.

  > **Why:** the AC entity keeps the setting in every mode once discovered. The
  > card keeps the same size from one mode to another.

- **CARD-LIST-2**<a id="card-list-2"></a> In `dropdown` style, a closed list
  shows the icon of the list and the current value. Its name is in its
  tooltip.
- **CARD-LIST-3**<a id="card-list-3"></a> In `dropdown` style, pressing a list
  opens its options, in the order of the AC entity, the current one checked.
  Choosing an option sets it.
- **CARD-LIST-4**<a id="card-list-4"></a> In `icons` style, a list is a bar
  with one button per option, in the order of the AC entity. The button of
  the current value is filled. Pressing a button sets that option.
- **CARD-LIST-5**<a id="card-list-5"></a> A greyed list
  ([CARD-LIST-1](#card-list-1)) is faded, as a mode not available
  ([CARD-MODE-4](#card-mode-4)). It shows:
  - the "off" icon of the list when it has one, else its icon: `fan-off`
    for the fan, `arrow-oscillating-off` for the swings;
  - "—" as value, and no arrow: it does not open;
  - in its tooltip, that the current mode does not offer it.
- **CARD-LIST-6**<a id="card-list-6"></a> The icon of a value is the one Home
  Assistant gives to that value for a climate entity. The match ignores the
  case, and knows common synonyms, such as "quiet", "turbo" or "max", and
  numbers, such as "1" or "level 2".
- **CARD-LIST-7**<a id="card-list-7"></a> A value without an icon shows its
  label only. In `icons` style, when a value has no icon, the whole bar
  shows the labels.

  > **Why:** devices name their values their own way. A bar of identical
  > icons cannot be read.

### 5.3 Target humidity

The feature `ac-target-humidity`, in `slider` style, then in `buttons`
style:

```text
┌────────────────────────────────────────────┐
│  💧 ━━━━━━━━━━━━━ 50 % ━━━━○────────────   │
└────────────────────────────────────────────┘
┌────────────────────────────────────────────┐
│  💧              (−)   50 %   (+)          │
└────────────────────────────────────────────┘
```

- **CARD-HUM-1**<a id="card-hum-1"></a> The feature shows when the AC entity
  declares `TARGET_HUMIDITY` ([ENT-HUM-5](SPEC.md#ent-hum-5)). It sets the
  target humidity within the range and on the humidity step of the AC entity
  ([ENT-HUM-6](SPEC.md#ent-hum-6), [ENT-HUM-7](SPEC.md#ent-hum-7)).
- **CARD-HUM-2**<a id="card-hum-2"></a> It looks and works as the feature
  `target-humidity` of Home Assistant, in the same two styles, without a
  text label: the drop icon names it.

  > **Why:** it fits in half a row ([CARD-LOOK-6](#card-look-6)).

- **CARD-HUM-4**<a id="card-hum-4"></a> In `slider` style, two things
  differ from Home Assistant:
  - the value shows in the middle of the bar;
  - the filled part has the color of the current mode, softened.

  > **Why:** without a label, the value says what the slider sets. The full
  > color of the mode is too strong next to the dial.

- **CARD-HUM-3**<a id="card-hum-3"></a> It is never greyed out by the mode,
  `off` included.

  > **Why:** the AC entity keeps one target humidity for all its modes
  > ([ENT-HUM-14](SPEC.md#ent-hum-14)).

## 6. Monitoring

The header shows the [monitoring sensors](#0-terms) on its left. `✓` is an
indicator in green, `!` and `T` in red, `●` the dot of `compact`.

```text
always       │ (✓) (✓)          Living room            ⋮ │  no problem
             │ (!) (✓)          Living room            ⋮ │  the devices have a problem
compact      │ ●                Living room            ⋮ │  green, or red with a problem
errors       │ (T)              Living room            ⋮ │  only the temperatures have a problem
hidden       │                  Living room            ⋮ │
```

- **CARD-MON-1**<a id="card-mon-1"></a> The `monitoring` option sets what
  the header shows:

  | Value | Shows |
  |---|---|
  | `always` | one indicator per monitoring sensor, always |
  | `compact` | one dot for both sensors |
  | `errors` | one indicator per sensor that is on, from the left |
  | `hidden` | nothing |

  > **Why:** `always` tells that the monitoring works. `compact` and
  > `errors` save room on a narrow card.

- **CARD-MON-2**<a id="card-mon-2"></a> An indicator is green when its
  sensor is off, red when it is on.
- **CARD-MON-3**<a id="card-mon-3"></a> Each sensor has its own icons:

  | Sensor | Off | On |
  |---|---|---|
  | sources | two arrows in a circle (`sync`) | the same, with an alert (`sync-alert`) |
  | temperatures | thermometer with a check (`thermometer-check`) | thermometer with an alert (`thermometer-alert`) |

- **CARD-MON-4**<a id="card-mon-4"></a> The dot of `compact` is green when
  both sensors are off, red when one is on. Its tooltip gives the problems
  of both sensors, the sources first ([CARD-MON-6](#card-mon-6)), else "No
  issue detected".
- **CARD-MON-5**<a id="card-mon-5"></a> Pressing an indicator opens the
  details of its sensor in Home Assistant. Pressing the dot opens the sensor
  that is on, the sources first, else the sources.

  > **Why:** the `problems` attribute of the sensor says what is wrong
  > ([MON-SENS-2](SPEC.md#mon-sens-2)).

- **CARD-MON-6**<a id="card-mon-6"></a> The tooltip of an indicator that
  is on gives each problem of the `problems` attribute of its sensor, one
  per line:

  | `type` | Line |
  |---|---|
  | `source_unusable` | Heat pump unavailable |
  | `source_not_discovered` | Heat pump not found |
  | `source_out_of_sync` | Heat pump does not switch to Heat |
  | `setting_not_applied` | Heat pump: Fan mode High not applied, shows Low |
  | `gap_sensor_source` | Room sensor and Heat pump differ by 2.5 °C |
  | `gap_sources` | Heat pump and Radiator differ by 2.5 °C |
  | `sensor_without_value` | Outside sensor unavailable |

  The entities are named, and the values shown, as Home Assistant does. A
  problem of another type gives the line of its sensor: "Device(s)
  issue(s)" or "Temperature(s) issue(s)". Off, the tooltip says that all
  is well: "No issue detected on devices" or "No issue detected on
  temperatures".

  > **Why:** the tooltip tells what to check, without opening the details.
  > A newer integration can add a type that the card does not know.

## 7. Missing data

The AC entity `unavailable`, with a sources problem:

```text
┌────────────────────────────────────────────┐
│ (!)              Living room             ⋮ │  indicator still shown
├────────────────────────────────────────────┤
│        dial as on the thermostat card      │
│                "Unavailable"               │
├────────────────────────────────────────────┤
│                                            │  device line empty
├────────────────────────────────────────────┤
│  off │ heat │ cool │ h/c │ auto │ dry      │  greyed
└────────────────────────────────────────────┘
```

- **CARD-MISS-1**<a id="card-miss-1"></a> When the AC entity is
  `unavailable`, the dial looks as on the thermostat card, and the mode bar
  is greyed out. So is the target humidity, when the AC entity still declares
  `TARGET_HUMIDITY`. The monitoring indicators still show.

  > **Why:** the monitoring sensors stay available
  > ([MON-SENS-4](SPEC.md#mon-sens-4)) and say why.

- **CARD-MISS-2**<a id="card-miss-2"></a> When an attribute is missing or
  `None`, what it feeds is not shown.

## 8. Configuration

- **CARD-CONF-1**<a id="card-conf-1"></a> The card has these options:

  | Option | Required | Default | Meaning |
  |---|---|---|---|
  | `entity` | yes | | The AC entity. |
  | `name` | no | the name of the AC entity | The title. |
  | `show_current_as_primary` | no | `false` | As on the thermostat card: the current temperature in large, the target below. |
  | `show_outside_temperature` | no | `true` | The outside temperature on the dial ([CARD-DIAL-5](#card-dial-5)). |
  | `monitoring` | no | `always` | What the header shows of the monitoring: `always`, `compact`, `errors` or `hidden` ([§6](#6-monitoring)). |
  | `features` | no | none | The features, in their order. |

- **CARD-CONF-2**<a id="card-conf-2"></a> A feature is given by its `type`,
  which is required, with these options:

  | `type` | Option | Required | Default | Meaning |
  |---|---|---|---|---|
  | `ac-device` | | | | The device line ([§4](#4-device-line)). |
  | `ac-hvac-modes` | `hvac_modes` | no | all, in the order of the AC entity | The modes shown, in their order ([§5.1](#51-mode-bar)). |
  | `ac-preset-modes`, `ac-fan-modes`, `ac-swing-modes`, `ac-swing-horizontal-modes` | `style` | no | `dropdown` | `dropdown` or `icons` ([§5.2](#52-lists)). |
  | `ac-target-humidity` | `style` | no | `slider` | `slider` or `buttons` ([§5.3](#53-target-humidity)). |

- **CARD-CONF-3**<a id="card-conf-3"></a> The card is listed in "Add card".
  It starts with the first AC entity found, and no feature, as the thermostat
  card.
- **CARD-CONF-4**<a id="card-conf-4"></a> A visual editor sets every option.
  It adds, removes and orders the features, and sets their options, as for
  the thermostat card. Each feature can be added once. The editor proposes
  the features in this order:
  1. `ac-device`;
  2. `ac-hvac-modes`;
  3. `ac-preset-modes`;
  4. `ac-fan-modes`;
  5. `ac-swing-modes`;
  6. `ac-swing-horizontal-modes`;
  7. `ac-target-humidity`.
- **CARD-CONF-5**<a id="card-conf-5"></a> The editor and the YAML give the
  same configuration.
- **CARD-CONF-6**<a id="card-conf-6"></a> An option with a wrong value gives
  an error message in the card.
- **CARD-CONF-7**<a id="card-conf-7"></a> A key the card does not know is
  not an error. The card keeps it.

  > **Why:** the dashboard and the cards around the card add their own keys:
  > `grid_options`, `visibility`, `uix`, or `disabled` for
  > [Expander Card](#card-look-9). A card that refuses them shows an error
  > ([flex-slider-card#61](https://github.com/marsoupilami25/flex-slider-card/issues/61)).

## 9. Languages

- **CARD-LANG-1**<a id="card-lang-1"></a> The card uses the language of the
  Home Assistant user.
- **CARD-LANG-2**<a id="card-lang-2"></a> The texts of the card exist in
  English and French. Other languages get English.
- **CARD-LANG-3**<a id="card-lang-3"></a> Modes, actions and options use the
  texts of Home Assistant and of the integration.

## 10. Features in Home Assistant cards

Some cards of Home Assistant take features of an entity, such as the tile
card. Three features of the card can be added to them: they are the
**HA features**. The card itself has no monitoring feature: its monitoring is
in its header ([§6](#6-monitoring)).

A tile card with the three HA features. `*` is the icon of the current mode,
`§` the icon of a monitoring sensor:

```text
┌────────────────────────────────────────────┐
│ (*) Living room                            │  the tile of Home Assistant
│     Heat · 20.3 °C                         │
│          * Radiator living room            │  custom:ac-device
│  off │ HEAT │ cool │ h/c │ auto │ dry      │  custom:ac-hvac-modes
│ │ § Devices          │ § Temperatures    │ │  custom:ac-monitoring
└────────────────────────────────────────────┘
```

- **CARD-HAF-1**<a id="card-haf-1"></a> The HA features are
  `custom:ac-device`, `custom:ac-hvac-modes` and `custom:ac-monitoring`.

  > **Why:** the tile card controls the AC entity with its own features
  > ([CARD-GEN-5](#card-gen-5)). It does not show what belongs to the
  > integration: the device, the modes not available, the monitoring. The
  > target humidity is not an HA feature: the feature `target-humidity` of
  > Home Assistant takes a `climate` entity from Home Assistant 2026.9.

- **CARD-HAF-2**<a id="card-haf-2"></a> Home Assistant offers the HA
  features for an AC entity only, in every card that takes features of an
  entity.

  > **Why:** Home Assistant does not tell a feature which card it is in.

- **CARD-HAF-3**<a id="card-haf-3"></a> `custom:ac-device` is the device
  line ([§4](#4-device-line)), centered in its row.
- **CARD-HAF-4**<a id="card-haf-4"></a> `custom:ac-hvac-modes` is the mode
  bar ([§5.1](#51-mode-bar)), with its option `hvac_modes`
  ([CARD-CONF-2](#card-conf-2)).
- **CARD-HAF-5**<a id="card-haf-5"></a> `custom:ac-monitoring` shows one
  button per monitoring sensor, side by side. A button shows the icon of its
  sensor ([CARD-MON-3](#card-mon-3)), in green or red
  ([CARD-MON-2](#card-mon-2)), then its short name, "Devices" or
  "Temperatures", when the name fits in full. Its tooltip is the one of
  the indicator ([CARD-MON-6](#card-mon-6)).

  > **Why:** in a wide row, the name tells the sensor at a glance. In a
  > narrow one, a cut name reads badly: the icon and its color keep the
  > meaning.

- **CARD-HAF-6**<a id="card-haf-6"></a> Pressing a button of
  `custom:ac-monitoring` opens the details of its sensor.
- **CARD-HAF-7**<a id="card-haf-7"></a> `custom:ac-monitoring` has no
  option.

  > **Why:** `compact` and `errors` save room in the header
  > ([CARD-MON-1](#card-mon-1)). A row has room. With `errors`, it would be
  > empty when all is well.

- **CARD-HAF-8**<a id="card-haf-8"></a> The visual editor of the card of
  Home Assistant sets `hvac_modes` as the editor of the card does
  ([CARD-CONF-4](#card-conf-4)).
- **CARD-HAF-9**<a id="card-haf-9"></a> An HA feature with a wrong value
  gives an error message in its row. A key it does not know is not an error
  ([CARD-CONF-7](#card-conf-7)).
- **CARD-HAF-10**<a id="card-haf-10"></a> The editor of Home Assistant names
  the HA features in English: "Adaptative Climate device", "Adaptative
  Climate modes", "Adaptative Climate monitoring".

  > **Why:** Home Assistant reads these names when the card file loads,
  > before the language of the user is known. So does the name of the card
  > in "Add card".
