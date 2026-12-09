// The configuration of the card (CARD_SPEC.md §8).

import {
  checkConfig,
  checkHaFeatureConfig,
  FEATURE_ORDER,
  stubConfig,
} from "../../../frontend/src/ac/config";
import { AC, fakeHass } from "../fakes";

const base = { type: "custom:adaptative-climate-card", entity: AC };

describe("CARD-CONF-1, CARD-CONF-2: options and features", () => {
  it("accepts every option and every feature", () => {
    const config = {
      ...base,
      name: "Room",
      show_current_as_primary: true,
      show_outside_temperature: false,
      monitoring: "compact",
      features: [
        { type: "ac-device" },
        { type: "ac-hvac-modes", hvac_modes: ["heat", "off"] },
        { type: "ac-fan-modes", style: "icons" },
        { type: "ac-swing-modes", style: "dropdown" },
        { type: "ac-target-humidity", style: "buttons" },
      ],
    };
    expect(checkConfig(config)).toEqual(config);
  });
});

describe("CARD-CONF-7: a key the card does not know", () => {
  it("keeps the keys the dashboard adds", () => {
    const config = {
      ...base,
      grid_options: { rows: 6 },
      view_layout: { position: "main" },
      visibility: [],
    };
    expect(checkConfig(config)).toEqual(config);
  });
  it.each([true, false])(
    "keeps the key disabled: %s that Expander Card adds",
    (disabled) => {
      const config = {
        ...base,
        features: [{ type: "ac-hvac-modes" }],
        disabled,
      };
      expect(checkConfig(config)).toEqual(config);
    }
  );
});

describe("CARD-LOOK-8: styled with UIX", () => {
  it("keeps the uix key, and the card_mod key UIX still reads", () => {
    const config = {
      ...base,
      uix: {
        style: {
          ".": "ha-card { color: red; }",
          "ac-features $ ac-device-feature $": ".name { font-style: italic; }",
        },
      },
      card_mod: { style: ".title { font-weight: bold; }" },
    };
    expect(checkConfig(config)).toEqual(config);
  });
});

describe("CARD-CONF-6: a wrong value", () => {
  it.each([
    ["no entity", { type: base.type }],
    ["a monitoring not listed", { ...base, monitoring: "sometimes" }],
    ["a feature not known", { ...base, features: [{ type: "ac-humidity" }] }],
    [
      "a style not known",
      { ...base, features: [{ type: "ac-fan-modes", style: "slider" }] },
    ],
    [
      "a style of the target humidity not known",
      { ...base, features: [{ type: "ac-target-humidity", style: "icons" }] },
    ],
    [
      "a boolean option given as text",
      { ...base, show_current_as_primary: "yes" },
    ],
    [
      "show_outside_temperature given as text",
      { ...base, show_outside_temperature: "no" },
    ],
    ["an entity that is not a climate", { ...base, entity: "sensor.room" }],
  ])("is refused: %s", (_why, config) => {
    expect(() => checkConfig(config)).toThrow();
  });
});

describe("CARD-CONF-3: the start configuration", () => {
  it("takes the first AC entity, and no feature", () => {
    expect(stubConfig(fakeHass())).toEqual({
      type: "custom:adaptative-climate-card",
      entity: AC,
    });
  });
});

describe("CARD-CONF-4: the order the editor proposes the features", () => {
  it("is the order of the spec", () => {
    expect(FEATURE_ORDER.map((feature) => feature.type)).toEqual([
      "ac-device",
      "ac-hvac-modes",
      "ac-preset-modes",
      "ac-fan-modes",
      "ac-swing-modes",
      "ac-swing-horizontal-modes",
      "ac-target-humidity",
    ]);
  });
});

describe("CARD-HAF-9: the configuration of an HA feature", () => {
  it.each([
    ["ac-device", { type: "custom:ac-device" }],
    [
      "ac-hvac-modes",
      { type: "custom:ac-hvac-modes", hvac_modes: ["heat", "off"] },
    ],
    ["ac-monitoring", { type: "custom:ac-monitoring" }],
  ] as const)("accepts %s, with a key it does not know", (tag, config) => {
    const withKey = { ...config, view_layout: { position: "main" } };
    expect(checkHaFeatureConfig(tag, withKey)).toEqual(withKey);
  });
  it.each([
    [
      "hvac_modes given as text",
      "ac-hvac-modes",
      { type: "custom:ac-hvac-modes", hvac_modes: "heat" },
    ],
    [
      "a mode that is not a text",
      "ac-hvac-modes",
      { type: "custom:ac-hvac-modes", hvac_modes: [1] },
    ],
    [
      "the type of another feature",
      "ac-device",
      { type: "custom:ac-monitoring" },
    ],
  ] as const)("refuses %s", (_why, tag, config) => {
    expect(() => checkHaFeatureConfig(tag, config)).toThrow();
  });
});
