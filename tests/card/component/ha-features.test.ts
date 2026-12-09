// The HA features (CARD_SPEC.md §10), as a card of Home Assistant shows them.

import {
  mdiSyncAlert,
  mdiThermometerCheck,
} from "../../../frontend/node_modules/@mdi/js/mdi.js";
import {
  acEntity,
  AC,
  fakeHass,
  HEATER,
  SOURCES,
  TEMPERATURES,
} from "../fakes";
import {
  all,
  mountHaFeature,
  mountHaFeatureEditor,
  one,
  settle,
  text,
  type StandInForm,
} from "./harness";

const DEVICE = { type: "custom:ac-device" };
const MODES = { type: "custom:ac-hvac-modes" };
const MONITORING = { type: "custom:ac-monitoring" };

// The colors of the theme, set on the page
const SUCCESS = "rgb(67, 160, 71)";
const ERROR = "rgb(219, 68, 55)";

const registered = () =>
  (
    window as unknown as { customCardFeatures: { type: string }[] }
  ).customCardFeatures.map((entry) => entry.type);

describe("CARD-HAF-1: the HA features", () => {
  it("are registered for Home Assistant once each, by the card file", () => {
    for (const type of ["ac-device", "ac-hvac-modes", "ac-monitoring"]) {
      expect(registered().filter((entry) => entry === type)).toHaveLength(1);
      expect(customElements.get(type)).toBeDefined();
    }
  });
});

describe("CARD-HAF-3: the device line in a row", () => {
  it("shows the device of the active source, centered in the height of the row", async () => {
    const { feature } = await mountHaFeature(
      fakeHass(acEntity("heat")),
      DEVICE
    );
    expect(text(one(feature, "ac-device-feature .name"))).toBe("Radiator");
    expect(feature.getBoundingClientRect().height).toBe(42);
    expect(
      one(feature, "ac-device-feature .line").getBoundingClientRect().height
    ).toBe(42);
  });
  it("CARD-DEV-3, CARD-DEV-6: the status icon of a device unavailable; pressed, its reason under the row", async () => {
    const { feature } = await mountHaFeature(
      fakeHass(acEntity("heat"), { heater: "unavailable" }),
      DEVICE
    );
    expect(all(feature, "ac-device-feature .line.unavailable")).toHaveLength(1);
    one(feature, "ac-device-feature .status").click();
    await settle(feature);
    const reasons = one(feature, "ac-device-feature .reasons");
    expect(text(reasons)).toBe("Radiator unavailable");
    expect(reasons.getBoundingClientRect().top).toBeGreaterThanOrEqual(
      feature.getBoundingClientRect().bottom
    );
  });
});

describe("CARD-HAF-4: the mode bar in a row", () => {
  it("shows the modes of hvac_modes, in their order", async () => {
    const { feature } = await mountHaFeature(fakeHass(acEntity("heat")), {
      ...MODES,
      hvac_modes: ["cool", "heat"],
    });
    expect(
      all(feature, "ac-ha-control-select .option").map((option) => option.id)
    ).toEqual(["option-cool", "option-heat"]);
  });
  it("shows all the modes of the entity without hvac_modes; the current one selected", async () => {
    const { feature } = await mountHaFeature(fakeHass(acEntity("cool")), MODES);
    expect(all(feature, "ac-ha-control-select .option")).toHaveLength(3);
    expect(one(feature, "ac-ha-control-select .option.selected").id).toBe(
      "option-cool"
    );
  });
  it("CARD-GEN-5: pressing a mode sets it with climate.set_hvac_mode", async () => {
    const hass = fakeHass(acEntity("heat"));
    const { feature } = await mountHaFeature(hass, MODES);
    one(feature, "#option-cool").click();
    await settle(feature);
    expect(hass.calls).toContainEqual({
      domain: "climate",
      service: "set_hvac_mode",
      data: { entity_id: AC, hvac_mode: "cool" },
    });
  });
  it("CARD-MODE-4: a mode not available is greyed out; pressing it asks nothing and says why, under the row", async () => {
    const hass = fakeHass(acEntity("heat", { unavailable_modes: ["cool"] }));
    const { feature } = await mountHaFeature(hass, MODES);
    expect(one(feature, "#option-cool").classList.contains("dimmed")).toBe(
      true
    );
    one(feature, "#option-cool").click();
    await settle(feature);
    expect(hass.calls).toEqual([]);
    const notice = one(feature, "ac-hvac-modes-feature .notice");
    expect(text(notice)).toBe("state:cool: Air conditioner unavailable");
    expect(notice.getBoundingClientRect().top).toBeGreaterThanOrEqual(
      feature.getBoundingClientRect().bottom
    );
  });
});

describe("CARD-HAF-5 to 7: the monitoring in a row", () => {
  const buttons = (feature: Element) =>
    all(feature, "ha-control-button") as HTMLElement[];

  it("CARD-HAF-5: one button per sensor, side by side: its icon, green or red, its short name, its state in the tooltip", async () => {
    const { root, feature } = await mountHaFeature(
      fakeHass(acEntity(), { sources: "on" }),
      MONITORING
    );
    root.style.setProperty("--success-color", SUCCESS);
    root.style.setProperty("--error-color", ERROR);
    const [sources, temperatures] = buttons(feature);
    expect(buttons(feature)).toHaveLength(2);
    expect(sources.getBoundingClientRect().top).toBe(
      temperatures.getBoundingClientRect().top
    );
    expect(sources.getBoundingClientRect().right).toBeLessThanOrEqual(
      temperatures.getBoundingClientRect().left
    );
    expect([
      one(sources, "ha-svg-icon").getAttribute("data-path"),
      text(one(sources, "span")),
    ]).toEqual([mdiSyncAlert, "Devices"]);
    expect([
      one(temperatures, "ha-svg-icon").getAttribute("data-path"),
      text(one(temperatures, "span")),
    ]).toEqual([mdiThermometerCheck, "Temperatures"]);
    expect([
      getComputedStyle(one(sources, "ha-svg-icon")).color,
      getComputedStyle(one(temperatures, "ha-svg-icon")).color,
    ]).toEqual([ERROR, SUCCESS]);
    expect([sources.title, temperatures.title]).toEqual([
      "Device(s) issue(s)",
      "No issue detected on temperatures",
    ]);
  });
  it("CARD-HAF-5, CARD-MON-6: the tooltip gives the problems of the sensor", async () => {
    const { feature } = await mountHaFeature(
      fakeHass(acEntity(), {
        sources: "on",
        problems: { sources: [{ type: "source_unusable", source: HEATER }] },
      }),
      MONITORING
    );
    expect(buttons(feature)[0].title).toBe("Radiator unavailable");
  });
  it("CARD-HAF-5: a name shows only in full; one that does not fit leaves the icon alone", async () => {
    // Whether the name of each button shows in full, in a row `width` px wide
    const named = async (width: number) => {
      const { feature } = await mountHaFeature(fakeHass(), MONITORING, {
        width,
      });
      for (const icon of all(feature, "ha-svg-icon") as HTMLElement[]) {
        icon.style.cssText = "display: block; width: 24px; height: 24px"; // the size of the icon of Home Assistant
      }
      await settle(feature);
      return buttons(feature).map((button) => {
        const content = one(button, ".content").getBoundingClientRect();
        const name = one(button, "span").getBoundingClientRect();
        return name.top < content.bottom && name.right <= content.right;
      });
    };
    expect(await named(400)).toEqual([true, true]);
    expect(await named(120)).toEqual([false, false]);
  });
  it("CARD-HAF-5, CARD-LANG-2: the short names in French", async () => {
    const { feature } = await mountHaFeature(
      fakeHass(acEntity(), { language: "fr" }),
      MONITORING
    );
    expect(buttons(feature).map((button) => text(one(button, "span")))).toEqual(
      ["Appareils", "Températures"]
    );
  });
  it("CARD-HAF-6: pressing a button opens the details of its sensor", async () => {
    const { feature, events } = await mountHaFeature(fakeHass(), MONITORING);
    const [sources, temperatures] = buttons(feature);
    sources.click();
    temperatures.click();
    expect(events).toEqual([
      { type: "hass-more-info", detail: { entityId: SOURCES } },
      { type: "hass-more-info", detail: { entityId: TEMPERATURES } },
    ]);
  });
  it("CARD-MISS-2: a sensor not found is not shown", async () => {
    const hass = fakeHass();
    delete (hass.entities as Record<string, unknown>)[TEMPERATURES];
    const { feature } = await mountHaFeature(hass, MONITORING);
    expect(buttons(feature).map((button) => text(one(button, "span")))).toEqual(
      ["Devices"]
    );
  });
  it("CARD-HAF-7: no option: no editor for it", () => {
    const element = customElements.get("ac-monitoring") as unknown as {
      getConfigElement?: unknown;
    };
    expect(element.getConfigElement).toBeUndefined();
  });
});

describe("CARD-HAF-8: the editor of hvac_modes", () => {
  const form = (editor: Element) => one<StandInForm>(editor, "ha-form");

  it("proposes the modes of the entity, all shown at first", async () => {
    const { editor } = await mountHaFeatureEditor(fakeHass(), MODES);
    expect(
      form(editor).schema[0].selector.select.options.map(
        (option: { value: string }) => option.value
      )
    ).toEqual(["off", "heat", "cool"]);
    expect(form(editor).data).toEqual({ hvac_modes: ["off", "heat", "cool"] });
  });
  it("sends the modes chosen, in their order; none chosen: the option is left out", async () => {
    const { editor, changes } = await mountHaFeatureEditor(fakeHass(), {
      ...MODES,
      hvac_modes: ["heat"],
    });
    form(editor).change({ hvac_modes: ["cool", "heat"] });
    form(editor).change({ hvac_modes: [] });
    expect(changes).toEqual([
      { ...MODES, hvac_modes: ["cool", "heat"] },
      MODES,
    ]);
  });
  it("is the editor of the mode bar only: the device line has none", () => {
    const element = customElements.get("ac-device") as unknown as {
      getConfigElement?: unknown;
    };
    expect(element.getConfigElement).toBeUndefined();
  });
});

describe("CARD-HAF-9: a wrong value, a key not known", () => {
  it.each([
    [{ ...MODES, hvac_modes: "heat" }],
    [{ ...MODES, hvac_modes: ["heat", 1] }],
  ])(
    "a wrong value is an error, which Home Assistant shows in the row: %j",
    async (config) => {
      await expect(mountHaFeature(fakeHass(), config)).rejects.toThrow();
    }
  );
  it.each([[DEVICE], [MODES], [MONITORING]])(
    "a key it does not know is not an error: %j",
    async (config) => {
      const { feature } = await mountHaFeature(fakeHass(), {
        ...config,
        view_layout: { position: "main" },
      });
      expect(feature.shadowRoot?.children.length).toBeGreaterThan(0);
    }
  );
});
