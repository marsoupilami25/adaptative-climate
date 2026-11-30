// The HA feature `ac-monitoring` (CARD_SPEC.md CARD-HAF-5 to 7): one button
// per monitoring sensor, on the buttons of the features of Home Assistant,
// used as is (CARD_ARCHITECTURE.md CARD-ARCH-20).

import { css, html, nothing } from "lit";
import { customElement } from "lit/decorators";
import { classMap } from "lit/directives/class-map";
import { fireEvent } from "../ha/common/dom/fire_event";
import type { HaFeatureConfig } from "./config";
import { HaFeature } from "./ha-features";
import { localize } from "./localize";
import { indicatorIcon, indicators, indicatorText } from "./monitoring";

@customElement("ac-monitoring")
export class AcMonitoringHaFeature extends HaFeature<HaFeatureConfig> {
  protected readonly _tag = "ac-monitoring";

  // Opens the details of the sensor (CARD-HAF-6)
  private _open(entityId: string): void {
    fireEvent(this, "hass-more-info", { entityId });
  }

  /** Opens the sensor set on the element of the event (`data-entity-id`). */
  private _openClicked(ev: Event): void {
    this._open((ev.currentTarget as HTMLElement).dataset.entityId!);
  }

  protected render() {
    const entityId = this.context?.entity_id;
    if (!this._config || !this.hass || !entityId) {
      return nothing;
    }
    // A sensor not found is not shown (CARD-MISS-2)
    const shown = indicators(this.hass, entityId);
    if (!shown.length) {
      return nothing;
    }
    return html`
      <ha-control-button-group>
        ${shown.map(
          (indicator) => html`
            <ha-control-button
              class=${classMap({ on: indicator.on })}
              .label=${indicatorText(this.hass!, indicator)}
              data-entity-id=${indicator.entityId}
              @click=${this._openClicked}
            >
              <div class="content">
                <ha-svg-icon .path=${indicatorIcon(indicator)}></ha-svg-icon>
                <span
                  >${localize(this.hass, `monitoring.${indicator.kind}_name`)}</span
                >
              </div>
            </ha-control-button>
          `
        )}
      </ha-control-button-group>
    `;
  }

  // The styles of the features of Home Assistant for these buttons
  // (card-feature-styles), and the colors of the indicators (CARD-MON-2)
  static styles = css`
    :host {
      display: block;
    }
    ha-control-button-group {
      --control-button-group-spacing: var(--feature-button-spacing);
      --control-button-group-thickness: var(--feature-height);
    }
    ha-control-button {
      flex-basis: 20px;
      /* Narrower than its name: the name gives way (CARD-HAF-5) */
      min-width: 0;
      --control-button-padding: 0 8px;
      --control-button-border-radius: var(--feature-border-radius);
      --control-button-focus-color: var(--feature-color);
    }
    /* One line high: a name that does not fit wraps to the second line,
       clipped. The name shows only in full (CARD-HAF-5). Not a container
       query: it would need a fixed width, and the width of a name depends
       on the language and the theme. */
    .content {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      align-content: flex-start;
      justify-content: center;
      column-gap: 8px;
      width: 100%;
      min-width: 0;
      height: 24px;
      overflow: hidden;
    }
    ha-svg-icon {
      flex: none;
      color: var(--success-color);
    }
    .on ha-svg-icon {
      color: var(--error-color);
    }
    span {
      line-height: 24px;
      white-space: nowrap;
      color: var(--primary-text-color);
    }
  `;
}

declare global {
  interface HTMLElementTagNameMap {
    "ac-monitoring": AcMonitoringHaFeature;
  }
}
