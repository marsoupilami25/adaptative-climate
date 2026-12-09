// The device line (CARD_SPEC.md §4).

import {
  mdiPauseCircleOutline,
  mdiPower,
} from "../../../frontend/node_modules/@mdi/js/mdi.js";
import { acEntity, AIRCON, fakeHass, HEATER } from "../fakes";
import { all, mountCard, one, text, type Mounted } from "./harness";

const line = { features: [{ type: "ac-device" as const }] };

// The colors of the theme, set on the page
const ERROR = "rgb(219, 68, 55)";
const WARNING = "rgb(255, 166, 0)";
const TEXT = "rgb(114, 114, 114)";

/** The colors of the name and of the status icon of the device line. */
function colors({ root, card }: Mounted): { name: string; status: string } {
  root.style.setProperty("--error-color", ERROR);
  root.style.setProperty("--warning-color", WARNING);
  root.style.setProperty("--secondary-text-color", TEXT);
  const color = (selector: string) =>
    getComputedStyle(one(card, selector)).color;
  return {
    name: color("ac-device-feature .name"),
    status: color("ac-device-feature .status"),
  };
}

describe("CARD-DEV-1 to 7: the device line", () => {
  it("CARD-DEV-1: the icon of the mode, then the device of the active source", async () => {
    const { card } = await mountCard(fakeHass(acEntity("heat")), line);
    expect(all(card, "ac-device-feature ha-svg-icon.mode")).toHaveLength(1);
    expect(text(one(card, "ac-device-feature .name"))).toBe("Radiator");
  });
  it("CARD-DEV-2: one line, an ellipsis when too long", async () => {
    const { card } = await mountCard(fakeHass(acEntity("heat")), line);
    const style = getComputedStyle(one(card, "ac-device-feature .name"));
    expect([style.whiteSpace, style.textOverflow]).toEqual([
      "nowrap",
      "ellipsis",
    ]);
  });
  it("CARD-DEV-3: the active source unavailable: the name and the status icon, in the error color", async () => {
    const mounted = await mountCard(
      fakeHass(acEntity("heat"), { heater: "unavailable" }),
      line
    );
    expect(colors(mounted)).toEqual({ name: ERROR, status: ERROR });
  });
  it("CARD-DEV-3: a device in a foreign mode: the status icon only, in the warning color", async () => {
    const mounted = await mountCard(
      fakeHass(acEntity("heat", { foreign_modes: { [AIRCON]: "dry" } })),
      line
    );
    expect(colors(mounted)).toEqual({ name: TEXT, status: WARNING });
  });
  it("CARD-DEV-3: the active source at rest: the status icon only, in the secondary color", async () => {
    const mounted = await mountCard(
      fakeHass(
        acEntity("heat", { outside_rest: true, outside_temperature: 24 })
      ),
      line
    );
    expect(colors(mounted)).toEqual({ name: TEXT, status: TEXT });
    expect(
      one(mounted.card, "ac-device-feature .status ha-svg-icon").getAttribute(
        "data-path"
      )
    ).toBe(mdiPauseCircleOutline);
  });
  it("CARD-DEV-4: a foreign mode before the rest", async () => {
    const hass = fakeHass(
      acEntity("heat", {
        foreign_modes: { [AIRCON]: "dry" },
        outside_rest: true,
        outside_temperature: 24,
      })
    );
    const { card } = await mountCard(hass, line);
    expect(all(card, "ac-device-feature .line.foreign")).toHaveLength(1);
    expect(one(card, "ac-device-feature .status").title.split("\n")).toEqual([
      "Air conditioner runs state:dry · not managed",
      "Radiator at rest · outside current_temperature:24",
    ]);
  });
  it("CARD-DEV-4: both reasons: the unavailable one shows", async () => {
    const hass = fakeHass(
      acEntity("heat", { foreign_modes: { [AIRCON]: "dry" } }),
      { heater: "unavailable" }
    );
    const { card } = await mountCard(hass, line);
    expect(all(card, "ac-device-feature .line.unavailable")).toHaveLength(1);
  });
  it("CARD-DEV-5: the tooltip gives each reason on its own line", async () => {
    const hass = fakeHass(
      acEntity("heat", { foreign_modes: { [AIRCON]: "dry" } }),
      { heater: "unavailable" }
    );
    const { card } = await mountCard(hass, line);
    expect(one(card, "ac-device-feature .status").title.split("\n")).toEqual([
      "Radiator unavailable",
      "Air conditioner runs state:dry · not managed",
    ]);
  });
  it("CARD-DEV-6: pressing the status icon shows the same text", async () => {
    const { card } = await mountCard(
      fakeHass(acEntity("heat"), { heater: "unavailable" }),
      line
    );
    one(card, "ac-device-feature .status").click();
    await (
      one(card, "ac-device-feature") as unknown as {
        updateComplete: Promise<unknown>;
      }
    ).updateComplete;
    expect(text(one(card, "ac-device-feature .reasons"))).toBe(
      `${HEATER === "climate.radiator" ? "Radiator" : HEATER} unavailable`
    );
  });
  it("CARD-DEV-7: without an active source, the icon of the mode, No active device, then the status icon", async () => {
    const { card } = await mountCard(
      fakeHass(acEntity("off", { foreign_modes: { [AIRCON]: "dry" } })),
      line
    );
    expect(
      one(card, "ac-device-feature ha-svg-icon.mode").getAttribute("data-path")
    ).toBe(mdiPower);
    expect(text(one(card, "ac-device-feature .name"))).toBe("No active device");
    expect(all(card, "ac-device-feature .status")).toHaveLength(1);
  });
  it("CARD-DEV-7, CARD-LANG-2: in French", async () => {
    const { card } = await mountCard(
      fakeHass(acEntity("off"), { language: "fr" }),
      line
    );
    expect(text(one(card, "ac-device-feature .name"))).toBe(
      "Aucun appareil actif"
    );
  });
  it("CARD-MISS-1: the entity unavailable: the line empty", async () => {
    const { card } = await mountCard(
      fakeHass(acEntity("unavailable", { active_entity_id: null })),
      line
    );
    expect(
      all(card, "ac-device-feature .name, ac-device-feature ha-svg-icon.mode")
    ).toHaveLength(0);
  });
});
