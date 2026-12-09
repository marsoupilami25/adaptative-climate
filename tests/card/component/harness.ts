// The bench of the component tests (CARD_TESTS.md): the card in a page, with
// what the frontend of Home Assistant gives it.
// - The contexts the copied dial consumes: answered as the frontend does, by
//   the "context-request" protocol, with the same keys (CARD-ARCH-6).
// - The elements of Home Assistant used as is (ha-card, ha-icon-button,
//   ha-svg-icon, and ha-control-button, ha-control-button-group of the HA
//   features): small stand-ins, defined only when the page has none.
// - The HA features: in a row, as a card of Home Assistant makes them.
// - ha-form, for the editor: a stand-in, loaded as the frontend loads it.

import "../../../frontend/src/index";
import type { AdaptativeClimateCardConfig } from "../../../frontend/src/ac/config";
import type { HomeAssistant } from "../../../frontend/src/ha/types";

class StandInCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" }).innerHTML = "<slot></slot>";
  }
}

// Sized as in Home Assistant: the width of a line of the dial counts its icons.
class StandInSvgIcon extends HTMLElement {
  connectedCallback(): void {
    this.style.display = "inline-flex";
    this.style.width = "var(--mdc-icon-size, 24px)";
    this.style.height = "var(--mdc-icon-size, 24px)";
  }
  set path(value: string) {
    this.setAttribute("data-path", value);
  }
  get path(): string {
    return this.getAttribute("data-path") ?? "";
  }
}

class StandInIconButton extends HTMLElement {
  set path(value: string) {
    this.setAttribute("data-path", value);
  }
  get path(): string {
    return this.getAttribute("data-path") ?? "";
  }
  set label(value: string) {
    this.setAttribute("title", value);
  }
  get label(): string {
    return this.getAttribute("title") ?? "";
  }
  set disabled(value: boolean) {
    this.toggleAttribute("disabled", value);
  }
  get disabled(): boolean {
    return this.hasAttribute("disabled");
  }
}

// The buttons of the features of Home Assistant, used as is by the HA feature
// ac-monitoring (CARD-ARCH-20): `label` is the tooltip, the content a slot.
// Their layout is the one of Home Assistant: a flex button, its content
// centered and clipped; the group shares its width between its buttons.
class StandInControlButton extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" }).innerHTML = `<style>
        :host { display: block; }
        .button { display: flex; align-items: center; justify-content: center; width: 100%; height: 100%;
          box-sizing: border-box; padding: var(--control-button-padding, 8px); overflow: hidden; }
      </style><div class="button"><slot></slot></div>`;
  }
  set label(value: string) {
    this.setAttribute("title", value);
  }
  get label(): string {
    return this.getAttribute("title") ?? "";
  }
}

class StandInControlButtonGroup extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" }).innerHTML = `<style>
        :host { display: block; height: var(--control-button-group-thickness, 40px); }
        .container { display: flex; width: 100%; height: 100%; }
        ::slotted(*) { flex: 1; height: 100%; width: 100%; }
        ::slotted(*:not(:last-child)) { margin-inline-end: var(--control-button-group-spacing, 12px); }
      </style><div class="container"><slot></slot></div>`;
  }
}

for (const [name, element] of [
  ["ha-card", StandInCard],
  ["ha-svg-icon", StandInSvgIcon],
  ["ha-icon-button", StandInIconButton],
  ["ha-control-button", StandInControlButton],
  ["ha-control-button-group", StandInControlButtonGroup],
] as const) {
  if (!customElements.get(name)) {
    customElements.define(name, element);
  }
}

/**
 * A stand-in of ha-form, for the editor: it keeps what the editor gives it.
 * `change` is a change by the user: ha-form sends its whole data, changed.
 * Not defined here: the editor loads it as from the frontend (fakeCardHelpers).
 */
export class StandInForm extends HTMLElement {
  declare hass: HomeAssistant;
  declare data: Record<string, unknown>;
  declare schema: {
    name: string;
    required?: boolean;
    selector: Record<string, any>;
  }[];
  declare computeLabel: (item: { name: string }) => string;

  change(changes: Record<string, unknown>): void {
    this.dispatchEvent(
      new CustomEvent("value-changed", {
        detail: { value: { ...this.data, ...changes } },
      })
    );
  }
}

/**
 * The card helpers of the frontend (window.loadCardHelpers). The editor of
 * the thermostat card defines ha-form, as it imports it in the frontend
 * (CARD-ARCH-9). `created` records the cards asked for.
 */
export function fakeCardHelpers(): { created: unknown[] } {
  const created: unknown[] = [];
  (window as unknown as { loadCardHelpers: unknown }).loadCardHelpers =
    async () => ({
      createCardElement: (config: unknown) => {
        created.push(config);
        return {
          constructor: {
            getConfigElement: async () => {
              if (!customElements.get("ha-form")) {
                customElements.define("ha-form", StandInForm);
              }
              return document.createElement("hui-thermostat-card-editor");
            },
          },
        };
      },
    });
  return { created };
}

export interface MountedEditor {
  editor: HTMLElement & {
    setConfig(config: unknown): void;
    hass?: HomeAssistant;
  };
  changes: Record<string, unknown>[];
}

/** The editor of the card in a page, as the frontend opens it (getConfigElement); `changes` records the configurations it sends. */
export async function mountEditor(
  hass: HomeAssistant,
  config: Partial<AdaptativeClimateCardConfig> & Record<string, unknown>
): Promise<MountedEditor> {
  fakeCardHelpers();
  const card = customElements.get("adaptative-climate-card") as unknown as {
    getConfigElement(): Promise<HTMLElement>;
  };
  const editor = (await card.getConfigElement()) as MountedEditor["editor"];
  editor.setConfig({
    type: "custom:adaptative-climate-card",
    entity: "climate.living_room",
    ...config,
  });
  editor.hass = hass;
  const changes: MountedEditor["changes"] = [];
  editor.addEventListener("config-changed", (event) =>
    changes.push((event as CustomEvent).detail.config)
  );
  document.body.replaceChildren(editor);
  await settle(editor);
  return { editor, changes };
}

interface ContextRequest extends Event {
  context: unknown;
  callback: (value: unknown, unsubscribe?: () => void) => void;
}

/** The values of the four contexts, from `hass`, as the frontend provides them. */
function contexts(hass: HomeAssistant): Record<string, unknown> {
  return {
    hassApi: { callService: hass.callService, callWS: hass.callWS },
    hassConfig: { config: hass.config },
    hassFormatters: {
      formatEntityState: hass.formatEntityState,
      formatEntityAttributeValue: hass.formatEntityAttributeValue,
      formatEntityAttributeName: hass.formatEntityAttributeName,
      formatEntityName: hass.formatEntityName,
    },
    hassInternationalization: {
      language: hass.language,
      locale: hass.locale,
      localize: hass.localize,
    },
  };
}

export interface Mounted {
  root: HTMLElement;
  card: HTMLElement & {
    hass?: HomeAssistant;
    layout?: string;
    updateComplete: Promise<boolean>;
  };
  events: { type: string; detail: unknown }[];
}

/** The card in a page, `width` px wide (and `height` px high when given). */
export async function mountCard(
  hass: HomeAssistant,
  config: Partial<AdaptativeClimateCardConfig> & Record<string, unknown>, // with the keys of the dashboard (uix...)
  size: { width?: number; height?: number; layout?: string } = {}
): Promise<Mounted> {
  document.body.innerHTML = "";
  const root = document.createElement("div");
  root.style.width = `${size.width ?? 500}px`;
  if (size.height) {
    root.style.height = `${size.height}px`;
  }
  const values = contexts(hass);
  root.addEventListener("context-request", (event) => {
    const request = event as ContextRequest;
    const key = request.context as string;
    if (key in values) {
      event.stopPropagation();
      request.callback(values[key], () => undefined);
    }
  });
  const events: Mounted["events"] = [];
  for (const type of ["hass-more-info"]) {
    root.addEventListener(type, (event) =>
      events.push({ type, detail: (event as CustomEvent).detail })
    );
  }
  document.body.appendChild(root);
  const card = document.createElement(
    "adaptative-climate-card"
  ) as Mounted["card"];
  (card as unknown as { setConfig(config: unknown): void }).setConfig({
    type: "custom:adaptative-climate-card",
    entity: "climate.living_room",
    ...config,
  });
  card.layout = size.layout;
  card.hass = hass;
  root.appendChild(card);
  await settle(card);
  return { root, card, events };
}

export interface MountedFeature {
  root: HTMLElement;
  feature: HTMLElement & {
    hass?: HomeAssistant;
    updateComplete: Promise<boolean>;
  };
  events: { type: string; detail: unknown }[];
}

/**
 * An HA feature in a row of a card of Home Assistant, as `hui-card-feature`
 * makes it (CARD-ARCH-19): the element of the tag of its type, `setConfig`
 * (which may throw: Home Assistant then shows its error card), then `hass`,
 * `context` and `stateObj`. The row has the CSS variables of
 * `hui-card-features`, `width` px wide.
 */
export async function mountHaFeature(
  hass: HomeAssistant,
  config: { type: string } & Record<string, unknown>,
  options: { context?: Record<string, string>; width?: number } = {}
): Promise<MountedFeature> {
  document.body.innerHTML = "";
  const root = document.createElement("div");
  root.style.cssText = `width: ${options.width ?? 400}px; --feature-height: 42px; --feature-border-radius: 12px; --feature-button-spacing: 12px; --feature-color: blue;`;
  const events: MountedFeature["events"] = [];
  root.addEventListener("hass-more-info", (event) =>
    events.push({
      type: "hass-more-info",
      detail: (event as CustomEvent).detail,
    })
  );
  document.body.appendChild(root);
  const feature = document.createElement(
    config.type.replace(/^custom:/, "")
  ) as MountedFeature["feature"];
  (feature as unknown as { setConfig(config: unknown): void }).setConfig(
    config
  );
  const context = options.context ?? { entity_id: "climate.living_room" };
  Object.assign(feature, {
    hass,
    context,
    stateObj: context.entity_id ? hass.states[context.entity_id] : undefined,
  });
  root.appendChild(feature);
  await settle(feature);
  return { root, feature, events };
}

export interface MountedFeatureEditor {
  editor: HTMLElement & { setConfig(config: unknown): void };
  changes: Record<string, unknown>[];
}

/**
 * The editor of an HA feature, as the editor of a card of Home Assistant opens
 * it (getConfigElement, then `hass`, `context`, `setConfig`). `ha-form` is
 * loaded there (CARD-ARCH-21): its stand-in is defined. `changes` records the
 * configurations it sends.
 */
export async function mountHaFeatureEditor(
  hass: HomeAssistant,
  config: { type: string } & Record<string, unknown>,
  context: Record<string, string> = { entity_id: "climate.living_room" }
): Promise<MountedFeatureEditor> {
  if (!customElements.get("ha-form")) {
    customElements.define("ha-form", StandInForm);
  }
  const feature = customElements.get(
    config.type.replace(/^custom:/, "")
  ) as unknown as { getConfigElement(): HTMLElement | Promise<HTMLElement> };
  const editor =
    (await feature.getConfigElement()) as MountedFeatureEditor["editor"];
  Object.assign(editor, { hass, context });
  editor.setConfig(config);
  const changes: MountedFeatureEditor["changes"] = [];
  editor.addEventListener("config-changed", (event) =>
    changes.push((event as CustomEvent).detail.config)
  );
  document.body.replaceChildren(editor);
  await settle(editor);
  return { editor, changes };
}

/** Wait until the card and the elements inside it have rendered. */
export async function settle(element: Element): Promise<void> {
  // One round after the other: each render can create elements the next round waits for
  /* eslint-disable no-await-in-loop */
  for (let round = 0; round < 4; round++) {
    const pending = all(element, "*")
      .map(
        (el) =>
          (el as unknown as { updateComplete?: Promise<unknown> })
            .updateComplete
      )
      .filter(Boolean);
    await Promise.all([
      (element as unknown as { updateComplete?: Promise<unknown> })
        .updateComplete,
      ...pending,
    ]);
    await new Promise((resolve) => {
      requestAnimationFrame(() => resolve(undefined));
    });
  }
  /* eslint-enable no-await-in-loop */
}

/** The parent of an element, through the shadow roots: the host for the top of a shadow root. */
function composedParent(element: Element): Element | null {
  if (element.parentElement) {
    return element.parentElement;
  }
  const parent = element.parentNode;
  return parent instanceof ShadowRoot ? parent.host : null;
}

/** Whether `element` matches `parts`, compound selectors each a descendant of the one before, through the shadow roots. */
function matchesThrough(
  element: Element,
  parts: string[],
  root: Element | ShadowRoot | Document
): boolean {
  if (!element.matches(parts[parts.length - 1])) {
    return false;
  }
  let index = parts.length - 2;
  for (
    let node = composedParent(element);
    node && index >= 0;
    node = composedParent(node)
  ) {
    if (node.matches(parts[index])) {
      index--;
    }
    if (node === root) {
      break;
    }
  }
  return index < 0;
}

/**
 * Every element matching `selector`, through the shadow roots, in their
 * order. A descendant combinator crosses them: "ac-dropdown .trigger" is a
 * `.trigger` in the shadow root of `ac-dropdown`. Only descendant
 * combinators and lists ("a, b") are understood.
 */
export function all(
  root: Element | ShadowRoot | Document,
  selector: string
): Element[] {
  const elements: Element[] = [];
  const visit = (node: Element | ShadowRoot | Document) => {
    for (const child of node.querySelectorAll("*")) {
      elements.push(child);
      if (child.shadowRoot) {
        visit(child.shadowRoot);
      }
    }
  };
  if (root instanceof Element && root.shadowRoot) {
    visit(root.shadowRoot); // the shadow root of the root itself
  }
  visit(root);
  const alternatives = selector
    .split(",")
    .map((part) => part.trim().split(/\s+/));
  return [...new Set(elements)].filter((element) =>
    alternatives.some((parts) => matchesThrough(element, parts, root))
  );
}

/** The first element matching `selector`, through the shadow roots. */
export function one<T extends Element = HTMLElement>(
  root: Element | ShadowRoot | Document,
  selector: string
): T {
  const found = all(root, selector)[0];
  if (!found) {
    throw new Error(`No ${selector}`);
  }
  return found as T;
}

/** The text of an element, with the text of its shadow root. */
export function text(element: Element): string {
  // Trimmed, as shown: the templates put their text on its own line (Prettier)
  return (
    (element.shadowRoot?.textContent ?? "") + (element.textContent ?? "")
  ).trim();
}
