// The monitoring indicators of the header (CARD-MON-1 to CARD-MON-6), and what the HA
// feature `ac-monitoring` reuses of them (CARD_ARCHITECTURE.md CARD-ARCH-20).

import {
  mdiSync,
  mdiSyncAlert,
  mdiThermometerAlert,
  mdiThermometerCheck,
} from "@mdi/js";
import { css, html, LitElement, nothing } from "lit";
import { customElement, property } from "lit/decorators";
import { classMap } from "lit/directives/class-map";
import { fireEvent } from "../ha/common/dom/fire_event";
import type { HomeAssistant } from "../ha/types";
import type { MonitoringDisplay } from "./config";
import { localize } from "./localize";
import { type MonitoringSensor, monitoringSensors } from "./registry";

// Each sensor has its own icons, off and on (CARD-MON-3)
const ICONS: Record<MonitoringSensor, { off: string; on: string }> = {
  sources: { off: mdiSync, on: mdiSyncAlert },
  temperatures: { off: mdiThermometerCheck, on: mdiThermometerAlert },
};

export interface Indicator {
  kind: MonitoringSensor;
  entityId: string;
  on: boolean;
}

/** The icon of an indicator, off or on (CARD-MON-3). */
export function indicatorIcon(indicator: Indicator): string {
  return indicator.on ? ICONS[indicator.kind].on : ICONS[indicator.kind].off;
}

// The problem types the card can tell (MON-SENS-2, CARD-MON-6)
const PROBLEM_TYPES = new Set([
  "source_unusable",
  "source_not_discovered",
  "source_out_of_sync",
  "setting_not_applied",
  "gap_sensor_source",
  "gap_sources",
  "sensor_without_value",
]);

type Problem = Record<string, unknown>;

/** An entity by its name in Home Assistant, else its id. */
function entityName(hass: HomeAssistant, entityId: unknown): string {
  const id = String(entityId);
  const stateObj = hass.states[id];
  return stateObj ? hass.formatEntityName(stateObj) : id;
}

/** A value of an attribute of an entity, as Home Assistant shows it. */
function attributeValue(
  hass: HomeAssistant,
  entityId: unknown,
  attribute: string,
  value: unknown
): string {
  if (value == null) {
    return "—";
  }
  const stateObj = hass.states[String(entityId)];
  return stateObj
    ? hass.formatEntityAttributeValue(stateObj, attribute, value)
    : String(value);
}

/** The values a problem fills in its line (CARD-MON-6). */
function problemValues(
  hass: HomeAssistant,
  problem: Problem
): Record<string, string> {
  const source = problem.source;
  const sources = Array.isArray(problem.sources) ? problem.sources : [];
  // The gap in the unit of the temperatures of the sources
  const gapOf = sources[0] ?? source;
  const setting = String(problem.setting ?? "");
  const sourceObj = hass.states[String(source)];
  return {
    source: entityName(hass, source),
    sensor: entityName(hass, problem.sensor),
    first: entityName(hass, sources[0]),
    second: entityName(hass, sources[1]),
    requested: sourceObj
      ? hass.formatEntityState(sourceObj, String(problem.requested))
      : String(problem.requested),
    setting: sourceObj
      ? hass.formatEntityAttributeName(sourceObj, setting)
      : setting,
    sent: attributeValue(hass, source, setting, problem.sent),
    shown: attributeValue(hass, source, setting, problem.shown),
    gap: attributeValue(hass, gapOf, "current_temperature", problem.gap),
  };
}

/**
 * The tooltip of an indicator: each problem of its sensor on its own line, or
 * the state of the sensor in words (CARD-MON-6).
 */
export function indicatorText(
  hass: HomeAssistant,
  indicator: Indicator
): string {
  const general = localize(
    hass,
    `monitoring.${indicator.kind}_${indicator.on ? "on" : "off"}`
  );
  const problems = hass.states[indicator.entityId]?.attributes.problems;
  if (!indicator.on || !Array.isArray(problems) || !problems.length) {
    return general;
  }
  // A type the card does not know gives the line of its sensor, once
  const lines = problems.map((problem: Problem) =>
    PROBLEM_TYPES.has(String(problem?.type))
      ? localize(
          hass,
          `monitoring.problem.${String(problem.type)}`,
          problemValues(hass, problem)
        )
      : general
  );
  return [...new Set(lines)].join("\n");
}

/** The monitoring sensors of the entry, sources first, with their state. */
export function indicators(hass: HomeAssistant, entityId: string): Indicator[] {
  const sensors = monitoringSensors(hass, entityId);
  return (["sources", "temperatures"] as const).flatMap((kind) => {
    const sensor = sensors[kind];
    return sensor
      ? [{ kind, entityId: sensor, on: hass.states[sensor]?.state === "on" }]
      : [];
  });
}

/** The width of an indicator in the header, in px. */
export const INDICATOR_WIDTH = 30;

/** How many places the header gives to the monitoring, for the title. */
export function monitoringWidth(
  display: MonitoringDisplay,
  shown: Indicator[]
): number {
  if (display === "hidden") {
    return 0;
  }
  if (display === "compact") {
    return shown.length ? 1 : 0;
  }
  return display === "errors"
    ? shown.filter((indicator) => indicator.on).length
    : shown.length;
}

@customElement("ac-monitoring-indicators")
export class AcMonitoringIndicators extends LitElement {
  @property({ attribute: false }) public hass!: HomeAssistant;

  @property({ attribute: false }) public entityId!: string;

  @property({ attribute: false }) public display: MonitoringDisplay = "always";

  private _open(entityId: string): void {
    fireEvent(this, "hass-more-info", { entityId });
  }

  /** Opens the sensor set on the element of the event (`data-entity-id`). */
  private _openClicked(ev: Event): void {
    this._open((ev.currentTarget as HTMLElement).dataset.entityId!);
  }

  private _text(indicator: Indicator): string {
    return indicatorText(this.hass, indicator);
  }

  protected render() {
    if (!this.hass || !this.entityId || this.display === "hidden") {
      return nothing;
    }
    const all = indicators(this.hass, this.entityId);
    if (this.display === "compact") {
      return this._renderDot(all);
    }
    // always: every sensor; errors: the sensors on, from the left (CARD-MON-1)
    const shown =
      this.display === "errors" ? all.filter((indicator) => indicator.on) : all;
    return shown.map(
      (indicator) => html`
        <ha-icon-button
          class=${classMap({ on: indicator.on })}
          .path=${indicatorIcon(indicator)}
          .label=${this._text(indicator)}
          data-entity-id=${indicator.entityId}
          @click=${this._openClicked}
        ></ha-icon-button>
      `
    );
  }

  // One dot for both sensors (CARD-MON-4); it opens the sensor on, the sources first (CARD-MON-5)
  private _renderDot(all: Indicator[]) {
    if (!all.length) {
      return nothing;
    }
    const on = all.filter((indicator) => indicator.on);
    const label = on.length
      ? on.map((indicator) => this._text(indicator)).join("\n")
      : localize(this.hass, "monitoring.none");
    return html`
      <button
        class=${classMap({ dot: true, on: on.length > 0 })}
        title=${label}
        aria-label=${label}
        data-entity-id=${(on[0] ?? all[0]).entityId}
        @click=${this._openClicked}
      >
        <span></span>
      </button>
    `;
  }

  static styles = css`
    :host {
      display: flex;
    }
    /* Close together: 30px each, the icon is 24px (CARD-MON-1) */
    ha-icon-button {
      --ha-icon-button-size: 30px;
      --ha-icon-button-padding-inline: 0;
      color: var(--success-color);
    }
    ha-icon-button.on {
      color: var(--error-color);
    }
    .dot {
      display: flex;
      align-items: center;
      justify-content: center;
      width: 30px;
      height: 30px;
      padding: 0;
      border: none;
      background: none;
      cursor: pointer;
    }
    .dot span {
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background-color: var(--success-color);
    }
    .dot.on span {
      background-color: var(--error-color);
    }
  `;
}

declare global {
  interface HTMLElementTagNameMap {
    "ac-monitoring-indicators": AcMonitoringIndicators;
  }
}
