# Adaptative Climate card — Architecture

Status: **agreed** (2026-12-12, after 1 review), built from
`CARD_SPEC.md` (agreed 2026-12-12).

This architecture follows the
[architecture standard](ARCHITECTURE_STANDARD.md).

This document says how the code of the card carries out
[CARD_SPEC.md](CARD_SPEC.md).

How the integration provides the card file: [ARCHITECTURE.md
§11](ARCHITECTURE.md#11-card-and-release).

## Table of contents

- [0. Terms](#0-terms)
- [1. System context](#1-system-context)
- [2. Principles](#2-principles)
- [3. Components](#3-components)
- [4. Layout of the features](#4-layout-of-the-features)
- [5. Copied code](#5-copied-code)
- [6. Update of the copy](#6-update-of-the-copy)
- [7. Build](#7-build)
- [8. Source tree](#8-source-tree)
- [9. Traceability](#9-traceability)

## 0. Terms

The first group comes from the [terms of the card spec](CARD_SPEC.md#0-terms).
The words of the integration, such as AC entity, have the meaning of the
[glossary of SPEC.md](SPEC.md#0-glossary). The second group is proper to
this document.

**From the card spec**

| Term | Meaning | More |
|---|---|---|
| **Feature** | A row under the dial: the device line, the mode bar, a list or the target humidity ([§0 of the card spec](CARD_SPEC.md#0-terms)). | [§3](#3-components), [§4](#4-layout-of-the-features) |
| **HA feature** | A feature of the card that the cards of Home Assistant, such as the tile card, show ([CARD-HAF-1](CARD_SPEC.md#card-haf-1)). | [CARD-ARCH-18](#card-arch-18) to [CARD-ARCH-21](#card-arch-21) |
| **Dial** | The round control of the card: the arc, its handles, and the numbers in its center ([§0 of the card spec](CARD_SPEC.md#0-terms)). | [CARD-ARCH-1](#card-arch-1), [CARD-ARCH-5](#card-arch-5) |
| **Header** | The top of the card: title, monitoring indicators, ⋮ button ([§0 of the card spec](CARD_SPEC.md#0-terms)). | [§3](#3-components) |

**Code (this document)**

| Term | Meaning | More |
|---|---|---|
| **Component** | A part of the AC code with its own role: an element (`ac-list-feature`), or modules (`localize.ts`). | [§3](#3-components), [§8](#8-source-tree) |
| **Copy** | The files of the Home Assistant frontend that we copy, in `frontend/src/ha/`. | [CARD-ARCH-1](#card-arch-1), [§5](#5-copied-code) |
| **Source tag** | The tag of the Home Assistant frontend the copy comes from: `20261028.8` (Home Assistant 2026.11.3). | [CARD-ARCH-25](#card-arch-25) |
| **Minimum frontend** | The frontend of the oldest Home Assistant the card supports: `20260527.4` (Home Assistant 2026.6.0, [CARD-GEN-3](CARD_SPEC.md#card-gen-3)). | [CARD-ARCH-4](#card-arch-4), [CARD-ARCH-25](#card-arch-25) |
| **AC code** | Our code, in `frontend/src/ac/`. | [CARD-ARCH-2](#card-arch-2) |
| **Patch** | A small change to a copied file, kept as a file in `frontend/ha-patches/`. | [CARD-ARCH-3](#card-arch-3), [§5](#5-copied-code) |
| **Shim** | A file we write at the path of a frontend file that we do not copy. It holds only what the copy needs from it. | [CARD-ARCH-24](#card-arch-24) |
| **Element used as is** | An element of the Home Assistant frontend that the card uses without copying it (`ha-card`...). | [CARD-ARCH-4](#card-arch-4) |
| **Prefix** | `ac-`, added to the tag name of each copied element. | [CARD-ARCH-23](#card-arch-23) |

## 1. System context

```mermaid
flowchart LR
    I[Integration] -- serves the card file --> F[Home Assistant frontend]
    F -- loads --> C[Card]
    F -- "hass: states, entities, contexts" --> C
    C -- "service calls (climate.*)" --> F
    C -- uses as is --> E["ha-card, ha-icon-button, ha-svg-icon, ha-icon, ha-form"]
    F -- "creates in its cards (tile...)" --> H[HA features]
    H -- "service calls (climate.*)" --> F
```

The card runs in the browser, inside the Home Assistant frontend. It reads
the `hass` object and the contexts the frontend provides. It calls services
through them. It holds no logic of the integration
([CARD-ARCH-27](#card-arch-27)).

The same file registers the [HA features](CARD_SPEC.md#10-features-in-home-assistant-cards).
The cards of Home Assistant create them, as they create their own features.

## 2. Principles

- **CARD-ARCH-27**<a id="card-arch-27"></a> **Model, view, controller.** The card
  follows the MVC pattern. The AC entity, with its monitoring sensors and
  its sources, is the model. The card is the view and the controller: it
  reads the state through `hass` and calls the services of Home Assistant,
  with no logic of the integration ([CARD-GEN-4](CARD_SPEC.md#card-gen-4)).

  > **Why:** the integration decides once, the card shows. A rule written
  > on both sides would drift apart, and would be tested twice.

- **CARD-ARCH-1**<a id="card-arch-1"></a> **Copy, not inheritance.** The dial
  comes from a copy of the Home Assistant frontend, compiled into the card
  file.

  > **Why:** the elements of the frontend are not a public API. A copy
  > changes only when we update it.

- **CARD-ARCH-2**<a id="card-arch-2"></a> **Copy and AC code apart.** The copy
  lives in `src/ha/`, the AC code in `src/ac/`. No logic is written in
  `src/ha/`.

  > **Why:** the copy can then be updated from a new tag
  > ([§6](#6-update-of-the-copy)).

- **CARD-ARCH-3**<a id="card-arch-3"></a> **Three levels of change.** From
  the least to the most intrusive:
  - **a.** from outside: properties, CSS variables, elements around;
  - **b.** a subclass of a copied class, in `src/ac/`;
  - **c.** a patch, as small as possible, marked `// AC-PATCH: <reason>`.

  A level is used only when the previous one cannot do it.

  > **Why:** each level ties the AC code more closely to the copy:
  > - a change from outside does not break at an update;
  > - a subclass breaks only when the copied class changes;
  > - a patch must apply again at each update
  >   ([CARD-ARCH-25](#card-arch-25)).

- **CARD-ARCH-4**<a id="card-arch-4"></a> **Copy or use as is.** An element of
  the frontend is used as is when:
  1. we do not change it;
  2. its interface is the same from the minimum frontend to the source tag;
  3. the frontend always loads it.

  Otherwise it is copied.

  > **Why:** an element loaded on demand may be missing when the card
  > shows. An element that changed between versions breaks on one of them.

- **CARD-ARCH-5**<a id="card-arch-5"></a> **Own card shell.** The card itself
  is AC code. It does not copy `hui-thermostat-card`. It copies the dial
  and what the dial needs.

  > **Why:** the card changes the shell in many places:
  > - the monitoring in the header;
  > - its own features;
  > - no water heater;
  > - no theme.
  >
  > Writing the shell, about 150 lines, is simpler than patching it. The
  > dial, which we keep almost as is, is what benefits from updates.

- **CARD-ARCH-6**<a id="card-arch-6"></a> **Contexts kept.** The copy reads
  the contexts of the frontend (`hassApi`, `hassConfig`, `hassFormatters`,
  `hassInternationalization`) as it does in Home Assistant.

  > **Why:** the minimum frontend provides them. Replacing them would
  > mean patches.

## 3. Components

All in `src/ac/`.

| Component | Element | Role | Rules |
|---|---|---|---|
| Card | `adaptative-climate-card` | The shell: `ha-card`, header, dial, features. Checks the configuration. Grid size, start configuration. Gives `outside_temperature` to the dial when `show_outside_temperature` is on. | [§1](CARD_SPEC.md#1-general), [§2](CARD_SPEC.md#2-layout-and-look), [§7](CARD_SPEC.md#7-missing-data), [CARD-CONF-1](CARD_SPEC.md#card-conf-1) to [CARD-CONF-3](CARD_SPEC.md#card-conf-3), [CARD-CONF-6](CARD_SPEC.md#card-conf-6), [CARD-CONF-7](CARD_SPEC.md#card-conf-7) |
| Phase | (in the card) | Turns `phase` into the `emphasis` of the dial, with none at rest (`outside_rest`). | [§3](CARD_SPEC.md#3-phase) |
| Monitoring | `ac-monitoring-indicators` | Finds the two monitoring sensors, shows their indicators in the header. | [§6](CARD_SPEC.md#6-monitoring) |
| Features | `ac-features` | Shows the features in order, groups and packs the lists ([§4](#4-layout-of-the-features)). | [CARD-LOOK-1](CARD_SPEC.md#card-look-1), [CARD-LOOK-2](CARD_SPEC.md#card-look-2), [CARD-LOOK-4](CARD_SPEC.md#card-look-4) to [CARD-LOOK-7](CARD_SPEC.md#card-look-7) |
| Device line | `ac-device-feature` | Mode icon, device name, status icon and its text on hover and press. The status at rest comes from `outside_rest`. | [§4](CARD_SPEC.md#4-device-line) |
| Mode bar | `ac-hvac-modes-feature` | On `ac-ha-control-select`. Tooltips, greyed modes, forcing and pale fill at rest ([CARD-ARCH-22](#card-arch-22)). | [§5.1](CARD_SPEC.md#51-mode-bar) |
| Lists | `ac-list-feature` | Preset, fan, swing, horizontal swing. `dropdown` or `icons` style. | [§5.2](CARD_SPEC.md#52-lists) |
| Target humidity | `ac-humidity-feature` | On `ac-ha-control-slider` or `ac-ha-control-number-buttons`, set as the feature `target-humidity` of Home Assistant sets them ([CARD-ARCH-17](#card-arch-17)). Calls `climate.set_humidity`. | [§5.3](CARD_SPEC.md#53-target-humidity) |
| Dropdown | `ac-dropdown` | Our own list: button, menu, keyboard, `listbox` / `option` roles. | [CARD-LIST-2](CARD_SPEC.md#card-list-2), [CARD-LIST-3](CARD_SPEC.md#card-list-3) |
| Editor | `adaptative-climate-card-editor` | `ha-form` for the options. Its own list of features: add, remove, up, down, options. | [CARD-CONF-4](CARD_SPEC.md#card-conf-4), [CARD-CONF-5](CARD_SPEC.md#card-conf-5) |
| Texts | `localize.ts`, `translations/en.json`, `fr.json` | The texts of the card. The other texts come from the frontend. | [§9](CARD_SPEC.md#9-languages) |
| HA features | `ac-device`, `ac-hvac-modes` (`ha-features.ts`) | Their entries for Home Assistant. Each one takes what a card of Home Assistant gives a feature, and shows the device line or the mode bar. | [CARD-HAF-1](CARD_SPEC.md#card-haf-1) to [CARD-HAF-4](CARD_SPEC.md#card-haf-4), [CARD-HAF-9](CARD_SPEC.md#card-haf-9), [CARD-HAF-10](CARD_SPEC.md#card-haf-10) |
| Monitoring feature | `ac-monitoring` (`monitoring-feature.ts`) | One button per monitoring sensor, on `ha-control-button-group` and `ha-control-button`. | [CARD-HAF-5](CARD_SPEC.md#card-haf-5) to [CARD-HAF-7](CARD_SPEC.md#card-haf-7) |
| Mode bar editor | `ac-hvac-modes-editor` (`ha-features.ts`) | `ha-form` for `hvac_modes`, with the schema of the editor of the card. | [CARD-HAF-8](CARD_SPEC.md#card-haf-8) |

Decisions on the components:

- **CARD-ARCH-7**<a id="card-arch-7"></a> **Monitoring sensors found by device.** The monitoring sensors are found
  in `hass.entities`, with:
  - the same `device_id` as the AC entity;
  - the platform `adaptative_climate`;
  - the translation key `monitoring_sources` or `monitoring_temperatures`.

  > **Why:** the entity ids can be renamed by the user. The device and the
  > translation keys cannot.

- **CARD-ARCH-8**<a id="card-arch-8"></a> **Loose check with `superstruct`.** The configuration is checked with
  `superstruct`, as the frontend does for its cards. Its objects are loose,
  made with `type` and not `object`, so an unknown key passes
  ([CARD-CONF-7](CARD_SPEC.md#card-conf-7)).

  > **Why:** the frontend checks its own cards the same way. Loose objects
  > let through the keys that the dashboard and the cards around the card
  > add.

- **CARD-ARCH-9**<a id="card-arch-9"></a> **`ha-form` loaded first.** The editor makes sure `ha-form` is
  loaded before it shows. If it is not, it asks the frontend for the editor
  of a built-in card that uses it.

  > **Why:** the frontend loads `ha-form` on demand, so
  > [CARD-ARCH-4](#card-arch-4) does not hold for it. This is the usual way
  > for custom cards.

- **CARD-ARCH-15**<a id="card-arch-15"></a> **No UIX code.** The card has no UIX code
  ([CARD-LOOK-8](CARD_SPEC.md#card-look-8)). It meets what UIX needs from a
  custom card:
  - `ha-card` at the root of its shadow root;
  - its whole configuration, with the keys it does not know, in `_config`;
  - an editor that keeps those keys ([CARD-CONF-5](CARD_SPEC.md#card-conf-5)).

  The elements inside the card do not have the names of the thermostat card:
  the copy is prefixed `ac-` ([§5](#5-copied-code)), and the features are our own. The README
  gives their path for UIX.

  > **Why:** in a dashboard, UIX reads the configuration of `hui-card`, which
  > wraps every card. Inside another card, it looks for `config` or `_config`
  > on the card that holds `ha-card`, as the UIX documentation says
  > (*Developers > Cards*).

- **CARD-ARCH-16**<a id="card-arch-16"></a> **No Expander Card code.** The card has no Expander Card
  code ([CARD-LOOK-9](CARD_SPEC.md#card-look-9)). Expander Card wraps each
  card in `hui-card`, and sets `disabled` in its configuration while it is
  closed. `hui-card` then takes the card out of the page, and puts it back
  when the expander opens. The card accepts the key
  ([CARD-ARCH-8](#card-arch-8)). Back in the page, its resize controllers
  measure it again: the dial and the lists get their size.

  > **Why:** `hui-card` keeps giving `hass` to a card out of the page. Lit's
  > `ResizeController` stops observing when the card leaves the page, and
  > observes again when it comes back.

- **CARD-ARCH-17**<a id="card-arch-17"></a> **Own target humidity feature.** The target humidity is our own
  feature, not a copy of `hui-target-humidity-card-feature`. It copies the
  way that feature uses the two controls:
  - their properties;
  - the humidity step and range of the AC entity;
  - the value sent after a short pause
    ([CARD-HUM-2](CARD_SPEC.md#card-hum-2)).

  The look of [CARD-HUM-4](CARD_SPEC.md#card-hum-4) is made from outside
  the copied slider, with its CSS variables: level a of
  [CARD-ARCH-3](#card-arch-3).

  > **Why:** the feature of Home Assistant 2026.6 does not accept a
  > `climate` entity. It is also a `hui-card-feature`, which does not fit
  > in `ac-features`. The two controls are copied, not used as is: they
  > changed between the minimum frontend and the source tag
  > ([CARD-ARCH-4](#card-arch-4)).

- **CARD-ARCH-18**<a id="card-arch-18"></a> **HA features declared by `index.ts`.** `index.ts` adds the three HA
  features to `window.customCardFeatures`, each once, as it adds the card to
  `window.customCards`. An entry gives:
  - the type without `custom:`, which is the tag of its element;
  - its English name ([CARD-HAF-10](CARD_SPEC.md#card-haf-10));
  - `isSupported`: true when `context.entity_id` is a `climate` entity of
    the integration ([CARD-HAF-2](CARD_SPEC.md#card-haf-2)).

  Only `ac-hvac-modes` is `configurable`.

  > **Why:** the editor of Home Assistant lists the custom features of
  > `customCardFeatures`, and asks `isSupported` with the entity of its card.
  > The integration also has binary sensors: the domain is checked.

- **CARD-ARCH-19**<a id="card-arch-19"></a> **Thin wrappers.** `ac-device` and `ac-hvac-modes`
  are thin wrappers. They take what `hui-card-feature` gives a feature:
  `setConfig`, then `hass` and `context`. They show the element of the card
  (`ac-device-feature`, `ac-hvac-modes-feature`) with
  `hass.states[context.entity_id]`. `setConfig` checks the configuration
  with `superstruct`, with loose objects ([CARD-ARCH-8](#card-arch-8)). An
  error there becomes the error card of Home Assistant in the row
  ([CARD-HAF-9](CARD_SPEC.md#card-haf-9)).

  > **Why:** the behavior of the device line and of the mode bar stays in
  > one place. The card is not changed.

- **CARD-ARCH-20**<a id="card-arch-20"></a> **Monitoring feature on elements used as is.** `ac-monitoring` uses
  `ha-control-button-group` and `ha-control-button` as is, with the CSS
  variables of the features of Home Assistant (`--feature-height`,
  `--feature-border-radius`, `--feature-button-spacing`). It reuses the
  sensors and the icons of the header (`indicators()`, `monitoring.ts`). The
  element of the header is renamed `ac-monitoring-indicators`. Its UIX path
  in the README follows.

  > **Why:** [CARD-ARCH-4](#card-arch-4) holds. We do not change them. They
  > are the same in the minimum frontend and the source tag. An HA feature
  > shows only inside `hui-card-feature`, whose module imports every feature
  > of Home Assistant: the button feature imports both.

- **CARD-ARCH-21**<a id="card-arch-21"></a> **Mode bar editor as an element.** The editor of `ac-hvac-modes` is
  an element (`getConfigElement`), not a form (`getConfigForm`). It gets
  `hass` and `context`, and shows `ha-form` with the schema of the editor of
  the card, made from the modes of the AC entity. `ac-features-editor` and it
  share that schema. Without `getStubConfig`, Home Assistant starts each HA
  feature with its type alone: all the modes
  ([CARD-MODE-2](CARD_SPEC.md#card-mode-2)).

  > **Why:** `getConfigForm` gives a fixed schema, without the entity: it
  > cannot list its modes. `ha-form` is loaded, since the editor of the
  > card of Home Assistant uses it: [CARD-ARCH-9](#card-arch-9) is not
  > needed.

- **CARD-ARCH-22**<a id="card-arch-22"></a> **Pale fill from outside the copy.** At rest, the mode bar makes the
  pale fill from outside the copy, at level a of
  [CARD-ARCH-3](#card-arch-3). It sets `--control-select-selected-opacity`
  on `ac-ha-control-select`. It gives the icon of the current mode already
  built, as `icon` and not `path`, with the color of the mode on it
  ([CARD-MODE-8](CARD_SPEC.md#card-mode-8)).
  To force ([CARD-MODE-6](CARD_SPEC.md#card-mode-6)), it uses the
  `value-changed` the copy already sends for the selected option.

  > **Why:** only the selected option uses the variable. The copy makes the
  > icon of the selected option white: an icon with its own color keeps it.
  > No patch to maintain.

## 4. Layout of the features

The card measures itself, as the thermostat card does for its dial.

- **CARD-ARCH-10**<a id="card-arch-10"></a> **Automatic height.** The card tells an automatic
  height ([§0 of the card spec](CARD_SPEC.md#0-terms)) from what the
  dashboard gives it: `layout` is not `grid`, or `grid_options.rows` is
  `auto`.

  > **Why:** when the card sets its own height, that height follows its
  > content: measuring it to choose the layout would go round in circles.

- **CARD-ARCH-11**<a id="card-arch-11"></a> **Room in height.** Otherwise, the card measures its
  height to know whether it has room in height
  ([§0 of the card spec](CARD_SPEC.md#0-terms)). A "list" has the meaning
  of [CARD-LOOK-4](CARD_SPEC.md#card-look-4).

  > **Why:** only the height the dashboard gives tells whether the lists
  > fit one per row with the dial at its size
  > ([CARD-LOOK-5](CARD_SPEC.md#card-look-5)). The card measures it, as the
  > thermostat card does for its dial.

- **CARD-ARCH-12**<a id="card-arch-12"></a> **Grid size for packed lists.** The grid size the card asks for
  (`getGridOptions`) counts the lists packed two per row.

  > **Why:** the card starts compact, in a grid as in masonry. Making it
  > taller puts one list per row
  > ([CARD-LOOK-5](CARD_SPEC.md#card-look-5)).

- **CARD-ARCH-13**<a id="card-arch-13"></a> **Minimum width of a list.** Two lists fit side by side when
  the measured width gives each a minimum width.

  > **Why:** below that width, the value of a list can no longer be read
  > in full ([CARD-LOOK-7](CARD_SPEC.md#card-look-7)).

## 5. Copied code

The copy keeps the paths of the frontend under `src/ha/`, without their
leading `src/`. It has 36 files, about 5,500 lines, listed in
`ha-source.json`:

| Element or module | Role |
|---|---|
| `ha-state-control-climate-temperature` | The dial of a climate entity. |
| `ha-control-circular-slider` | The arc and its handles. |
| `ha-big-number` | The large number in the center. |
| `state-control-circular-slider-style` | The styles of the dial. |
| `ha-control-select` | The bar of buttons, for the mode bar and the lists in `icons` style. |
| `ha-control-slider` | The horizontal slider of the target humidity, `slider` style. |
| `ha-control-number-buttons` | The value with − and +, of the target humidity, `buttons` style. |
| `ha-ripple` | The ripple of the buttons of `ha-control-number-buttons`. Copied: in Home Assistant 2026.6 it is another element. |
| `common/…`, `data/climate`, `data/feature/climate_entity_feature`, `data/translation`, `resources/…`, `util/…` | What these elements import. |

- **CARD-ARCH-23**<a id="card-arch-23"></a> **The copy stays the code of the frontend.**
  The update script makes the same mechanical changes on every copy:
  - the prefix `ac-` on each copied element of the table above, in its
    opening and closing tags, such as `ac-ha-control-select`. The script
    stops if a tag is left without it;
  - the imports of the elements used as is are removed.

  Apart from these changes and the patches below, the copy is the code of
  the frontend. It is neither linted nor formatted
  (`frontend/eslint.config.mjs`, `frontend/.prettierignore`).

  > **Why:** the copy can then be compared with the frontend, file by
  > file, and updated from a new tag ([CARD-ARCH-2](#card-arch-2)). The
  > prefix keeps the copied elements apart from the elements of the same
  > name that the frontend defines.

Patches, in the order they apply:

| Patch | File | Change | Rule |
|---|---|---|---|
| `plus-minus-buttons` | `ha-state-control-climate-temperature`, `state-control-circular-slider-style` | `ha-outlined-icon-button` becomes `ha-icon-button`, with a round outline in CSS. | [CARD-DIAL-1](CARD_SPEC.md#card-dial-1) |
| `emphasis-dial` | `ha-state-control-climate-temperature` | The same property, passed to the slider. | [CARD-PHASE-1](CARD_SPEC.md#card-phase-1) |
| `compat-labels` | `ha-state-control-climate-temperature` | The labels of the +/− buttons for low and high come after Home Assistant 2026.6. There, `localize` gives "" for them: the generic label is used. The keys are listed in `compat_fallbacks` of `ha-source.json`. | [CARD-GEN-3](CARD_SPEC.md#card-gen-3) |
| `emphasis-slider` | `ha-control-circular-slider` | A property `emphasis` (`low`, `high`). The handle it names is inverted: its center in its color, its ring white. | [CARD-PHASE-1](CARD_SPEC.md#card-phase-1) |
| `control-select-dimmed` | `ha-control-select` | An option can be `dimmed`: greyed out, still pressable. | [CARD-MODE-4](CARD_SPEC.md#card-mode-4) |
| `primary-state-text` | `state-control-circular-slider-style` | The state shown without a target is smaller, centered, inside the circle. | [CARD-DIAL-2](CARD_SPEC.md#card-dial-2) |
| `compat-number-buttons` | `ha-control-number-buttons` | The labels of its − and + buttons come after Home Assistant 2026.6. There, `localize` gives "" for them: the signs are used. The keys are listed in `compat_fallbacks`. | [CARD-GEN-3](CARD_SPEC.md#card-gen-3) |
| `current-humidity` | `ha-state-control-climate-temperature` | At the end of the secondary line: a drop icon and `current_humidity`, when the AC entity has one; not with `show_current_as_primary` and two targets. | [CARD-DIAL-3](CARD_SPEC.md#card-dial-3), [CARD-DIAL-4](CARD_SPEC.md#card-dial-4) |
| `outside-temperature` | `ha-state-control-climate-temperature` | A property `outsideTemperature`, set by the card. When set, a line just above the label: a cloud icon and the value. The secondary line and this line take the width inside the ring at their height, and get a smaller font when they do not fit. | [CARD-DIAL-5](CARD_SPEC.md#card-dial-5), [CARD-DIAL-6](CARD_SPEC.md#card-dial-6) |

- **CARD-ARCH-24**<a id="card-arch-24"></a> **Shims for the files not copied.** A file of
  the frontend that the copy imports, but that we do not copy, is replaced
  by a **shim** ([§0](#0-terms)). The update script never overwrites a
  shim.

  > **Why:** each copied file brings its own imports. A shim stops the
  > chain, and the copy keeps to what the card uses.

The shims:

| Path | What it holds |
|---|---|
| `types.ts` | The part of `HomeAssistant` the copy and the AC code use, and the events of the copy (`value-changed`). |
| `data/entity/entity_registry.ts`, `data/home_shortcuts.ts` | The types the copy imports from them. |
| `data/context/index.ts` | The four contexts, with the same keys as the frontend. |

**Elements used as is**, which meet [CARD-ARCH-4](#card-arch-4):

- `ha-card`, `ha-icon-button`, `ha-svg-icon`, `ha-icon`;
- `ha-form`, in the editor;
- `ha-control-button` and `ha-control-button-group`, in the HA features
  ([CARD-ARCH-20](#card-arch-20)).

## 6. Update of the copy

- **CARD-ARCH-25**<a id="card-arch-25"></a> **Update by script, then a compatibility scan.**
  The copy is updated from a tag of the frontend by
  `frontend/scripts/update-ha.sh`. Then `compat-scan.py` checks that what
  the copy needs exists in the minimum frontend.

  > **Why:** an update is the same each time, and a patch that no longer
  > applies stops it. The scan checks the minimum frontend without running
  > the card on each version of Home Assistant
  > ([CARD-GEN-3](CARD_SPEC.md#card-gen-3)).

`frontend/scripts/update-ha.sh <tag>`:

1. Gets the files of `ha-source.json` at the new tag.
2. Makes the mechanical changes ([§5](#5-copied-code)).
3. Applies the patches, in their order. A patch that does not apply stops
   the script, and says where.
4. Replaces the copy in `src/ha/`, shims excepted, and writes its `NOTICE`.
5. Runs `compat-scan.py` against the minimum frontend.

To add a patch: change the files of `src/ha/`, then run
`scripts/ha_copy.py make-patch <name>`. It writes the difference with the copy
made with the patches before it, and adds the patch to `ha-source.json`. Only
the last patch can be written again.

`compat-scan.py` lists what the copy needs from the host frontend, and
checks it exists in the minimum frontend:

- the contexts consumed, and the members used;
- the `--ha-*` CSS variables used without a fallback;
- the members of `hass` used;
- the translation keys. A key listed in `compat_fallbacks` is covered by
  its patch;
- the elements used as is. They exist, and their properties, events and
  documented CSS variables are the same in both frontends. Their inner
  styles are theirs;
- the calls to the backend;
- what the HA features need ([CARD-ARCH-18](#card-arch-18) to [CARD-ARCH-21](#card-arch-21)):
  - `customCardFeatures` and `isSupported`;
  - the `hass` and `context` given to a feature;
  - `getConfigElement`;
  - the `--feature-*` CSS variables used.

It fails on anything missing.

- **CARD-ARCH-14**<a id="card-arch-14"></a> **Copy checked against the thermostat card.** After an update, the copy shows
  the same as the thermostat card of the new version, side by side, before
  the AC changes are checked.

  > **Why:** it shows that the copy, the mechanical changes and the patches
  > are right.

## 7. Build

- **CARD-ARCH-26**<a id="card-arch-26"></a> **One file, built like the frontend.** The card
  is written in TypeScript with Lit, as the frontend. Vite builds it into
  one ES file, its dependencies bundled, in the folder the integration
  serves ([ARCH-12](ARCHITECTURE.md#arch-12)). The file is not in git.

  > **Why:** the copy is TypeScript and Lit code of the frontend. One file
  > with no outside dependency loads from one URL. A release gets a file
  > built by the CI ([ARCH-15](ARCHITECTURE.md#arch-15)).

The details:

- Vite in library mode builds `src/index.ts` into one ES file:
  `custom_components/adaptative_climate/frontend/adaptative-climate-card.js`.
- TypeScript with `experimentalDecorators` and
  `useDefineForClassFields: false`, as the frontend.
- Dependencies bundled in the file: `lit`, `@lit/context`,
  `@lit-labs/observers`, `@egjs/hammerjs`, `@mdi/js`, `superstruct`.
- The version of `package.json` is the version of the integration
  ([ARCHITECTURE.md §11](ARCHITECTURE.md#11-card-and-release)). The card logs
  it in the browser console when it loads.
- In development, `vite build --watch` rebuilds the file on each change. The
  Home Assistant of development sees it through its link to the repository.

## 8. Source tree

```text
frontend/
  package.json, package-lock.json, tsconfig.json, vite.config.ts
  .npmrc                no install scripts of the dependencies
  ha-source.json        source and minimum tags, copied files, shims, elements used
                        as is, patches in order, translation fallbacks
  ha-patches/           one patch per change of level c
  scripts/
    update-ha.sh        update-ha.sh [TAG]: ha_copy.py update, then compat-scan.py (§6)
    ha_copy.py          copy, mechanical changes, patches; make-patch NAME (§6)
    compat-scan.py      what the card needs from the minimum frontend (§6)
  .cache/               the sources of both frontends, for the scan, not in git
  src/
    index.ts            entry: registers the elements, the card in "Add card",
                        the HA features
    ha/                 the copy (§5), with NOTICE (Apache 2.0)
    ac/                 the AC code (§3)
      card.ts                Card, Phase
      config.ts              Card: the configuration and its check (CARD-ARCH-8)
      entity.ts              the AC entity as the card reads it, shared
      registry.ts            the monitoring sensors in hass.entities (CARD-ARCH-7), shared
      monitoring.ts          Monitoring
      features.ts            Features
      device-feature.ts      Device line
      hvac-modes-feature.ts  Mode bar
      list-feature.ts        Lists
      lists.ts               Lists: what each list reads, sets and shows
      humidity-feature.ts    Target humidity
      dropdown.ts            Dropdown
      editor.ts              Editor
      features-editor.ts     Editor: the list of the features
      localize.ts            Texts
      translations/          Texts: en.json, fr.json
      ha-features.ts         HA features, Mode bar editor
      monitoring-feature.ts  Monitoring feature
custom_components/adaptative_climate/frontend/
  adaptative-climate-card.js   the build (§7), not in git
```

## 9. Traceability

| Spec | Components |
|---|---|
| [§1 General](CARD_SPEC.md#1-general) | Card |
| [§2 Layout and look](CARD_SPEC.md#2-layout-and-look) | Card, Features, Editor, the patches `current-humidity` and `outside-temperature` of the copy, [CARD-ARCH-15](#card-arch-15) for UIX, [CARD-ARCH-16](#card-arch-16) for Expander Card |
| [§3 Phase](CARD_SPEC.md#3-phase) | Phase, patches `emphasis-*` |
| [§4 Device line](CARD_SPEC.md#4-device-line) | Device line |
| [§5.1 Mode bar](CARD_SPEC.md#51-mode-bar) | Mode bar, `ac-ha-control-select` |
| [§5.2 Lists](CARD_SPEC.md#52-lists) | Lists, Dropdown, `ac-ha-control-select` |
| [§5.3 Target humidity](CARD_SPEC.md#53-target-humidity) | Target humidity, `ac-ha-control-slider`, `ac-ha-control-number-buttons` |
| [§6 Monitoring](CARD_SPEC.md#6-monitoring) | Monitoring |
| [§7 Missing data](CARD_SPEC.md#7-missing-data) | Card, Features |
| [§8 Configuration](CARD_SPEC.md#8-configuration) | Card, Editor |
| [§9 Languages](CARD_SPEC.md#9-languages) | Texts |
| [§10 Features in Home Assistant cards](CARD_SPEC.md#10-features-in-home-assistant-cards) | HA features, Monitoring feature, Mode bar editor, Device line, Mode bar, Monitoring, Texts |
