// The target humidity: feature `ac-target-humidity` (CARD_SPEC.md §5.3,
// CARD_ARCHITECTURE.md CARD-ARCH-17). On the controls of Home Assistant, set
// as its feature `target-humidity` sets them.

import { mdiWaterPercent } from "@mdi/js";
import { css, html, LitElement, nothing, type PropertyValues } from "lit";
import { customElement, property, state } from "lit/decorators";
import { styleMap } from "lit/directives/style-map";
import { stateColorCss } from "../ha/common/entity/state_color";
import { supportsFeature } from "../ha/common/entity/supports-feature";
import "../ha/components/ha-control-number-buttons";
import "../ha/components/ha-control-slider";
import { ClimateEntityFeature } from "../ha/data/climate";
import type { HomeAssistant } from "../ha/types";
import type { HumidityFeatureConfig } from "./config";
import type { AcClimateEntity } from "./entity";

/** The feature shows when the AC entity declares TARGET_HUMIDITY (CARD-HUM-1). */
export function humidityShown(stateObj: AcClimateEntity): boolean {
  return supportsFeature(stateObj, ClimateEntityFeature.TARGET_HUMIDITY);
}

@customElement("ac-humidity-feature")
export class AcHumidityFeature extends LitElement {
  @property({ attribute: false }) public hass!: HomeAssistant;

  @property({ attribute: false }) public stateObj!: AcClimateEntity;

  @property({ attribute: false }) public config!: HumidityFeatureConfig;

  // The value shown: the one chosen until the entity answers
  @state() private _value?: number;

  protected willUpdate(changed: PropertyValues<this>): void {
    if (changed.has("stateObj")) {
      this._value = this.stateObj?.attributes.humidity;
    }
  }

  private async _valueChanged(
    ev: CustomEvent<{ value: number }>
  ): Promise<void> {
    const value = ev.detail.value;
    if (typeof value !== "number" || isNaN(value)) {
      return;
    }
    const before = this._value;
    this._value = value;
    try {
      await this.hass.callService("climate", "set_humidity", {
        entity_id: this.stateObj.entity_id,
        humidity: value,
      });
    } catch {
      this._value = before; // refused: back to the value of the entity
    }
  }

  protected render() {
    if (
      !this.hass ||
      !this.stateObj ||
      !this.config ||
      !humidityShown(this.stateObj)
    ) {
      return nothing;
    }
    const attributes = this.stateObj.attributes;
    const name = this.hass.formatEntityAttributeName(this.stateObj, "humidity");
    // Never greyed by the mode; greyed when the entity is unavailable (CARD-HUM-3, CARD-MISS-1)
    const disabled = this.stateObj.state === "unavailable";
    const common = {
      min: attributes.min_humidity ?? 0,
      max: attributes.max_humidity ?? 100,
      step: attributes.target_humidity_step ?? 1,
    };
    const control =
      this.config.style === "buttons"
        ? html`<ac-ha-control-number-buttons
            .value=${this._value}
            .min=${common.min}
            .max=${common.max}
            .step=${common.step}
            .disabled=${disabled}
            .label=${name}
            unit="%"
            .locale=${this.hass.locale}
            @value-changed=${this._valueChanged}
          ></ac-ha-control-number-buttons>`
        : html`<div
            class="slider"
            style=${styleMap({ "--feature-color": stateColorCss(this.stateObj) })}
          >
            <ac-ha-control-slider
              .value=${this._value}
              .min=${common.min}
              .max=${common.max}
              .step=${common.step}
              .disabled=${disabled}
              .label=${name}
              unit="%"
              .locale=${this.hass.locale}
              @value-changed=${this._valueChanged}
            ></ac-ha-control-slider>
            <span class="value"
              >${this._value == null ? "" : this.hass.formatEntityAttributeValue(this.stateObj, "humidity", this._value)}</span
            >
          </div>`;
    // No text label: the drop icon names it, and it fits in half a row (CARD-HUM-2)
    return html`
      <div class="row ${disabled ? "disabled" : ""}" title=${name}>
        <ha-svg-icon .path=${mdiWaterPercent}></ha-svg-icon>
        ${control}
      </div>
    `;
  }

  static styles = css`
    :host {
      display: block;
      min-width: 0;
    }
    .row {
      display: flex;
      align-items: center;
      gap: 8px;
      height: var(--feature-height);
      --mdc-icon-size: 20px;
    }
    .row.disabled {
      opacity: 0.5;
    }
    /* As the icons of the lists */
    ha-svg-icon {
      flex: none;
      color: var(--secondary-text-color);
    }
    .slider,
    ac-ha-control-number-buttons {
      flex: 1;
      min-width: 0;
      height: var(--feature-height);
    }
    .slider {
      position: relative;
    }
    /* As the feature target-humidity of Home Assistant (cardFeatureStyles):
       the color of the current mode, its background at 20 %; the filled part
       softened, mixed with the background of the card (CARD-HUM-4) */
    ac-ha-control-slider {
      width: 100%;
      --control-slider-color: color-mix(
        in srgb,
        var(--feature-color) 50%,
        var(--card-background-color, var(--ha-card-background, white))
      );
      --control-slider-background: var(--feature-color);
      --control-slider-background-opacity: 0.2;
      --control-slider-thickness: var(--feature-height);
      --control-slider-border-radius: var(--feature-border-radius);
    }
    ac-ha-control-number-buttons {
      --control-number-buttons-border-radius: var(--feature-border-radius);
    }
    /* The value, over the middle of the bar (CARD-HUM-4); the slider gets the touches */
    .value {
      position: absolute;
      inset: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      pointer-events: none;
      font-size: var(--ha-font-size-m, 14px);
      font-weight: var(--ha-font-weight-medium, 500);
      color: var(--primary-text-color);
    }
  `;
}

declare global {
  interface HTMLElementTagNameMap {
    "ac-humidity-feature": AcHumidityFeature;
  }
}
