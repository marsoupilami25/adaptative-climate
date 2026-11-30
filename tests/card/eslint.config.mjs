// The tests of the card are linted with the rules of the card (frontend/eslint.config.mjs).
import card from "../../frontend/eslint.config.mjs";

export default [
  ...card,
  {
    rules: {
      // The tests build supported_features, a bit mask, with `|`
      "no-bitwise": "off",
    },
  },
];
