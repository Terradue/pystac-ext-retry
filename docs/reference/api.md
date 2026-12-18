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

# API reference

Import `RetryExtension` from `pystac.extentions.retry`.

## Schema fields

| Python attribute | Item property | Allowed schema value |
| --- | --- | --- |
| `attempt_limit` | `retry:attempt_limit` | Integer ≥ 1 |
| `attempt_number` | `retry:attempt_number` | Integer ≥ 0 |

Both attributes return `None` when absent. Assigning `None` removes a field.
`attempt_number` includes the current attempt when one is in progress.

The schema URI is
`https://terradue.github.io/retry-stac-extension/v0.1.0/schema.json`.

## RetryExtension

::: retry.RetryExtension
    options:
      members:
        - ext
        - get_schema_uri
        - has_extension
        - apply
        - attempt_limit
        - attempt_number
        - clear
        - set_null
