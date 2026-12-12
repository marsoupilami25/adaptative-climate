// The card as a whole (CARD-GEN, CARD-DIAL, CARD-LOOK, CARD-PHASE, CARD-MISS),
// UIX (CARD-LOOK-8) and Expander Card (CARD-LOOK-9).

import { mdiWeatherCloudy } from "../../../frontend/node_modules/@mdi/js/mdi.js";
import { acEntity, AC, fakeHass, FAN, RANGE, SWING, TARGET } from "../fakes";
import { all, mountCard, one, settle, text } from "./harness";

describe("CARD-GEN-1, CARD-GEN-2: the entity", () => {
  it("CARD-GEN-1: another entity gives a message", async () => {
    const { card } = await mountCard(fakeHass(), {
      entity: "climate.radiator",
    });
    expect(text(one(card, ".warning"))).toContain(
      "is not an Adaptative Climate entity"
    );
  });
  it("CARD-GEN-2: an entity that does not exist gives a message", async () => {
    const { card } = await mountCard(fakeHass(), { entity: "climate.nowhere" });
    expect(text(one(card, ".warning"))).toContain("Entity not available");
  });
});

describe("CARD-DIAL-1: the header and the dial of the thermostat card", () => {
  it("shows the title, and the ⋮ button opens the details of the entity", async () => {
    const { card, events } = await mountCard(fakeHass(), { name: "My room" });
    expect(text(one(card, ".title")).trim()).toBe("My room");
    one(card, "ha-icon-button.more-info").click();
    expect(events).toContainEqual({
      type: "hass-more-info",
      detail: { entityId: AC },
    });
    expect(all(card, "ac-ha-state-control-climate-temperature")).toHaveLength(
      1
    );
  });
});

describe("CARD-PHASE-1 to 4: the handle of the phase", () => {
  const rangeEntity = (phase: string | null, outside_rest = false) =>
    acEntity("heat_cool", {
      supported_features: RANGE,
      target_temp_low: 19,
      target_temp_high: 24,
      phase,
      outside_rest,
    });
  it("CARD-PHASE-1, CARD-PHASE-2: the handle of the current phase is inverted, the other one is not", async () => {
    const { card } = await mountCard(fakeHass(rangeEntity("cool")), {});
    expect(all(card, ".target.emphasis-high")).toHaveLength(1);
    expect(all(card, ".target-border.emphasis-high")).toHaveLength(1);
    expect(all(card, ".emphasis-low")).toHaveLength(0);
  });
  it("CARD-PHASE-3: without phase, no handle is inverted", async () => {
    const { card } = await mountCard(fakeHass(rangeEntity(null)), {});
    expect(all(card, "[class*=emphasis]")).toHaveLength(0);
  });
  it("CARD-PHASE-4: at rest, no handle is inverted", async () => {
    const { card } = await mountCard(fakeHass(rangeEntity("cool", true)), {});
    expect(all(card, "[class*=emphasis]")).toHaveLength(0);
  });
});

describe("CARD-DIAL-5: the outside temperature in the dial", () => {
  const outside = (attributes: Record<string, unknown> = {}) =>
    acEntity("heat", { outside_temperature: 12, ...attributes });
  it("on a line of its own, just above the state, with a cloud", async () => {
    const { card } = await mountCard(
      fakeHass(outside({ current_humidity: 45 })),
      {}
    );
    const [line, label] = Array.from(one(card, ".info .top").children);
    expect(line.classList.contains("outside-temperature")).toBe(true);
    expect(label.classList.contains("label")).toBe(true);
    expect(text(line)).toContain("12");
    expect(one(line, "ha-svg-icon").getAttribute("data-path")).toBe(
      mdiWeatherCloudy
    );
    // The line under the target keeps the room only
    const secondary = one(card, ".info .secondary");
    expect(all(secondary, ".current-humidity")).toHaveLength(1);
    expect(all(secondary, ".outside-temperature")).toHaveLength(0);
  });
  it("the state, the target and the line under it keep their place", async () => {
    const top = async (entity: ReturnType<typeof acEntity>) => {
      const { card } = await mountCard(fakeHass(entity), {});
      return one(card, "ac-ha-big-number").getBoundingClientRect().top;
    };
    expect(await top(outside())).toBe(await top(acEntity("heat")));
  });
  it("smaller on a small dial", async () => {
    const size = async (width: number) => {
      const { card } = await mountCard(fakeHass(outside()), {}, { width });
      const dial = one(card, ".container");
      // The size class comes with the first resize of the dial
      for (let frame = 0; frame < 20 && dial.classList.length < 2; frame++) {
        // eslint-disable-next-line no-await-in-loop
        await settle(card);
      }
      return parseFloat(
        getComputedStyle(one(card, ".outside-temperature")).fontSize
      );
    };
    // 12 px, or less when it does not fit (CARD-DIAL-6)
    expect(await size(220)).toBeLessThanOrEqual(12);
    expect(await size(500)).toBeGreaterThan(12);
  });
  it("also with the current temperature in large and two targets", async () => {
    const { card } = await mountCard(
      fakeHass(
        outside({
          state: "heat_cool",
          supported_features: RANGE,
          target_temp_low: 19,
          target_temp_high: 24,
          current_humidity: 45,
        })
      ),
      { show_current_as_primary: true }
    );
    expect(all(card, ".outside-temperature")).toHaveLength(1);
    // CARD-DIAL-4: the humidity is not shown
    expect(all(card, ".current-humidity")).toHaveLength(0);
  });
  it("hidden with show_outside_temperature off", async () => {
    const { card } = await mountCard(fakeHass(outside()), {
      show_outside_temperature: false,
    });
    expect(all(card, ".outside-temperature, .info .top")).toHaveLength(0);
  });
  it("nothing without an outside temperature", async () => {
    const { card } = await mountCard(fakeHass(acEntity("heat")), {});
    expect(all(card, ".outside-temperature, .info .top")).toHaveLength(0);
  });
});

describe("CARD-DIAL-6: the lines of the dial stay whole", () => {
  // The width inside the ring (radius 145 in 320, less its handle) at the
  // height of a line
  const roomInsideRing = (card: Element, line: Element): number => {
    const ring = one(
      card,
      "ac-ha-control-circular-slider"
    ).getBoundingClientRect();
    const radius = (ring.width * 131) / 320;
    const center = ring.top + ring.height / 2;
    const box = line.getBoundingClientRect();
    const margin =
      (box.height - parseFloat(getComputedStyle(line).fontSize)) / 2;
    const away = Math.max(
      Math.abs(box.top + margin - center),
      Math.abs(box.bottom - margin - center)
    );
    return 2 * Math.sqrt(radius * radius - away * away);
  };
  it("inside the ring, smaller when they do not fit", async () => {
    for (const width of [500, 300, 250]) {
      // eslint-disable-next-line no-await-in-loop
      const { card } = await mountCard(
        fakeHass(
          acEntity("heat", {
            current_humidity: 100,
            outside_temperature: -12.5,
          })
        ),
        {},
        { width }
      );
      for (const line of all(card, ".info .secondary, .outside-temperature")) {
        expect(line.scrollWidth).toBeLessThanOrEqual(line.clientWidth);
        expect(line.getBoundingClientRect().width).toBeLessThanOrEqual(
          roomInsideRing(card, line)
        );
      }
    }
  });
  it("the size of Home Assistant when they fit", async () => {
    const { card } = await mountCard(fakeHass(acEntity("heat")), {});
    expect(one(card, ".info .secondary").style.fontSize).toBe("");
  });
});

describe("CARD-DIAL-2: a mode without a target", () => {
  it("shows its state smaller than the thermostat card, centered", async () => {
    const { card } = await mountCard(
      fakeHass(
        acEntity("fan_only", { supported_features: 0, temperature: undefined })
      ),
      {}
    );
    const state = one(card, ".primary-state");
    const style = getComputedStyle(state);
    expect(parseFloat(style.fontSize)).toBeLessThan(36);
    expect(style.textAlign).toBe("center");
  });
});

describe("CARD-MISS-1: the entity unavailable", () => {
  it("greys out the mode bar, and still shows the monitoring", async () => {
    const hass = fakeHass(acEntity("unavailable", { active_entity_id: null }), {
      sources: "on",
    });
    const { card } = await mountCard(hass, {
      features: [{ type: "ac-hvac-modes" }],
    });
    expect(
      one(card, "ac-ha-control-select").hasAttribute("disabled") ||
        (one(card, "ac-ha-control-select") as unknown as { disabled: boolean })
          .disabled
    ).toBe(true);
    expect(
      all(card, "ac-monitoring-indicators ha-icon-button.on")
    ).toHaveLength(1);
  });
});

describe("CARD-LOOK-1, CARD-LOOK-5 to 7: the features under the dial", () => {
  const lists = {
    supported_features: TARGET | FAN | SWING,
    fan_modes: ["auto", "low"],
    swing_modes: ["on", "off"],
  };
  const features = [
    { type: "ac-fan-modes" as const },
    { type: "ac-device" as const },
    { type: "ac-swing-modes" as const },
  ];
  it("CARD-LOOK-1: in the order of the configuration", async () => {
    const { card } = await mountCard(fakeHass(acEntity("heat", lists)), {
      features,
    });
    const order = all(card, "ac-list-feature, ac-device-feature").map(
      (element) => element.localName
    );
    expect(order).toEqual([
      "ac-list-feature",
      "ac-device-feature",
      "ac-list-feature",
    ]);
  });
  const two = [
    { type: "ac-fan-modes" as const },
    { type: "ac-swing-modes" as const },
  ];
  it("CARD-LOOK-6: two lists share a row when the height is automatic", async () => {
    const { card } = await mountCard(
      fakeHass(acEntity("heat", lists)),
      { features: two },
      { width: 500 }
    );
    expect(all(card, ".cell.half")).toHaveLength(2);
  });
  it("CARD-LOOK-5: each list on its own row when the card has room in height", async () => {
    const { card } = await mountCard(
      fakeHass(acEntity("heat", lists)),
      { features: two },
      { width: 500, height: 900, layout: "grid" }
    );
    expect(all(card, ".cell.half")).toHaveLength(0);
  });
  it("CARD-LOOK-6: two lists share a row when the card has no room in height", async () => {
    const { card } = await mountCard(
      fakeHass(acEntity("heat", lists)),
      { features: two },
      { width: 500, height: 420, layout: "grid" }
    );
    expect(all(card, ".cell.half")).toHaveLength(2);
  });
  it("CARD-LOOK-7: each list on its own row when the card is too narrow", async () => {
    const { card } = await mountCard(
      fakeHass(acEntity("heat", lists)),
      { features: two },
      { width: 250 }
    );
    expect(all(card, ".cell.half")).toHaveLength(0);
  });
});

describe("CARD_ARCHITECTURE.md CARD-ARCH-12: the grid size the card asks for", () => {
  const lists = {
    supported_features: TARGET | FAN | SWING,
    fan_modes: ["auto", "low"],
    swing_modes: ["on", "off"],
  };
  const gridOptions = (card: HTMLElement) =>
    (card as unknown as { getGridOptions(): unknown }).getGridOptions();
  it.each([
    ["no feature", [], 5, 2],
    [
      "two lists: one row",
      [{ type: "ac-fan-modes" }, { type: "ac-swing-modes" }],
      6,
      3,
    ],
    [
      "the device line and two lists: two rows",
      [
        { type: "ac-device" },
        { type: "ac-fan-modes" },
        { type: "ac-swing-modes" },
      ],
      7,
      4,
    ],
  ])(
    "counts the lists two per row: %s",
    async (_why, features, rows, minRows) => {
      const { card } = await mountCard(fakeHass(acEntity("heat", lists)), {
        features: features as never,
      });
      expect(gridOptions(card)).toEqual({
        columns: 12,
        rows,
        min_columns: 6,
        min_rows: minRows,
      });
    }
  );
});

describe("CARD-LOOK-8: what UIX needs from the card (CARD_ARCHITECTURE.md CARD-ARCH-15)", () => {
  const uix = { style: ".title { font-weight: bold; }" };
  /** As UIX finds it inside another card: from ha-card up to the card that holds it, then its config or _config. */
  const foundByUix = (card: HTMLElement) => {
    const haCard = [...card.shadowRoot!.children].find(
      (element) => element.localName === "ha-card"
    );
    const holder = (haCard?.parentNode as ShadowRoot | undefined)?.host as
      { config?: unknown; _config?: unknown } | undefined;
    return holder?.config ?? holder?._config;
  };
  it("ha-card at the root of its shadow root, and its whole configuration, uix key included", async () => {
    const { card } = await mountCard(fakeHass(), { uix });
    expect(foundByUix(card)).toMatchObject({ entity: AC, uix });
  });
  it("the new configuration after a change", async () => {
    const { card } = await mountCard(fakeHass(), { uix });
    const changed = { style: ".title { font-style: italic; }" };
    (card as unknown as { setConfig(config: unknown): void }).setConfig({
      type: "custom:adaptative-climate-card",
      entity: AC,
      uix: changed,
    });
    await settle(card);
    expect(foundByUix(card)).toMatchObject({ uix: changed });
  });
  it("its editor keeps the uix key when the features change", async () => {
    const editor = document.createElement("adaptative-climate-card-editor");
    const config = { type: "custom:adaptative-climate-card", entity: AC, uix };
    editor.setConfig(config);
    editor.hass = fakeHass();
    const changes: unknown[] = [];
    editor.addEventListener("config-changed", (event) =>
      changes.push((event as CustomEvent).detail.config)
    );
    document.body.replaceChildren(editor);
    await settle(editor);
    one(editor, "ac-features-editor").dispatchEvent(
      new CustomEvent("features-changed", {
        detail: { features: [{ type: "ac-device" }] },
      })
    );
    expect(changes).toEqual([{ ...config, features: [{ type: "ac-device" }] }]);
  });
});

describe("CARD-LOOK-9: inside Expander Card (CARD_ARCHITECTURE.md CARD-ARCH-16)", () => {
  const dial = (card: HTMLElement) =>
    one(card, "ac-ha-state-control-climate-temperature");
  it("shows the card with the key disabled that Expander Card adds", async () => {
    const { card } = await mountCard(fakeHass(), {
      disabled: true,
      features: [{ type: "ac-hvac-modes" }],
    });
    expect(all(card, ".warning")).toHaveLength(0);
    expect(all(card, "ac-ha-state-control-climate-temperature")).toHaveLength(
      1
    );
    expect(dial(card).style.maxWidth).not.toBe("");
  });
  it("out of the page while closed, back when it opens: the current state, at its size", async () => {
    const { root, card } = await mountCard(fakeHass(acEntity("heat")), {
      disabled: false,
      features: [{ type: "ac-hvac-modes" }],
    });
    const size = dial(card).style.maxWidth;
    expect(size).not.toBe("");
    // Closed: hui-card takes the card out of the page, and keeps giving it hass
    card.remove();
    card.hass = fakeHass(acEntity("cool"));
    await settle(card);
    // Opened: back in the page
    root.appendChild(card);
    await settle(card);
    expect(one(card, "ac-ha-control-select .option.selected").id).toBe(
      "option-cool"
    );
    expect(dial(card).style.maxWidth).toBe(size);
  });
});

describe("CARD-MISS-2: an attribute missing", () => {
  it("hides what it feeds, and nothing breaks", async () => {
    const bare = acEntity("heat");
    for (const name of [
      "active_entity_id",
      "mode_entity_ids",
      "unavailable_modes",
      "foreign_modes",
      "phase",
    ]) {
      delete (bare.attributes as unknown as Record<string, unknown>)[name];
    }
    const { card } = await mountCard(fakeHass(bare), {
      features: [{ type: "ac-device" }, { type: "ac-hvac-modes" }],
    });
    expect(
      all(card, "ac-device-feature .name, ac-device-feature .status")
    ).toHaveLength(0);
    expect(one(card, "#option-heat").title).toBe("state:heat");
  });
});
