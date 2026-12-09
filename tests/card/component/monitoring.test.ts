// The monitoring in the header (CARD_SPEC.md §6).

import {
  mdiSync,
  mdiSyncAlert,
  mdiThermometerAlert,
  mdiThermometerCheck,
} from "../../../frontend/node_modules/@mdi/js/mdi.js";
import { AIRCON, fakeHass, HEATER, SOURCES, TEMPERATURES } from "../fakes";
import { all, mountCard, one } from "./harness";

const indicators = (card: Element) =>
  all(card, "ac-monitoring-indicators ha-icon-button");

describe("CARD-MON-1 to 5: the monitoring", () => {
  it("CARD-MON-1: always: the two indicators", async () => {
    const { card } = await mountCard(fakeHass(), { monitoring: "always" });
    expect(indicators(card)).toHaveLength(2);
  });
  it("CARD-MON-1: errors: the indicators of the sensors on only", async () => {
    const { card } = await mountCard(
      fakeHass(undefined, { temperatures: "on" }),
      { monitoring: "errors" }
    );
    expect(
      indicators(card).map((icon) => icon.getAttribute("data-path"))
    ).toEqual([mdiThermometerAlert]);
  });
  it("CARD-MON-1: hidden: nothing", async () => {
    const { card } = await mountCard(fakeHass(undefined, { sources: "on" }), {
      monitoring: "hidden",
    });
    expect(all(card, "ac-monitoring-indicators *")).toHaveLength(0);
  });
  it("CARD-MON-2, CARD-MON-3: green and off icons without problem, red and on icons with", async () => {
    const { card } = await mountCard(
      fakeHass(undefined, { sources: "on" }),
      {}
    );
    const [sources, temperatures] = indicators(card);
    expect([
      sources.getAttribute("data-path"),
      sources.classList.contains("on"),
    ]).toEqual([mdiSyncAlert, true]);
    expect([
      temperatures.getAttribute("data-path"),
      temperatures.classList.contains("on"),
    ]).toEqual([mdiThermometerCheck, false]);
    expect(mdiSync).toBeDefined();
  });
  it("CARD-MON-4: compact: one dot, red when a sensor is on", async () => {
    const { card } = await mountCard(
      fakeHass(undefined, { temperatures: "on" }),
      { monitoring: "compact" }
    );
    expect(all(card, "ac-monitoring-indicators .dot.on")).toHaveLength(1);
    expect(indicators(card)).toHaveLength(0);
  });
  it("CARD-MON-5: pressing an indicator opens its sensor; the dot opens the sensor on", async () => {
    let mounted = await mountCard(fakeHass(), {});
    (indicators(mounted.card)[1] as HTMLElement).click();
    expect(mounted.events).toContainEqual({
      type: "hass-more-info",
      detail: { entityId: TEMPERATURES },
    });
    mounted = await mountCard(fakeHass(undefined, { temperatures: "on" }), {
      monitoring: "compact",
    });
    one(mounted.card, "ac-monitoring-indicators .dot").click();
    expect(mounted.events).toContainEqual({
      type: "hass-more-info",
      detail: { entityId: TEMPERATURES },
    });
    expect(SOURCES).toBeDefined();
  });
});

describe("CARD-MON-6: the problems in the tooltip", () => {
  const ROOM = "sensor.room_temperature";
  const OUTSIDE = "sensor.outside_temperature";
  const named = { [ROOM]: "Room sensor", [OUTSIDE]: "Outside sensor" };
  const titles = (card: Element) =>
    indicators(card).map((icon) => icon.getAttribute("title"));

  it("CARD-MON-6: each problem of the devices on its own line, the entities by their name", async () => {
    const { card } = await mountCard(
      fakeHass(undefined, {
        sources: "on",
        problems: {
          sources: [
            { type: "source_unusable", source: HEATER },
            { type: "source_not_discovered", source: "climate.gone" },
            { type: "source_out_of_sync", source: AIRCON, requested: "cool" },
            {
              type: "setting_not_applied",
              source: HEATER,
              setting: "fan_mode",
              sent: "high",
              shown: null,
            },
          ],
        },
      }),
      {}
    );
    expect(titles(card)[0]).toBe(
      [
        "Radiator unavailable",
        "climate.gone not found",
        "Air conditioner does not switch to state:cool",
        "Radiator: name:fan_mode fan_mode:high not applied, shows —",
      ].join("\n")
    );
  });
  it("CARD-MON-6: each problem of the temperatures on its own line, the gap as Home Assistant shows it", async () => {
    const { card } = await mountCard(
      fakeHass(undefined, {
        temperatures: "on",
        named,
        problems: {
          temperatures: [
            {
              type: "gap_sensor_source",
              sensor: ROOM,
              source: HEATER,
              temperatures: [20, 22.5],
              gap: 2.5,
            },
            {
              type: "gap_sources",
              sources: [HEATER, AIRCON],
              temperatures: [22.5, 19],
              gap: 3.5,
            },
            { type: "sensor_without_value", sensor: OUTSIDE },
          ],
        },
      }),
      {}
    );
    expect(titles(card)[1]).toBe(
      [
        "Room sensor and Radiator differ by current_temperature:2.5",
        "Radiator and Air conditioner differ by current_temperature:3.5",
        "Outside sensor unavailable",
      ].join("\n")
    );
  });
  it("CARD-MON-6: a type the card does not know gives the line of its sensor; off, all is well", async () => {
    const { card } = await mountCard(
      fakeHass(undefined, {
        sources: "on",
        problems: {
          sources: [
            { type: "source_unusable", source: HEATER },
            { type: "newer_problem", source: HEATER },
          ],
        },
      }),
      {}
    );
    expect(titles(card)).toEqual([
      "Radiator unavailable\nDevice(s) issue(s)",
      "No issue detected on temperatures",
    ]);
  });
  it("CARD-MON-6, CARD-MON-4: the dot gives the problems of both sensors, the sources first", async () => {
    const { card } = await mountCard(
      fakeHass(undefined, {
        sources: "on",
        temperatures: "on",
        named,
        problems: {
          sources: [{ type: "source_unusable", source: HEATER }],
          temperatures: [{ type: "sensor_without_value", sensor: OUTSIDE }],
        },
      }),
      { monitoring: "compact" }
    );
    expect(one(card, "ac-monitoring-indicators .dot").title).toBe(
      "Radiator unavailable\nOutside sensor unavailable"
    );
  });
  it("CARD-MON-6, CARD-LANG-2: the lines in French", async () => {
    const { card } = await mountCard(
      fakeHass(undefined, {
        language: "fr",
        temperatures: "on",
        named,
        problems: {
          temperatures: [{ type: "sensor_without_value", sensor: OUTSIDE }],
        },
      }),
      {}
    );
    expect(titles(card)[1]).toBe("Outside sensor indisponible");
  });
});
