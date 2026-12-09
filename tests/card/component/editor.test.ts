// The visual editor of the card (CARD_SPEC.md §8: CARD-CONF-4, 5), and how
// it gets ha-form (CARD_ARCHITECTURE.md CARD-ARCH-9).

import { checkConfig } from "../../../frontend/src/ac/config";
import { AC, acEntity, fakeHass } from "../fakes";
import {
  all,
  fakeCardHelpers,
  type MountedEditor,
  mountEditor,
  one,
  settle,
  type StandInForm,
} from "./harness";

/** The form of the options of the card. */
const optionsForm = (editor: HTMLElement) =>
  editor.shadowRoot!.querySelector("ha-form") as unknown as StandInForm;
const featuresEditor = (editor: HTMLElement) =>
  one(editor, "ac-features-editor").shadowRoot!;
/** The form that adds a feature, if any. */
const addForm = (editor: HTMLElement) =>
  featuresEditor(editor).querySelector(
    "ha-form:not(.options)"
  ) as unknown as StandInForm | null;
/** The form of the options of the open feature, if any. */
const featureForm = (editor: HTMLElement) =>
  featuresEditor(editor).querySelector(
    "ha-form.options"
  ) as unknown as StandInForm | null;
const rows = (editor: HTMLElement) => [
  ...featuresEditor(editor).querySelectorAll(".feature"),
];
/** The button `label` of the feature at `index`. */
const button = (editor: HTMLElement, index: number, label: string) =>
  rows(editor)[index].querySelector(`ha-icon-button[title="${label}"]`) as
    (HTMLElement & { disabled: boolean }) | null;
const lastFeatures = ({ changes }: MountedEditor) =>
  changes[changes.length - 1].features;

async function press(
  editor: HTMLElement,
  index: number,
  label: string
): Promise<void> {
  button(editor, index, label)!.click();
  await settle(editor);
}

async function change(
  editor: HTMLElement,
  form: StandInForm,
  changes: Record<string, unknown>
): Promise<void> {
  form.change(changes);
  await settle(editor);
}

// First in the file: each test file has its own page, without ha-form
describe("CARD_ARCHITECTURE.md CARD-ARCH-9: ha-form loaded before the editor shows", () => {
  it("asks the frontend for the editor of the thermostat card when the page has no ha-form, and only then", async () => {
    expect(customElements.get("ha-form")).toBeUndefined();
    const { created } = fakeCardHelpers();
    const card = customElements.get("adaptative-climate-card") as unknown as {
      getConfigElement(): Promise<HTMLElement>;
    };
    const editor = await card.getConfigElement();
    expect(editor.localName).toBe("adaptative-climate-card-editor");
    expect(created).toEqual([{ type: "thermostat", entity: "climate.loader" }]);
    expect(customElements.get("ha-form")).toBeDefined();
    await card.getConfigElement();
    expect(created).toHaveLength(1);
  });
});

describe("CARD-CONF-4: the editor sets every option", () => {
  it("the options of the card, with their texts and their defaults", async () => {
    const { editor } = await mountEditor(fakeHass(), {});
    const form = optionsForm(editor);
    expect(form.schema.map((item) => item.name)).toEqual([
      "entity",
      "name",
      "monitoring",
      "show_current_as_primary",
      "show_outside_temperature",
    ]);
    expect(form.schema.map((item) => form.computeLabel(item))).toEqual([
      "Entity",
      "Name",
      "Monitoring",
      "Current temperature in large",
      "Outside temperature",
    ]);
    expect(form.schema[0]).toMatchObject({
      required: true,
      selector: {
        entity: {
          filter: { integration: "adaptative_climate", domain: "climate" },
        },
      },
    });
    expect(form.schema[2].selector.select.options).toEqual([
      { value: "always", label: "Always" },
      { value: "compact", label: "Compact (a dot)" },
      { value: "errors", label: "Only the problems" },
      { value: "hidden", label: "Hidden" },
    ]);
    expect(form.data).toEqual({
      type: "custom:adaptative-climate-card",
      entity: AC,
      monitoring: "always",
      show_current_as_primary: false,
      show_outside_temperature: true,
    });
  });
});

describe("CARD-CONF-5: the editor and the YAML give the same configuration", () => {
  it("an option set is the key of the YAML, and an option emptied is removed", async () => {
    const mounted = await mountEditor(fakeHass(), { name: "Room" });
    await change(mounted.editor, optionsForm(mounted.editor), {
      name: "",
      monitoring: "compact",
    });
    const config = mounted.changes[0];
    expect(config).toEqual({
      type: "custom:adaptative-climate-card",
      entity: AC,
      monitoring: "compact",
      show_current_as_primary: false,
      show_outside_temperature: true,
    });
    expect(checkConfig(config)).toEqual(config);
  });
  it("the features set are those of the YAML", async () => {
    const mounted = await mountEditor(fakeHass(), {});
    await change(mounted.editor, addForm(mounted.editor)!, {
      add: "ac-hvac-modes",
    });
    await change(mounted.editor, addForm(mounted.editor)!, {
      add: "ac-fan-modes",
    });
    await press(mounted.editor, 1, "Options");
    await change(mounted.editor, featureForm(mounted.editor)!, {
      style: "icons",
    });
    const config = mounted.changes[mounted.changes.length - 1];
    expect(config.features).toEqual([
      { type: "ac-hvac-modes" },
      { type: "ac-fan-modes", style: "icons" },
    ]);
    expect(checkConfig(config)).toEqual(config);
  });
});

describe("CARD-CONF-4: the features in the editor", () => {
  it("proposes the features not added yet, in the order of the spec, each once", async () => {
    const { editor } = await mountEditor(fakeHass(), {
      features: [{ type: "ac-fan-modes" }, { type: "ac-device" }],
    });
    expect(addForm(editor)!.schema[0].selector.select.options).toEqual([
      { value: "ac-hvac-modes", label: "Modes" },
      { value: "ac-preset-modes", label: "Presets" },
      { value: "ac-swing-modes", label: "Swing" },
      { value: "ac-swing-horizontal-modes", label: "Horizontal swing" },
      { value: "ac-target-humidity", label: "Target humidity" },
    ]);
  });
  it("proposes nothing when every feature is added", async () => {
    const features = [
      "ac-device",
      "ac-hvac-modes",
      "ac-preset-modes",
      "ac-fan-modes",
      "ac-swing-modes",
      "ac-swing-horizontal-modes",
      "ac-target-humidity",
    ];
    const { editor } = await mountEditor(fakeHass(), {
      features: features.map((type) => ({ type })) as never,
    });
    expect(addForm(editor)).toBeNull();
    expect(rows(editor)).toHaveLength(features.length);
  });
  it("adds a feature at the end", async () => {
    const mounted = await mountEditor(fakeHass(), {
      features: [{ type: "ac-fan-modes" }],
    });
    await change(mounted.editor, addForm(mounted.editor)!, {
      add: "ac-device",
    });
    expect(lastFeatures(mounted)).toEqual([
      { type: "ac-fan-modes" },
      { type: "ac-device" },
    ]);
    expect(
      rows(mounted.editor).map((row) => row.querySelector(".name")!.textContent)
    ).toEqual(["Fan", "Device line"]);
  });
  it("removes a feature", async () => {
    const mounted = await mountEditor(fakeHass(), {
      features: [{ type: "ac-fan-modes" }, { type: "ac-device" }],
    });
    await press(mounted.editor, 0, "Remove");
    expect(lastFeatures(mounted)).toEqual([{ type: "ac-device" }]);
  });
  it("orders the features: up and down, not past the ends", async () => {
    const mounted = await mountEditor(fakeHass(), {
      features: [
        { type: "ac-fan-modes" },
        { type: "ac-device" },
        { type: "ac-swing-modes" },
      ],
    });
    expect(button(mounted.editor, 0, "Move up")!.disabled).toBe(true);
    expect(button(mounted.editor, 2, "Move down")!.disabled).toBe(true);
    await press(mounted.editor, 1, "Move up");
    expect(lastFeatures(mounted)).toEqual([
      { type: "ac-device" },
      { type: "ac-fan-modes" },
      { type: "ac-swing-modes" },
    ]);
    await press(mounted.editor, 1, "Move down");
    expect(lastFeatures(mounted)).toEqual([
      { type: "ac-device" },
      { type: "ac-swing-modes" },
      { type: "ac-fan-modes" },
    ]);
  });
  it("the options stay open on the feature moved", async () => {
    const { editor } = await mountEditor(fakeHass(), {
      features: [{ type: "ac-fan-modes" }, { type: "ac-device" }],
    });
    await press(editor, 0, "Options");
    await press(editor, 0, "Move down");
    expect(featureForm(editor)!.data).toEqual({
      type: "ac-fan-modes",
      style: "dropdown",
    });
    expect(featureForm(editor)!.previousElementSibling).toBe(rows(editor)[1]);
  });
});

describe("CARD-CONF-4, CARD-CONF-2: the options of a feature", () => {
  it("the device line has none", async () => {
    const { editor } = await mountEditor(fakeHass(), {
      features: [{ type: "ac-device" }],
    });
    expect(button(editor, 0, "Options")).toBeNull();
  });
  it("open and closed by their button", async () => {
    const { editor } = await mountEditor(fakeHass(), {
      features: [{ type: "ac-fan-modes" }],
    });
    expect(featureForm(editor)).toBeNull();
    await press(editor, 0, "Options");
    expect(featureForm(editor)).not.toBeNull();
    await press(editor, 0, "Options");
    expect(featureForm(editor)).toBeNull();
  });
  it.each([
    ["ac-fan-modes", ["dropdown", "List"], ["icons", "Icons"]],
    ["ac-target-humidity", ["slider", "Slider"], ["buttons", "Buttons"]],
  ])(
    "%s: its style, the default first",
    async (type, [first, firstLabel], [second, secondLabel]) => {
      const mounted = await mountEditor(fakeHass(), {
        features: [{ type } as never],
      });
      await press(mounted.editor, 0, "Options");
      const form = featureForm(mounted.editor)!;
      expect(form.computeLabel(form.schema[0])).toBe("Style");
      expect(form.schema[0].selector.select.options).toEqual([
        { value: first, label: firstLabel },
        { value: second, label: secondLabel },
      ]);
      expect(form.data).toEqual({ type, style: first });
      await change(mounted.editor, form, { style: second });
      expect(lastFeatures(mounted)).toEqual([{ type, style: second }]);
    }
  );
  it("ac-hvac-modes: the modes of the AC entity, in its order, all by default", async () => {
    const mounted = await mountEditor(
      fakeHass(acEntity("heat", { hvac_modes: ["off", "heat", "cool"] })),
      { features: [{ type: "ac-hvac-modes" }] }
    );
    await press(mounted.editor, 0, "Options");
    const form = featureForm(mounted.editor)!;
    expect(form.computeLabel(form.schema[0])).toBe("Modes shown");
    expect(form.schema[0].selector.select).toMatchObject({
      multiple: true,
      reorder: true,
      options: [
        { value: "off", label: "state:off" },
        { value: "heat", label: "state:heat" },
        { value: "cool", label: "state:cool" },
      ],
    });
    expect(form.data).toEqual({ hvac_modes: ["off", "heat", "cool"] });
    await change(mounted.editor, form, { hvac_modes: ["cool", "off"] });
    expect(lastFeatures(mounted)).toEqual([
      { type: "ac-hvac-modes", hvac_modes: ["cool", "off"] },
    ]);
    // None chosen: the key is removed, all the modes are shown
    await change(mounted.editor, featureForm(mounted.editor)!, {
      hvac_modes: [],
    });
    expect(lastFeatures(mounted)).toEqual([{ type: "ac-hvac-modes" }]);
  });
  it("ac-hvac-modes: every mode, by its name, when the entity does not exist", async () => {
    const { editor } = await mountEditor(fakeHass(), {
      entity: "climate.nowhere",
      features: [{ type: "ac-hvac-modes" }],
    });
    await press(editor, 0, "Options");
    const form = featureForm(editor)!;
    expect(
      form.schema[0].selector.select.options.map(
        (option: { label: string }) => option.label
      )
    ).toEqual(["off", "heat", "cool", "heat_cool", "auto", "dry", "fan_only"]);
    expect(form.data).toEqual({ hvac_modes: [] });
  });
});

describe("CARD-CONF-4: the editor without its data", () => {
  it("shows nothing before it has hass and a configuration", async () => {
    fakeCardHelpers();
    const card = customElements.get("adaptative-climate-card") as unknown as {
      getConfigElement(): Promise<
        HTMLElement & { updateComplete: Promise<unknown> }
      >;
    };
    const editor = await card.getConfigElement();
    document.body.replaceChildren(editor);
    await editor.updateComplete;
    expect(all(editor, "ha-form, ac-features-editor")).toHaveLength(0);
  });
});
