// Entry of the card file (CARD_ARCHITECTURE.md CARD-ARCH-18, CARD-ARCH-26): registers the
// elements, lists the card in "Add card" (CARD-CONF-3), and the HA features
// in the editor of the cards of Home Assistant (CARD-ARCH-18).

import "./ac/card";
import { CARD_TYPE } from "./ac/config";
import { HA_FEATURES } from "./ac/ha-features";
import "./ac/monitoring-feature";

// Defined by Vite at the build (vite.config.ts), as the frontend of Home Assistant does
// eslint-disable-next-line @typescript-eslint/naming-convention
declare const __VERSION__: string;

interface CustomCardEntry {
  type: string;
  name: string;
  description: string;
  preview?: boolean;
}

declare global {
  interface Window {
    customCards?: CustomCardEntry[];
    // Ours and those of other custom cards
    customCardFeatures?: { type: string }[];
  }
}

// The version in the browser console: it shows which card file is loaded.
// eslint-disable-next-line no-console
console.info(
  `%c ADAPTATIVE-CLIMATE-CARD %c v${__VERSION__} `,
  "color: white; font-weight: bold; background: #ff6f22",
  "color: #ff6f22; font-weight: bold"
);

window.customCards ??= [];
if (!window.customCards.some((card) => card.type === CARD_TYPE)) {
  window.customCards.push({
    type: CARD_TYPE,
    name: "Adaptative Climate",
    description: "The thermostat of an Adaptative Climate entity.",
  });
}

window.customCardFeatures ??= [];
for (const feature of HA_FEATURES) {
  if (!window.customCardFeatures.some((entry) => entry.type === feature.type)) {
    window.customCardFeatures.push(feature);
  }
}
