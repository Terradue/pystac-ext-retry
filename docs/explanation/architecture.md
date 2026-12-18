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

# Architecture

## A wrapper around PySTAC Items

`RetryExtension` uses PySTAC's `PropertiesExtension` and
`ExtensionManagementMixin`. It keeps a reference to the Item's properties, so
attribute assignments immediately update the Item. Retry metadata survives
PySTAC serialization and cloning. Changes to a cloned Item do not affect the
original.

The extension records ordering metadata. It does not execute retries, schedule
work, increment counters automatically, or enforce an application's retry policy.

## Schema validation

The schema defines optional integer fields: an attempt limit of at least 1 and
an attempt count of at least 0. It does not constrain the attempt count to be
less than or equal to the limit. Applications decide how to act on those values.

Property assignment preserves JSON values; validation happens through PySTAC's
validator. This separates metadata updates from checking the complete Item and
its registered schemas. Explicit null and a missing field are distinct: null is
invalid for these fields, while omission is allowed.

## Generated implementation

`src/pystac/extentions/retry.py` is generated code. Change the authoritative
schema or generator configuration and regenerate to change its contract; do not
edit generated classes by hand. The current repository Taskfile does not define
a model-generation task.

The package extends the installed PySTAC namespace. Its current module path is
`pystac.extentions.retry`. The unit tests import that path directly and exercise
real PySTAC Items and validation, using a local retry schema fixture.
