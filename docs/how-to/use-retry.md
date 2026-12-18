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

# Use and validate retry metadata

The examples below continue with the `item` created in
[First steps](../tutorials/first-steps.md).

## Update an existing Item

```python
from pystac.extentions.retry import RetryExtension

retry = RetryExtension.ext(item, add_if_missing=True)
retry.apply(attempt_limit=3, attempt_number=1)
```

Only Items are supported. Catalogs, Collections, Assets, Item Asset Definitions,
and Links raise `pystac.ExtensionTypeError` when passed to `ext()`.

## Remove a field

```python
retry.attempt_number = None
assert "retry:attempt_number" not in item.properties

retry.clear("attempt_limit")
assert retry.attempt_limit is None
```

Both operations remove the property. `clear()` uses the Python attribute name,
without the `retry:` prefix, and is safe to repeat.

`set_null("attempt_number")` writes an explicit JSON null instead of removing the
field. The current schema rejects null for both retry fields.

## Validate an Item

Install [validation support](install.md), then run:

```python
retry.apply(attempt_limit=3, attempt_number=0)
item.validate()
```

PySTAC validates the core Item and registered extension schemas. Its default
validator may fetch schemas over the network. Invalid metadata raises
`pystac.STACValidationError`. Setters do not enforce schema constraints; validate
after updating fields.

Both fields are optional. `attempt_limit` must be an integer of at least 1;
`attempt_number` must be an integer of at least 0. Unknown `retry:` fields are
rejected. Other namespaces are allowed by the retry schema.

The [test suite](testing.md) supplies a local copy of the retry schema to
`JsonSchemaSTACValidator` for repeatable validation.

## Manage registration

```python
assert RetryExtension.has_extension(item)
RetryExtension.add_to(item)  # Registration is idempotent.
RetryExtension.remove_from(item)
assert not RetryExtension.has_extension(item)
```

Use `clear()` to remove retry properties explicitly. Registration is specific to
the schema URI returned by `RetryExtension.get_schema_uri()`; other versions do
not satisfy `has_extension()`.
