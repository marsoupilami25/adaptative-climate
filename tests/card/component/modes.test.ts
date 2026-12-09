// The mode bar (CARD_SPEC.md §5.1).

import { acEntity, fakeHass } from "../fakes";
import { all, mountCard, one, settle, text } from "./harness";

const bar = { features: [{ type: "ac-hvac-modes" as const }] };

describe("CARD-MODE-1 to 5: the mode bar", () => {
  it("CARD-MODE-1: one button per mode, with its icon", async () => {
    const { card } = await mountCard(fakeHass(acEntity("heat")), bar);
    const options = all(card, "ac-ha-control-select .option");
    expect(options).toHaveLength(3);
    expect(all(card, "ac-ha-control-select .option ha-svg-icon")).toHaveLength(
      3
    );
  });
  it("CARD-MODE-3: the button of the current mode is selected", async () => {
    const { card } = await mountCard(fakeHass(acEntity("cool")), bar);
    expect(one(card, "ac-ha-control-select .option.selected").id).toBe(
      "option-cool"
    );
  });
  it("CARD-MODE-5: the tooltip gives the mode and its device", async () => {
    const { card } = await mountCard(fakeHass(acEntity("heat")), bar);
    expect(one(card, "#option-heat").title).toBe("state:heat · Radiator");
  });
  it("CARD-GEN-5: pressing a mode sets it with climate.set_hvac_mode", async () => {
    const hass = fakeHass(acEntity("heat"));
    const { card } = await mountCard(hass, bar);
    one(card, "#option-cool").click();
    await settle(card);
    expect(hass.calls).toContainEqual({
      domain: "climate",
      service: "set_hvac_mode",
      data: { entity_id: "climate.living_room", hvac_mode: "cool" },
    });
  });
  it("CARD-MODE-4: a mode not available is greyed out; pressing it asks nothing and says why", async () => {
    const hass = fakeHass(acEntity("heat", { unavailable_modes: ["cool"] }));
    const { card } = await mountCard(hass, bar);
    expect(one(card, "#option-cool").classList.contains("dimmed")).toBe(true);
    one(card, "#option-cool").click();
    await settle(card);
    expect(hass.calls).toEqual([]);
    expect(text(one(card, "ac-hvac-modes-feature .notice"))).toBe(
      "state:cool: Air conditioner unavailable"
    );
    expect(one(card, "ac-ha-control-select .option.selected").id).toBe(
      "option-heat"
    );
  });
});

describe("CARD-MODE-6 to 8: the current mode at rest", () => {
  const resting = (rest: boolean) =>
    acEntity("heat", { outside_rest: rest, outside_temperature: 24 });
  it("CARD-MODE-6: pressing the current mode asks nothing", async () => {
    const hass = fakeHass(resting(false));
    const { card } = await mountCard(hass, bar);
    one(card, "#option-heat").click();
    await settle(card);
    expect(hass.calls).toEqual([]);
  });
  it("CARD-MODE-6: at rest, pressing the current mode asks for it again", async () => {
    const hass = fakeHass(resting(true));
    const { card } = await mountCard(hass, bar);
    one(card, "#option-heat").click();
    await settle(card);
    expect(hass.calls).toEqual([
      {
        domain: "climate",
        service: "set_hvac_mode",
        data: { entity_id: "climate.living_room", hvac_mode: "heat" },
      },
    ]);
  });
  it("CARD-MODE-7: at rest, the tooltip of the current mode says how to run", async () => {
    const { card } = await mountCard(fakeHass(resting(true)), bar);
    expect(one(card, "#option-heat").title).toBe(
      "state:heat · Radiator · at rest · press to run"
    );
    expect(one(card, "#option-cool").title).toBe(
      "state:cool · Air conditioner"
    );
  });
  it("CARD-MODE-7, CARD-LANG-2: in French", async () => {
    const { card } = await mountCard(
      fakeHass(resting(true), { language: "fr" }),
      bar
    );
    expect(one(card, "#option-heat").title).toBe(
      "state:heat · Radiator · au repos · appuyer pour démarrer"
    );
  });
  it("CARD-MODE-8: at rest, a pale fill, and the icon in the color of the mode", async () => {
    const { card } = await mountCard(fakeHass(resting(true)), bar);
    const select = one(card, "ac-ha-control-select");
    expect(
      select.style.getPropertyValue("--control-select-selected-opacity")
    ).toBe("0.2");
    expect(one(card, "#option-heat ha-svg-icon").style.color).toContain("heat");
  });
  it("CARD-MODE-8: running, the fill of the thermostat card", async () => {
    const { card } = await mountCard(fakeHass(resting(false)), bar);
    const select = one(card, "ac-ha-control-select");
    expect(
      select.style.getPropertyValue("--control-select-selected-opacity")
    ).toBe("");
  });
});

describe("CARD-LANG-3: the texts of Home Assistant", () => {
  it("name the modes", async () => {
    const { card } = await mountCard(fakeHass(acEntity("heat")), bar);
    expect(one(card, "#option-off").title).toBe("state:off");
  });
});
