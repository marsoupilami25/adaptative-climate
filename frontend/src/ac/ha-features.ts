// The HA features (CARD-HAF-1 to CARD-HAF-10): features of the card that the cards of
// Home Assistant (tile...) show. Their entries for Home Assistant
// (CARD-ARCH-18), the wrappers of the device line and of the mode bar
// (CARD-ARCH-19), and the editor of the mode bar (CARD-ARCH-21).

import { css, html, LitElement, nothing } from "lit";
import { customElement, property, state } from "lit/decorators";
import type { HomeAssistant } from "../ha/types";
import {
  checkHaFeatureConfig,
  type HaFeatureConfig,
  type HaFeatureTag,
  type HaHvacModesFeatureConfig,
  type HvacModesFeatureConfig,
} from "./config";
import "./device-feature";
import type { AcClimateEntity } from "./entity";
import { hvacModesData, hvacModesSchema, withOptions } from "./features-editor";
import "./hvac-modes-feature";
import { localize } from "./localize";
import { isAcClimateEntity } from "./registry";

// `ac-monitoring` is in monitoring-feature.ts, which imports this module:
// index.ts imports both.

/** What a card of Home Assistant tells its features: its entity, or its area. */
export interface FeatureContext {
  entity_id?: string;
  area_id?: string;
}

/** An entry of `window.customCardFeatures`. */
export interface HaFeatureEntry {
  type: HaFeatureTag;
  name: string;
  isSupported: (hass: HomeAssistant, context: FeatureContext) => boolean;
  configurable?: boolean;
}

// For an AC entity only, in every card that takes features (CARD-HAF-2)
const isSupported = (hass: HomeAssistant, context: FeatureContext) =>
  isAcClimateEntity(hass, context.entity_id);

/** The HA features, named in English (CARD-HAF-10); only the mode bar has options. */
export const HA_FEATURES: HaFeatureEntry[] = [
  { type: "ac-device", name: "Adaptative Climate device", isSupported },
  {
    type: "ac-hvac-modes",
    name: "Adaptative Climate modes",
    isSupported,
    configurable: true,
  },
  { type: "ac-monitoring", name: "Adaptative Climate monitoring", isSupported },
];

/** What `hui-card-feature` gives a feature: `setConfig`, then `hass` and `context` (CARD-ARCH-19). */
export abstract class HaFeature<C extends HaFeatureConfig> extends LitElement {
  @property({ attribute: false }) public hass?: HomeAssistant;

  @property({ attribute: false }) public context?: FeatureContext;

  @state() protected _config?: C;

  protected abstract readonly _tag: HaFeatureTag;

  public setConfig(config: C): void {
    this._config = checkHaFeatureConfig<C>(this._tag, config);
  }

  protected get _stateObj(): AcClimateEntity | undefined {
    const entityId = this.context?.entity_id;
    return entityId
      ? (this.hass?.states[entityId] as AcClimateEntity | undefined)
      : undefined;
  }
}

/** The device line in a row (CARD-HAF-3). */
@customElement("ac-device")
export class AcDeviceHaFeature extends HaFeature<HaFeatureConfig> {
  protected readonly _tag = "ac-device";

  protected render() {
    const stateObj = this._stateObj;
    if (!this._config || !this.hass || !stateObj) {
      return nothing;
    }
    return html`<ac-device-feature
      .hass=${this.hass}
      .stateObj=${stateObj}
    ></ac-device-feature>`;
  }

  // Centered in the height of the row (CARD-HAF-3). The tile card clips only its
  // background: the bubble shows under the row, as in the card.
  static styles = css`
    :host {
      display: block;
      height: var(--feature-height, 42px);
    }
    ac-device-feature {
      height: 100%;
    }
  `;
}

/** The mode bar in a row (CARD-HAF-4). */
@customElement("ac-hvac-modes")
export class AcHvacModesHaFeature extends HaFeature<HaHvacModesFeatureConfig> {
  protected readonly _tag = "ac-hvac-modes";

  // The configuration of the mode bar of the card, made once per configuration
  private _barConfig: HvacModesFeatureConfig = { type: "ac-hvac-modes" };

  public static getConfigElement(): HTMLElement {
    return document.createElement("ac-hvac-modes-editor");
  }

  public setConfig(config: HaHvacModesFeatureConfig): void {
    super.setConfig(config);
    this._barConfig = {
      type: "ac-hvac-modes",
      hvac_modes: this._config?.hvac_modes,
    };
  }

  protected render() {
    const stateObj = this._stateObj;
    if (!this._config || !this.hass || !stateObj) {
      return nothing;
    }
    return html`<ac-hvac-modes-feature
      .hass=${this.hass}
      .stateObj=${stateObj}
      .config=${this._barConfig}
    ></ac-hvac-modes-feature>`;
  }
}

/** The editor of `hvac_modes` in the editor of Home Assistant (CARD-HAF-8, CARD-ARCH-21). */
@customElement("ac-hvac-modes-editor")
export class AcHvacModesEditor extends LitElement {
  @property({ attribute: false }) public hass?: HomeAssistant;

  @property({ attribute: false }) public context?: FeatureContext;

  @state() private _config?: HaHvacModesFeatureConfig;

  public setConfig(config: HaHvacModesFeatureConfig): void {
    this._config = config;
  }

  private get _stateObj(): AcClimateEntity | undefined {
    const entityId = this.context?.entity_id;
    return entityId
      ? (this.hass?.states[entityId] as AcClimateEntity | undefined)
      : undefined;
  }

  private _valueChanged(
    ev: CustomEvent<{ value: Record<string, unknown> }>
  ): void {
    ev.stopPropagation();
    const config = withOptions(this._config!, ev.detail.value);
    // The event of the editors of Home Assistant; its type is the one of the card editor
    this.dispatchEvent(
      new CustomEvent("config-changed", {
        detail: { config },
        bubbles: true,
        composed: true,
      })
    );
  }

  private _computeLabel = (item: { name: string }) =>
    localize(this.hass, `editor.${item.name}`);

  protected render() {
    if (!this.hass || !this._config) {
      return nothing;
    }
    const stateObj = this._stateObj;
    return html`
      <ha-form
        .hass=${this.hass}
        .data=${hvacModesData(this._config, stateObj)}
        .schema=${hvacModesSchema(this.hass, stateObj)}
        .computeLabel=${this._computeLabel}
        @value-changed=${this._valueChanged}
      ></ha-form>
    `;
  }
}

declare global {
  interface HTMLElementTagNameMap {
    "ac-device": AcDeviceHaFeature;
    "ac-hvac-modes": AcHvacModesHaFeature;
    "ac-hvac-modes-editor": AcHvacModesEditor;
  }
}
