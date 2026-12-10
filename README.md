<p align="center">
  <img src="custom_components/adaptative_climate/brand/icon.png" alt="Adaptative Climate" width="128">
</p>

<h1 align="center">Adaptative Climate</h1>

<p align="center">
  <strong>One thermostat per room, whatever devices heat, cool or dry it.</strong>
</p>

<p align="center">
  <a href="https://github.com/marsoupilami25/adaptative-climate/releases/latest"><img src="https://img.shields.io/github/v/release/marsoupilami25/adaptative-climate?sort=semver&include_prereleases&label=version" alt="Version"></a>
  <a href="https://hacs.xyz"><img src="https://img.shields.io/badge/HACS-Custom-41BDF5.svg" alt="HACS Custom"></a>
  <img src="https://img.shields.io/badge/Home%20Assistant-2026.6%2B-41BDF5.svg?logo=homeassistant&logoColor=white" alt="Home Assistant 2026.6+">
  <a href="https://github.com/marsoupilami25/adaptative-climate/actions/workflows/tests.yml"><img src="https://github.com/marsoupilami25/adaptative-climate/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://github.com/marsoupilami25/adaptative-climate/actions/workflows/validate.yml"><img src="https://github.com/marsoupilami25/adaptative-climate/actions/workflows/validate.yml/badge.svg" alt="Validate"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT License"></a>
</p>

> [!WARNING]
> Adaptative Climate is developed by the community, in its free time. It is
> provided "as is", without warranty of any kind (see the [license](LICENSE)).
> It runs inside Home Assistant and drives your heating and cooling devices:
> the security of your installation, and the safety of your home, are your
> responsibility. Use it at your own risk.

Adaptative Climate combines your `climate` entities (radiator, heat pump,
air conditioner, dehumidifier…) into a single thermostat. Each mode runs on
its own device: pick a mode, the right device starts and the others stop.
Targets, fan and swing follow you from one device to the other. A dashboard
card, installed with it, shows what the thermostat does.

## Features

### Integration

- **One thermostat, several devices**: heat, cool, heat/cool, auto, dry and
  fan only, each on its own device; one runs at a time.
- **Heat/cool from two devices**: a heater and an AC make one heat/cool mode
  ([how it switches](#heatcool-on-two-devices)).
- **Targets, fan and swing follow you** from one device to the other, within
  the limits of each one.
- **Room sensors**: the room temperature and humidity as the reference; the
  temperature is also written to devices with an external input (TRV…).
- **A correction per device** that reads warmer or colder than the room.
- **Rest from the outside temperature**: a device rests while the outside
  keeps the room at its target on its own, from a sensor or the weather
  forecast ([how](#rest-from-the-outside-temperature)).
- **A target humidity**, the same in every mode.
- **The remote control wins**: a change made on a device is adopted.
- **Robust**: devices unavailable, restarts, lost commands.
- **Problems detected**: a device that does not obey, temperatures that
  disagree, a sensor without value; sensors and an event to get notified.

### Dashboard card

- **The thermostat dial of Home Assistant**: in heat/cool, the target in use
  fills with orange (heating) or blue (cooling).
- **The device that runs**, under the dial, with an alert when a device is
  unavailable or runs a mode the thermostat does not manage.
- **A mode bar**: a mode whose device is unavailable is greyed out.
- **Preset, fan and swing**, as a dropdown or a bar of icons.
- **Humidity**: the current one in the dial, the target as a slider or
  − / + buttons.
- **The outside temperature** on the dial; a device at rest is shown, and
  runs again with a press on its mode.
- **Problem indicators** in the header, each problem in their tooltip.
- **Any size**, and **a visual editor** for every option.
- **Works with** the tile card, UIX and Expander Card.
- **English and French.**

## Installation

### Marketplace (HACS)

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=marsoupilami25&repository=adaptative-climate&category=integration)

1. Add the repository `https://github.com/marsoupilami25/adaptative-climate`:
   - Home Assistant 2026.11 and later: **Settings → Marketplace → Add from
     link**;
   - before 2026.11, in HACS: ⋮ → **Custom repositories**, as an
     **Integration**.
2. Download **Adaptative Climate**, then restart Home Assistant.

It installs the latest [release](https://github.com/marsoupilami25/adaptative-climate/releases):
the integration and its card. Nothing else to install for the card.

### Manual

Download `adaptative_climate.zip` from the latest
[release](https://github.com/marsoupilami25/adaptative-climate/releases),
unzip it into `custom_components/adaptative_climate` in your configuration
folder, then restart Home Assistant. A copy of the repository is not enough:
the card is built for each release only.

> [!NOTE]
> Requires Home Assistant 2026.6 or later. Versions follow
> [semantic versioning](https://semver.org/): an update keeps your
> configuration working, except a major version, whose release notes say
> what to change.

## Integration

### How it works

You create one Adaptative Climate thermostat per room, and tell it which of
your devices runs each mode. For a living room with a radiator and a split
AC:

| Mode | Device |
|---|---|
| Heat | the radiator |
| Cool | the AC |
| Heat/cool | the radiator below the low target, the AC above the high one |
| Dry | the AC |

Then you only use the thermostat of the living room. Pick *Heat*: the
radiator starts, the AC stops. Set 21 °C: the radiator gets 21 °C. Your
devices keep working as before: a change made with the remote of the AC is
followed by the thermostat.

### Heat/cool on two devices

With a heating device and a cooling one, heat/cool runs one of them at a
time: the **phase**, `heat` or `cool` (attribute `phase` of the thermostat).

**Two thresholds** decide when it switches:

- the **heat threshold**: the low target plus `phase_anticipation`;
- the **cool threshold**: the high target minus `phase_anticipation`.

With the default anticipation of 0, the thresholds are the targets.

**While heating**, it switches to cooling when the room goes above the cool
threshold. **While cooling**, it switches to heating when the room goes below
the heat threshold. **Between the thresholds**, the device in use keeps its
turn: no back and forth around a target. With an outside temperature, the
outside can choose there ([below](#rest-from-the-outside-temperature)).

Example, targets 19 / 24 °C, `phase_anticipation` 1 °C: thresholds 20 / 23 °C.

```mermaid
stateDiagram-v2
    direction LR
    Heating --> Cooling : room above 23 °C
    Cooling --> Heating : room below 20 °C
    note left of Heating : from 20 to 23 °C, the phase in use is kept
```

The anticipation starts the other device before its target is reached. It is
at most half of the gap between the targets minus `min_gap`, so the
thresholds stay at least `min_gap` apart.

**The room temperature** is the `temperature_sensor`. Without it, the
readings of the two devices are used: it switches to cooling only when both
read above the cool threshold, to heating only when both read below the heat
threshold.

**When heat/cool starts** (you pick it, Home Assistant restarts, a device
comes back): above the cool threshold, cooling; below the heat threshold,
heating. Between them: the outside temperature when it chooses, else the
device already running keeps its turn, else the last phase, else the phase
of the target closest to the room temperature.

A change of the targets is checked at once, without waiting for the next
temperature. A phase whose device is unavailable still starts: the device gets
it when it comes back.

### Rest from the outside temperature

With an outside temperature (`outside_temperature_sensor`), a device can
**rest**: it is turned off while the outside keeps the room at its target on
its own. The thermostat stays in its mode, shows *idle*, and keeps its
targets.

**In heat and cool**, the device rests when both are true:

- the outside is `outside_gap` past the target, or more: above it in heat,
  below it in cool;
- the room is `room_gap` past the target, or more. Nearer, the device
  regulates the room alone: it knows it better.

It runs again when the outside or the room comes back `rest_hysteresis` or
more toward the target. The other modes never rest.

Example, heat at 20 °C, with the defaults: the radiator rests from 21 °C
outside and 21.5 °C in the room. It runs again at 20 °C or less outside, or
at 20.5 °C or less in the room.

**In heat/cool on two devices**, while the room is between the
[thresholds](#heatcool-on-two-devices) (by `rest_hysteresis` at least), the
outside chooses. From the low target plus `outside_gap` to the high target
minus `outside_gap`, both devices rest. Colder by `rest_hysteresis`, the
heating device takes its turn; warmer by as much, the cooling one.

**To run it anyway**, ask for the current mode again: a press on it in the
[card](#dashboard-card), or the action `climate.set_hvac_mode`. In heat and
cool, turning the device on with its own remote does the same. It runs until
the rest would end on its own, or the mode changes; the next rest applies
again. A restart keeps it.

**To stop the rest for a while**, turn `switch.<name>_outside_control` off: no
device rests until it is on again. With `rest_management` off, there is no
rest and no switch.

**The outside temperature** comes from:

- a `sensor`: its value;
- a `weather` entity: its temperature, or with `outside_forecast`, its hourly
  forecast that many hours ahead. The building is slow: heating now serves
  the comfort of the next hours.

```yaml
adaptative_climate:
  - name: Living room
    heat_entity: climate.radiator
    cool_entity: climate.air_conditioner
    outside_temperature_sensor: weather.home
    outside_forecast: 2
```

Without an outside value, no device rests, and the problem sensor of the
temperatures turns on after `monitoring_delay_timer`.

> [!TIP]
> A noisy outside sensor (in the sun, in the wind) can make a device rest
> and run in short cycles. Smooth it with a **Statistics** helper of Home
> Assistant (**Settings → Devices & services → Helpers → Create helper →
> Statistics**), for example its mean over 30 minutes, and pick the helper
> as `outside_temperature_sensor`.

### What you get

Each thermostat you create is a device in Home Assistant, with three
entities, four with an outside temperature. An entity is what Home Assistant shows and controls: a
thermostat, a sensor, a switch…

| Entity | What it is |
|---|---|
| `climate.living_room` | **The thermostat.** Use it as any thermostat: in a dashboard (with [its card](#add-it-to-a-dashboard)), in automations, by voice. |
| `binary_sensor.living_room_monitoring_sources` | **A problem sensor**, on when a device does not respond or does not obey. |
| `binary_sensor.living_room_monitoring_temperatures` | **A problem sensor**, on when the temperatures disagree (the room sensor and the devices), or when the room or outside sensor has no value. Set the corrections of the devices, or check the sensor. |
| `switch.living_room_outside_control` | **The outside control**, with an outside temperature: off, no device [rests](#rest-from-the-outside-temperature). Kept across restarts. |

The thermostat also gives, for automations and templates (its attributes):

- `active_entity_id`: the device running now;
- `phase`: in heat/cool with two devices, `heat` while the heating device
  runs, `cool` while the cooling one runs;
- `unavailable_modes`: the modes that cannot be used now, their device
  being unavailable;
- `saved_targets`: the targets it keeps, also those of the modes not in use;
- `outside_temperature`: the outside temperature it uses (the forecast with
  `outside_forecast`);
- `outside_rest`: `true` while a device rests because of the outside
  temperature.

### Get notified of a problem

When a problem starts, and when it ends, the integration also fires an
`adaptative_climate_problem` event. An automation can send it to your
phone:

```yaml
automation:
  - triggers:
      - trigger: event
        event_type: adaptative_climate_problem
        event_data:
          status: started
    actions:
      - action: notify.notify
        data:
          title: "{{ trigger.event.data.name }}"
          message: "{{ trigger.event.data.message }}"
```

### Set it up

#### From the UI

[![Add integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=adaptative_climate)

**Settings → Devices & services → Add integration → Adaptative Climate.**
Give it a name, and pick a device for each mode you want. Everything else
is optional, and can be changed later with **Configure**.

#### In YAML

The same thermostat, in `configuration.yaml`:

```yaml
adaptative_climate:
  - name: Living room
    heat_entity: climate.radiator
    cool_entity: climate.air_conditioner
    dry_entity: climate.air_conditioner
    temperature_sensor: sensor.living_room_temperature
```

The thermostats in YAML are created at startup, and known by their `name`.
The YAML stays their reference: a thermostat changed in it is updated, one
removed from it is deleted, and they have no **Configure** in the UI.

### Options

The same options in the UI and in YAML. Required: `name`, and the device of
one mode at least.

| Option | Required | Default | Description |
|---|---|---|---|
| `name` | yes | | Name of the thermostat, unique among them. In YAML, it identifies the thermostat. |
| `heat_entity`, `cool_entity`, `heat_cool_entity`, `auto_entity`, `dry_entity`, `fan_only_entity` | one at least | | Device of each mode, at least one. With heat and cool but no `heat_cool_entity`, heat/cool uses both devices. |
| `temperature_sensor` | no | | Room temperature. Without it, the readings of the devices are used. |
| `<mode>_offset` | no | 0 | How much warmer than the room the device of that mode reads (−10 to 10). |
| `<mode>_external_sensor` | no | | `number` or `input_number` that receives the room temperature. Needs `temperature_sensor`. |
| `phase_anticipation` | no | 0 | Heat/cool on two devices: how far inside the targets it switches between heating and cooling, so that the other device starts before the target is passed. At most half of the gap between the targets minus `min_gap`. 0: switch once a target is passed. |
| `min_temp`, `max_temp` | no | | Narrow the range of the devices, never widen it. Not set: the range of the device of each mode is used. |
| `min_gap` | no | 1 °C | Smallest gap between the low and high targets. |
| `sync_modes` | no | | Modes that share their fan and swing settings. |
| `bi_source_sync` | no | off | Heat/cool on two devices: both share their fan and swing settings. |
| `humidity_sensor` | no | | Room humidity, in %. Without it, `humidity_reference` is used. |
| `humidity_reference` | no | `mean` | Without humidity sensor: `mean`, the mean of the devices, or a mode, the device of that mode. |
| `min_humidity`, `max_humidity` | no | | Narrow the humidity range of the devices (0 to 100 %), never widen it. |
| `outside_temperature_sensor` | no | | Outside temperature: a `sensor`, or a `weather` entity. |
| `outside_forecast` | no | 0 h | How many hours ahead the forecast of the weather entity is read (0 to 24). 0: its temperature now. Above 0: needs a weather entity with an hourly forecast. |
| `rest_management` | no | on | With an outside temperature: the devices [rest](#rest-from-the-outside-temperature), and the switch `outside_control` exists. Off: never at rest. |
| `outside_gap` | no | 1 °C | How far past the target the outside must be for a device to rest. |
| `room_gap` | no | 1.5 °C | Heat and cool: how far past the target the room must be for the device to rest. Keep it above `rest_hysteresis`. |
| `rest_hysteresis` | no | 1 °C | How far back toward the target the outside or the room must come before the device runs again. |
| `monitoring_gap` | no | 2 °C | Largest temperature gap before it is a problem. |
| `monitoring_delay_timer` | no | 900 s | How long a problem lasts before it is reported. |

<details>
<summary>⏱️ Advanced timers</summary>

| Option | Required | Default | Description |
|---|---|---|---|
| `settle_timer` | no | 12 s | After a device enters a mode, how long the values it shows are ignored. |
| `request_confirmation_timer` | no | 30 s | How long a device has to show the state asked. |
| `request_retry_timer` | no | 300 s | When the state asked is sent again. |
| `resync_timer` | no | 1800 s | How often the settings a device does not show are sent again (at least 30 s). |
| `removal_confirmation_timer` | no | 60 s | How long a capability no longer shown by a device is kept. |
| `external_sensor_resend_timer` | no | 900 s | How often the room temperature is written again to the external sensors. |

</details>

## Dashboard card

A card made for these thermostats. It is installed with the integration:
nothing to add in HACS, nor in the resources of the dashboards. It shows an
Adaptative Climate thermostat only.

### Add it to a dashboard

1. Edit a dashboard, **Add card**, search **Adaptative Climate**.
2. The card starts on your first Adaptative Climate thermostat, with the
   dial only.
3. In its editor, choose the thermostat, and add the rows you want under
   the dial (below). Change their order, their style, or remove them, as
   for the features of the thermostat card.

**Show code editor** gives the same configuration in YAML.

### What it shows

At the top, the **header**: the title, the indicators of the two problem
sensors (green or red; their tooltip gives each problem; a press opens the
sensor), and ⋮ for the details of the thermostat. Then the **dial**, as on
the thermostat card, with the outside temperature (☁) above the state.

Under the dial, the **rows you choose**, each one once:

| Row | `type` | What it shows |
|---|---|---|
| Device line | `ac-device` | The device that runs (*No active device* when none), with an icon when it needs attention: red when the device is unavailable, amber when another device runs a mode the thermostat does not manage, a grey pause when it rests because of the outside temperature. Its tooltip, or a press, says why. |
| Modes | `ac-hvac-modes` | One button per mode, the current one in its color. The tooltip of a button gives the device of its mode. A mode whose device is unavailable is greyed out. At rest, the current mode is pale: a press on it runs the device anyway. |
| Presets | `ac-preset-modes` | The presets of the thermostat, when it has some. |
| Fan | `ac-fan-modes` | The fan speeds. |
| Swing | `ac-swing-modes` | The vertical swing. |
| Horizontal swing | `ac-swing-horizontal-modes` | The horizontal swing. |
| Target humidity | `ac-target-humidity` | The target humidity, when a device of the thermostat has one. The same in every mode, never greyed out. |

A preset, fan or swing row shows once the thermostat has that setting. It
is greyed out in a mode that does not offer it, so the card keeps its size
from one mode to the other.

### Example in YAML

```yaml
type: custom:adaptative-climate-card
entity: climate.living_room
monitoring: compact
features:
  - type: ac-device
  - type: ac-hvac-modes
    hvac_modes: [heat, cool, heat_cool, "off"]
  - type: ac-fan-modes
    style: icons
  - type: ac-swing-modes
```

### Options

| Option | Required | Default | Description |
|---|---|---|---|
| `entity` | yes | | The Adaptative Climate thermostat, `climate.<name>`. |
| `name` | no | the name of the thermostat | The title. |
| `show_current_as_primary` | no | `false` | The current temperature in large, the target under it. |
| `show_outside_temperature` | no | `true` | The outside temperature on the dial, when the thermostat has one. |
| `monitoring` | no | `always` | What the header shows of the two problem sensors: `always` (one indicator per sensor, green or red), `compact` (one dot for both), `errors` (only the sensors with a problem), `hidden`. |
| `features` | no | none | The rows under the dial, in their order. |

The options of the rows:

| Row | Option | Required | Default | Description |
|---|---|---|---|---|
| `ac-hvac-modes` | `hvac_modes` | no | every mode of the thermostat, in its order | The modes shown, in this order. |
| `ac-preset-modes`, `ac-fan-modes`, `ac-swing-modes`, `ac-swing-horizontal-modes` | `style` | no | `dropdown` | `dropdown`: a list that opens. `icons`: a bar with one button per value. |
| `ac-target-humidity` | `style` | no | `slider` | `slider`: a slider, its value in the middle, in a soft color of the mode. `buttons`: the value with − and +. |

All the details: [card specification](documents/CARD_SPEC.md).

### In a tile card

Three rows of the card are also features of the cards of Home Assistant:
the tile card, the thermostat card, and the other cards with features of an
entity. Home Assistant offers them in **Add feature**, for an Adaptative
Climate thermostat only. They are named in English.

| Feature | `type` | What it shows |
|---|---|---|
| Adaptative Climate device | `custom:ac-device` | The device line, as on the card. |
| Adaptative Climate modes | `custom:ac-hvac-modes` | The mode bar, as on the card. Its option `hvac_modes` too. |
| Adaptative Climate monitoring | `custom:ac-monitoring` | One button per problem sensor, green or red, with its name when it fits. A press opens the sensor. |

The other settings come from the features of Home Assistant: target
temperature, presets, fan, swing. The target humidity too, from Home
Assistant 2026.9: before, its feature does not take a thermostat.

```yaml
type: tile
entity: climate.living_room
features:
  - type: custom:ac-device
  - type: custom:ac-hvac-modes
    hvac_modes: [heat, cool, "off"]
  - type: custom:ac-monitoring
  - type: target-temperature
```

### Style it with UIX

With [UIX](https://github.com/Lint-Free-Technology/uix) installed (the
successor of card-mod), the card takes a `uix:` key, as the cards of Home
Assistant. The visual editor keeps it.

A simple style: the title in bold, and heating in crimson instead of orange,
on the dial and the mode bar.

```yaml
type: custom:adaptative-climate-card
entity: climate.living_room
uix:
  style: |
    .title { font-weight: bold; }
    ha-card { --state-climate-heat-color: crimson; }
```

A more complex one. A template gives the card the color of its mode. A `$`
path reaches inside the device line, to put the name of the device in
italics.

```yaml
type: custom:adaptative-climate-card
entity: climate.living_room
features:
  - type: ac-device
  - type: ac-hvac-modes
uix:
  style:
    .: |
      {% set mode = states(config.entity) | replace('heat_cool', 'heat-cool') %}
      {% if mode in ['heat', 'cool', 'heat-cool', 'auto', 'dry', 'fan_only'] %}
      ha-card {
        border: 2px solid var(--state-climate-{{ mode }}-color);
        background: color-mix(in srgb, var(--state-climate-{{ mode }}-color) 15%, var(--card-background-color));
      }
      {% endif %}
    "ac-features $ ac-device-feature $": |
      .name { font-style: italic; }
```

The header has the classes of the thermostat card: `ha-card`, `.title`,
`.more-info`. Its variables apply too: the colors of the modes
(`--state-climate-heat-color`...), `--ha-card-features-border-radius`. The
elements inside have other names than on the thermostat card. Their paths,
for the `$` of UIX ([DOM navigation](https://uix.lf.technology/concepts/dom/)):

| Part | Thermostat card | Adaptative Climate card |
|---|---|---|
| Monitoring indicators | | `ac-monitoring-indicators $` |
| Dial | `ha-state-control-climate-temperature $` | `ac-ha-state-control-climate-temperature $` |
| Arc and handles | dial, then `ha-control-circular-slider $` | dial, then `ac-ha-control-circular-slider $` |
| Numbers in the center | dial, then `ha-big-number $` | dial, then `ac-ha-big-number $` |
| Features | `hui-card-features $ hui-card-feature $`, then the feature | `ac-features $`, then the feature |
| Device line | | `ac-device-feature $` |
| Mode bar | `hui-climate-hvac-modes-card-feature $ ha-control-select $` | `ac-hvac-modes-feature $ ac-ha-control-select $` |
| List, `dropdown` style | `hui-climate-fan-modes-card-feature $ ha-control-select-menu $` (and preset, swing...) | `ac-list-feature $ ac-dropdown $` |
| List, `icons` style | `hui-climate-fan-modes-card-feature $ ha-control-select $` (and preset, swing...) | `ac-list-feature $ ac-ha-control-select $` |
| Current humidity | | dial, then the class `.current-humidity`, at the end of the line under the large number |
| Target humidity | `hui-target-humidity-card-feature $` | `ac-humidity-feature $`, then `ac-ha-control-slider $` (`slider`) or `ac-ha-control-number-buttons $` (`buttons`) |

A step of a path stops at the first match: `ac-features $ ac-list-feature $`
is the first list. The inside of the dial and of the mode bar comes from Home
Assistant, as on the thermostat card: it may change with a new version.

## Support and contributing

- **A question**, or an idea to talk over:
  [Discussions](https://github.com/marsoupilami25/adaptative-climate/discussions).
- **A bug** or **a feature request**:
  [an issue](https://github.com/marsoupilami25/adaptative-climate/issues/new/choose).
- **A security vulnerability**: privately, see [SECURITY.md](SECURITY.md).
- **A contribution**: welcome! The workflow is in
  [CONTRIBUTING.md](CONTRIBUTING.md).
- **Talk about it**: [the thread on the Home Assistant forum](https://community.home-assistant.io/t/adaptative-climate-one-thermostat-per-room-whatever-devices-heat-cool-or-dry-it/1037558).

## Documentation

- The integration: [specification](documents/SPEC.md) (the full
  behavior), [architecture](documents/ARCHITECTURE.md),
  [tests](documents/TESTS.md) (how to run them in
  [tests/integration/README.md](tests/integration/README.md)).
- The card: [specification](documents/CARD_SPEC.md),
  [architecture](documents/CARD_ARCHITECTURE.md), [tests](documents/CARD_TESTS.md)
  (how to run them in [tests/card/README.md](tests/card/README.md)).
- [Development](dev/README.md): the tools to install, the dev
  environment, the build of the card, the release.

## License

[MIT](LICENSE)
