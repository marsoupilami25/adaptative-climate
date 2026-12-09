# Tests of the card

What each type of test checks, and why: [documents/CARD_TESTS.md](../../documents/CARD_TESTS.md).
The tools to install first: [dev/README.md](../../dev/README.md).

```text
tests/card/
  tsconfig.json           the types of the tests (npm run typecheck)
  eslint.config.mjs       the lint and format of the card, for the tests
  prettier.config.mjs     (npm run lint, dev/README.md)
  fakes.ts                the AC entity and the hass object of the tests
  unit/                   1. unit tests: the logic, in happy-dom
  component/              2. component tests: the card in Chromium
    harness.ts            the card in a page, with the contexts of the frontend;
                          an HA feature in a row of a card of Home Assistant
  manual/                 3. manual tests: the dashboards "AC-C01" to "AC-C06"
    config/packages/card_tests.yaml     declares the dashboards
    config/dashboards/card_*.yaml       one dashboard per file, with its scenarios
    link_config.sh                      links them into an HA config folder
  rule_coverage.py        each rule of CARD_SPEC.md is covered
  not_observable.md       the rules no test can observe
```

## Automatic tests

From `frontend/`, with the Node of Linux ([dev/README.md](../../dev/README.md#prerequisites)):

```bash
cd frontend
npm test                    # unit and component tests
npm run test:unit
npm run test:component
npx vitest run --project component -t "CARD-DEV-3"    # the tests of a rule
npm run test:coverage       # unit and component tests, with code coverage
npm run typecheck           # the card and its tests
```

The component tests need Chromium and its system libraries
([dev/README.md](../../dev/README.md#card)).

Find the tests of a rule: `grep -rn 'CARD-DEV-3' tests/card`.

## Code coverage

`npm run test:coverage` measures the code covered by the unit and component
tests together (`--coverage` also works on one project:
`npx vitest run --project unit --coverage`). The report shows in the terminal,
and in HTML in `frontend/coverage/index.html` (not versioned).

- Only the code of the card counts: `src/ac/` and `src/index.ts`. `src/ha/` is
  code taken from the frontend of Home Assistant and tested there. The card
  uses only part of it, so it would lower the figures for nothing. The tests
  still run it.
- The provider is `@vitest/coverage-v8`. Its version must be exactly the one
  of `vitest` and `@vitest/browser-playwright`: upgrade the three together.
- To see the report:
  - **in the editor**: *Run with Coverage* in the Testing tab colors the
    covered lines;
  - **in VS Code**: open the HTML report with the extension Live Preview
    (`ms-vscode.live-server`), right click on `index.html` > *Show Preview*;
  - **in Vitest UI**: `npx vitest --ui --coverage`, tab *Coverage*;
  - **in the browser of Windows**: `explorer.exe coverage\\index.html`, from
    `frontend/`.

## VS Code Testing tab

The tests of the card show there with the extension
[Vitest](https://marketplace.visualstudio.com/items?itemName=vitest.explorer)
(`vitest.explorer`), installed in WSL. In `.vscode/settings.json` (not
versioned, see [tests/integration/README.md](../integration/README.md#vs-code-testing-tab)),
next to the settings of pytest:

```json
{
  "vitest.rootConfig": "frontend/vitest.config.ts",
  "vitest.nodeExecutable": "/home/<user>/.nvm/versions/node/<version>/bin/node"
}
```

`vitest.nodeExecutable` is the Node of nvm (`command -v node`): VS Code does
not load nvm, and finds the Node of Windows first. Change it after a change
of the version of Node.

After a settings change: *Developer: Reload Window*.

## Compatibility

What the card needs from the frontend exists in Home Assistant 2026.6:

```bash
python3 frontend/scripts/compat-scan.py   # downloads both frontends once into frontend/.cache
```

## Rule coverage

```bash
python3 tests/card/rule_coverage.py         # the rules missing; fails if any
python3 tests/card/rule_coverage.py --all   # how each rule is covered
```

## Manual tests

On the dev instance of Home Assistant (`~/ha-dev`), with the config of the
manual tests of the integration: its entities are the data of these tests.

1. Link the config of the integration, then the one of the card:

   ```bash
   tests/integration/manual/link_config.sh ~/ha-dev/config
   tests/card/manual/link_config.sh ~/ha-dev/config
   ```

   The second script links the package `card_tests.yaml` into
   `config/packages/` and each dashboard into `config/dashboards/`. It also
   downloads [Expander Card](https://github.com/MelleD/lovelace-expander-card)
   (version pinned in the script) into `config/www/`, for the views
   *Expander*: the package loads it (`frontend: extra_module_url`).
2. Build the card: `cd frontend && npm run build`, or `npm run watch` while
   the card changes.
3. Check the config and restart Home Assistant:

   ```bash
   cd ~/ha-dev && .venv/bin/hass --script check_config -c config
   ```

   The dashboards *AC-C01* to *AC-C06* are in the sidebar. A change of a dashboard
   counts at the next refresh of the page; a change of the card, at the next
   refresh after its build.
4. Follow the scenarios of each view. Each one says where it starts
   (**Start**). The resets are those of the dashboards of the integration.
