// The configuration of the card (CARD_SPEC.md §8, CARD_ARCHITECTURE.md CARD-ARCH-8).

import {
  array,
  assert,
  boolean,
  enums,
  literal,
  optional,
  string,
  type Struct,
  type as looseObject,
  union,
} from "superstruct";
import type { HomeAssistant } from "../ha/types";
import { acClimateEntities } from "./registry";

export const CARD_TYPE = "adaptative-climate-card";

export const LIST_TYPES = [
  "ac-preset-modes",
  "ac-fan-modes",
  "ac-swing-modes",
  "ac-swing-horizontal-modes",
] as const;
export type ListType = (typeof LIST_TYPES)[number];

export interface DeviceFeatureConfig {
  type: "ac-device";
}

export interface HvacModesFeatureConfig {
  type: "ac-hvac-modes";
  hvac_modes?: string[];
}

export interface ListFeatureConfig {
  type: ListType;
  style?: "dropdown" | "icons";
}

export const HUMIDITY_TYPE = "ac-target-humidity";

export interface HumidityFeatureConfig {
  type: typeof HUMIDITY_TYPE;
  style?: "slider" | "buttons";
}

export type FeatureConfig =
  | DeviceFeatureConfig
  | HvacModesFeatureConfig
  | ListFeatureConfig
  | HumidityFeatureConfig;

export const MONITORING_DISPLAYS = [
  "always",
  "compact",
  "errors",
  "hidden",
] as const;
export type MonitoringDisplay = (typeof MONITORING_DISPLAYS)[number];

export interface AdaptativeClimateCardConfig {
  type: string;
  entity: string;
  name?: string;
  show_current_as_primary?: boolean;
  show_outside_temperature?: boolean;
  monitoring?: MonitoringDisplay;
  features?: FeatureConfig[];
  // Set by the dashboard, read for the layout of the lists (CARD-ARCH-10)
  grid_options?: { rows?: number | "auto" };
}

// The features, in the order the editor proposes them (CARD-CONF-4)
export const FEATURE_ORDER: FeatureConfig[] = [
  { type: "ac-device" },
  { type: "ac-hvac-modes" },
  ...LIST_TYPES.map((type) => ({ type })),
  { type: HUMIDITY_TYPE },
];

// Loose objects (`type`): the dashboard and the cards around the card add
// their own keys (grid_options, view_layout, visibility, uix, disabled for
// Expander Card...), which are not ours to refuse (CARD-CONF-7).
const featureStruct = union([
  looseObject({ type: literal("ac-device") }),
  looseObject({
    type: literal("ac-hvac-modes"),
    hvac_modes: optional(array(string())),
  }),
  looseObject({
    type: enums(LIST_TYPES),
    style: optional(enums(["dropdown", "icons"])),
  }),
  looseObject({
    type: literal(HUMIDITY_TYPE),
    style: optional(enums(["slider", "buttons"])),
  }),
]);

const configStruct = looseObject({
  type: string(),
  entity: string(),
  name: optional(string()),
  show_current_as_primary: optional(boolean()),
  show_outside_temperature: optional(boolean()),
  monitoring: optional(enums(MONITORING_DISPLAYS)),
  features: optional(array(featureStruct)),
});

/** Throws on a wrong value: the dashboard shows the error in the card (CARD-CONF-6). */
export function checkConfig(config: unknown): AdaptativeClimateCardConfig {
  assert(config, configStruct);
  if (config.entity.split(".")[0] !== "climate") {
    throw new Error(`${config.entity}: not a climate entity`);
  }
  return config as AdaptativeClimateCardConfig;
}

// The HA features (CARD_SPEC.md §10): their type is `custom:` and the tag of
// their element (CARD-HAF-1, CARD-ARCH-18)
export const HA_FEATURE_TAGS = [
  "ac-device",
  "ac-hvac-modes",
  "ac-monitoring",
] as const;
export type HaFeatureTag = (typeof HA_FEATURE_TAGS)[number];

export interface HaFeatureConfig {
  type: `custom:${HaFeatureTag}`;
}

export interface HaHvacModesFeatureConfig extends HaFeatureConfig {
  type: "custom:ac-hvac-modes";
  hvac_modes?: string[];
}

// Loose objects, as the card: the cards of Home Assistant may add their own keys (CARD-HAF-9)
const haFeatureStructs = {
  "ac-device": looseObject({ type: literal("custom:ac-device") }),
  "ac-hvac-modes": looseObject({
    type: literal("custom:ac-hvac-modes"),
    hvac_modes: optional(array(string())),
  }),
  "ac-monitoring": looseObject({ type: literal("custom:ac-monitoring") }),
};

/** Throws on a wrong value: Home Assistant shows the error in the row (CARD-HAF-9). */
export function checkHaFeatureConfig<T extends HaFeatureConfig>(
  tag: HaFeatureTag,
  config: unknown
): T {
  assert(config, haFeatureStructs[tag] as Struct<HaFeatureConfig, unknown>);
  return config as T;
}

/** The first AC entity, without feature, as the thermostat card (CARD-CONF-3). */
export function stubConfig(hass: HomeAssistant): AdaptativeClimateCardConfig {
  return {
    type: `custom:${CARD_TYPE}`,
    entity: acClimateEntities(hass)[0] ?? "",
  };
}
