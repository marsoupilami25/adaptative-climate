// The humidity: the target humidity feature (CARD_SPEC.md §5.3) and the
// current humidity in the dial (CARD-DIAL-3, CARD-DIAL-4).

import { acEntity, fakeHass, HUMIDITY, RANGE, TARGET } from "../fakes";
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
  features: [
    { type: "ac-target-humidity" as const, ...(style ? { style } : {}) },
  ],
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
    const slider = one<Control>(
      card,
      "ac-humidity-feature ac-ha-control-slider"
    );
    expect([slider.value, slider.min, slider.max, slider.step]).toEqual([
      50, 30, 80, 2,
    ]);
    expect(text(one(card, "ac-humidity-feature .value"))).toBe("humidity:50");
  });
  it("CARD-HUM-1: a change calls climate.set_humidity", async () => {
    const hass = fakeHass(humid());
    const { card } = await mountCard(hass, feature());
    one(card, "ac-humidity-feature ac-ha-control-slider").dispatchEvent(
      new CustomEvent("value-changed", { detail: { value: 62 } })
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
    const buttons = one<Control>(
      card,
      "ac-humidity-feature ac-ha-control-number-buttons"
    );
    expect([buttons.value, buttons.min, buttons.max, buttons.step]).toEqual([
      50, 30, 80, 2,
    ]);
    expect(all(card, "ac-humidity-feature ac-ha-control-slider")).toHaveLength(
      0
    );
  });
  it("CARD-HUM-1: nothing without TARGET_HUMIDITY", async () => {
    const { card } = await mountCard(fakeHass(acEntity("heat")), feature());
    expect(all(card, "ac-humidity-feature")).toHaveLength(0);
  });
  it("CARD-HUM-2: no text label, the drop icon names it", async () => {
    const { card } = await mountCard(fakeHass(humid()), feature("buttons"));
    expect(all(card, "ac-humidity-feature ha-svg-icon")).not.toHaveLength(0);
    expect(text(one(card, "ac-humidity-feature .row"))).not.toContain(
      "name:humidity"
    );
    expect(one(card, "ac-humidity-feature .row").title).toBe("name:humidity");
  });
});

describe("CARD-HUM-2: the colors of the feature of Home Assistant", () => {
  it("the slider in the color of the current mode", async () => {
    const { card } = await mountCard(fakeHass(humid("heat")), feature());
    const slider = one(card, "ac-humidity-feature .slider");
    expect(slider.style.getPropertyValue("--feature-color")).toContain(
      "--state-climate-heat-color"
    );
  });
  it("CARD-HUM-4: the color of the mode softened, the value over the middle of the bar", async () => {
    document.documentElement.style.setProperty(
      "--state-climate-heat-color",
      "rgb(255, 0, 0)"
    ); // as the theme does
    const { card } = await mountCard(fakeHass(humid("heat")), feature(), {
      width: 500,
    });
    const slider = one(card, "ac-humidity-feature ac-ha-control-slider");
    const color = getComputedStyle(slider).getPropertyValue(
      "--control-slider-color"
    );
    expect(color).toContain("color-mix");
    expect(color).toContain("rgb(255, 0, 0) 50%");
    document.documentElement.style.removeProperty("--state-climate-heat-color");
    const value = one(card, "ac-humidity-feature .slider .value");
    const bar = slider.getBoundingClientRect();
    const label = value.getBoundingClientRect();
    expect(
      Math.abs(label.left + label.right - (bar.left + bar.right)) / 2
    ).toBeLessThan(1);
    expect(getComputedStyle(value).pointerEvents).toBe("none");
  });
});

describe("CARD-HUM-3, CARD-MISS-1: greyed or not", () => {
  it("CARD-HUM-3: not greyed in off", async () => {
    const { card } = await mountCard(fakeHass(humid("off")), feature());
    expect(
      one<Control>(card, "ac-humidity-feature ac-ha-control-slider").disabled
    ).toBe(false);
  });
  it("CARD-MISS-1: greyed when the entity is unavailable", async () => {
    const { card } = await mountCard(
      fakeHass(humid("unavailable", { active_entity_id: null })),
      feature()
    );
    expect(
      one<Control>(card, "ac-humidity-feature ac-ha-control-slider").disabled
    ).toBe(true);
  });
});

describe("CARD-DIAL-3, CARD-DIAL-4: the current humidity in the dial", () => {
  const range = (attributes: Record<string, unknown> = {}) =>
    humid("heat_cool", {
      supported_features: RANGE | HUMIDITY,
      target_temp_low: 19,
      target_temp_high: 24,
      ...attributes,
    });
  it("CARD-DIAL-3: at the end of the secondary line, after the current temperature", async () => {
    const { card } = await mountCard(fakeHass(humid()), {});
    const lines = all(card, ".info .secondary");
    expect(lines).toHaveLength(1);
    expect(text(lines[0])).toContain("current_temperature:20");
    expect(text(one(lines[0], ".current-humidity"))).toContain(
      "current_humidity:45"
    );
  });
  it("CARD-DIAL-3: the center keeps its three lines, as on the thermostat card", async () => {
    const { card } = await mountCard(fakeHass(humid()), {});
    expect(one(card, ".info").children).toHaveLength(3);
  });
  it("CARD-DIAL-3: after the target, with the current temperature in large", async () => {
    const { card } = await mountCard(fakeHass(humid()), {
      show_current_as_primary: true,
    });
    expect(text(one(card, ".info .secondary .current-humidity"))).toContain(
      "current_humidity:45"
    );
  });
  it("CARD-DIAL-3: after the current temperature with two targets", async () => {
    const { card } = await mountCard(fakeHass(range()), {});
    expect(text(one(card, ".info .secondary .current-humidity"))).toContain(
      "current_humidity:45"
    );
  });
  it("CARD-DIAL-4: not shown with the current temperature in large and two targets", async () => {
    const { card } = await mountCard(fakeHass(range()), {
      show_current_as_primary: true,
    });
    expect(all(card, ".current-humidity")).toHaveLength(0);
  });
  it("CARD-DIAL-3: nothing without a current humidity", async () => {
    const { card } = await mountCard(fakeHass(acEntity("heat")), {});
    expect(all(card, ".current-humidity")).toHaveLength(0);
  });
});
