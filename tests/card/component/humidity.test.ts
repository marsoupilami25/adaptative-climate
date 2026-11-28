// The humidity: the target humidity feature (CARD_SPEC.md §5.3) and the
// current humidity in the dial (CARD-DIAL-3).

import { acEntity, fakeHass, HUMIDITY, TARGET } from "../fakes";
import { all, mountCard, one, settle, text } from "./harness";

const humid = (state = "heat", attributes: Record<string, unknown> = {}) =>
  acEntity(state, {
    supported_features: TARGET | HUMIDITY,
    humidity: 50,
    min_humidity: 30,
    max_humidity: 80,
    target_humidity_step: 2,
    current_humidity: 45,
    ...attributes,
  });
const feature = (style?: "slider" | "buttons") => ({
  features: [{ type: "ac-target-humidity" as const, ...(style ? { style } : {}) }],
});

interface Control extends HTMLElement {
  value?: number;
  min: number;
  max: number;
  step: number;
  disabled: boolean;
}

describe("CARD-HUM-1, CARD-HUM-2: the target humidity", () => {
  it("CARD-HUM-1: a slider by default, in the range and on the step of the entity", async () => {
    const { card } = await mountCard(fakeHass(humid()), feature());
    const slider = one<Control>(card, "ac-humidity-feature ac-ha-control-slider");
    expect([slider.value, slider.min, slider.max, slider.step]).toEqual([50, 30, 80, 2]);
    expect(text(one(card, "ac-humidity-feature .value"))).toBe("humidity:50");
  });
  it("CARD-HUM-1: a change calls climate.set_humidity", async () => {
    const hass = fakeHass(humid());
    const { card } = await mountCard(hass, feature());
    one(card, "ac-humidity-feature ac-ha-control-slider").dispatchEvent(
      new CustomEvent("value-changed", { detail: { value: 62 } }),
    );
    await settle(card);
    expect(hass.calls).toContainEqual({
      domain: "climate",
      service: "set_humidity",
      data: { entity_id: "climate.living_room", humidity: 62 },
    });
  });
  it("CARD-HUM-1: the buttons style, with the same range and step", async () => {
    const { card } = await mountCard(fakeHass(humid()), feature("buttons"));
    const buttons = one<Control>(card, "ac-humidity-feature ac-ha-control-number-buttons");
    expect([buttons.value, buttons.min, buttons.max, buttons.step]).toEqual([50, 30, 80, 2]);
    expect(all(card, "ac-humidity-feature ac-ha-control-slider")).toHaveLength(0);
  });
  it("CARD-HUM-1: nothing without TARGET_HUMIDITY", async () => {
    const { card } = await mountCard(fakeHass(acEntity("heat")), feature());
    expect(all(card, "ac-humidity-feature")).toHaveLength(0);
  });
  it("CARD-HUM-2: no text label, the drop icon names it", async () => {
    const { card } = await mountCard(fakeHass(humid()), feature("buttons"));
    expect(all(card, "ac-humidity-feature ha-svg-icon")).not.toHaveLength(0);
    expect(text(one(card, "ac-humidity-feature .row"))).not.toContain("name:humidity");
    expect(one(card, "ac-humidity-feature .row").title).toBe("name:humidity");
  });
});

describe("CARD-HUM-3, CARD-MISS-1: greyed or not", () => {
  it("CARD-HUM-3: not greyed in off", async () => {
    const { card } = await mountCard(fakeHass(humid("off")), feature());
    expect(one<Control>(card, "ac-humidity-feature ac-ha-control-slider").disabled).toBe(false);
  });
  it("CARD-MISS-1: greyed when the entity is unavailable", async () => {
    const { card } = await mountCard(fakeHass(humid("unavailable", { active_entity_id: null })), feature());
    expect(one<Control>(card, "ac-humidity-feature ac-ha-control-slider").disabled).toBe(true);
  });
});

describe("CARD-DIAL-3: the current humidity in the dial", () => {
  it("on a line of its own, under the secondary line", async () => {
    const { card } = await mountCard(fakeHass(humid()), {});
    const lines = all(card, ".info .secondary");
    expect(lines).toHaveLength(2);
    expect(lines[1].classList.contains("current-humidity")).toBe(true);
    expect(text(lines[1])).toContain("current_humidity:45");
  });
  it("the same with the current temperature in large", async () => {
    const { card } = await mountCard(fakeHass(humid()), { show_current_as_primary: true });
    expect(text(one(card, ".current-humidity"))).toContain("current_humidity:45");
  });
  it("no line without a current humidity", async () => {
    const { card } = await mountCard(fakeHass(acEntity("heat")), {});
    expect(all(card, ".current-humidity")).toHaveLength(0);
  });
});
