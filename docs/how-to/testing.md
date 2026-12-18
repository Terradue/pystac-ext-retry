<!--
Copyright 2026 Terradue

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
-->

# Run tests and build documentation

Run these commands from the repository root with Hatch installed.

## Quality checks

```bash
hatch run dev:check
hatch run dev:typecheck
hatch run dev:security
hatch run test:test
```

`dev:check` runs formatting, lint, strict typing, Bandit, and pytest.
`test:test` runs the configured Python 3.11–3.15 matrix. To run one environment:

```bash
hatch run test.py3.12:test
```

The tests in `tests/test_retry.py` cover registration, property updates, omitted
fields, field removal and nulls, invalid field names, unsupported targets, JSON
round trips, clone independence, and schema validation through `Item.validate()`.
The retry schema fixture is `tests/data/retry-v0.1.0-schema.json`.

## Documentation

Build the site with warnings treated as errors:

```bash
hatch run docs:build
```

The generated site is written to `site/`. Preview locally with:

```bash
hatch run docs:serve
```
