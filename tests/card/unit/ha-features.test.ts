// The entries of the HA features for Home Assistant (CARD_SPEC.md §10,
// CARD_ARCHITECTURE.md CARD-ARCH-18).

import { HA_FEATURES } from "../../../frontend/src/ac/ha-features";
import { AC, fakeHass, HEATER, SOURCES } from "../fakes";

describe("CARD-HAF-1: the HA features", () => {
  it("are the device line, the mode bar and the monitoring; only the mode bar has options (CARD-HAF-7)", () => {
    expect(
      HA_FEATURES.map((entry) => [entry.type, entry.configurable ?? false])
    ).toEqual([
      ["ac-device", false],
      ["ac-hvac-modes", true],
      ["ac-monitoring", false],
    ]);
  });
});

describe("CARD-HAF-2: for an AC entity only", () => {
  it("is offered for an AC entity", () => {
    for (const entry of HA_FEATURES) {
      expect(entry.isSupported(fakeHass(), { entity_id: AC })).toBe(true);
    }
  });
  it.each([
    ["another climate entity", { entity_id: HEATER }],
    ["a binary sensor of the integration", { entity_id: SOURCES }],
    ["an entity not known", { entity_id: "climate.nowhere" }],
    ["an area", { area_id: "living_room" }],
    ["nothing", {}],
  ])("is not offered for %s", (_what, context) => {
    for (const entry of HA_FEATURES) {
      expect(entry.isSupported(fakeHass(), context)).toBe(false);
    }
  });
});

describe("CARD-HAF-10: the names in the editor of Home Assistant", () => {
  it("are in English", () => {
    expect(HA_FEATURES.map((entry) => entry.name)).toEqual([
      "Adaptative Climate device",
      "Adaptative Climate modes",
      "Adaptative Climate monitoring",
    ]);
  });
});
