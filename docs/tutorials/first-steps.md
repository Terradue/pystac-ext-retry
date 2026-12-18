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

# First steps

Install the package using the [installation guide](../how-to/install.md).
This tutorial uses the Python API; the package does not provide a CLI.

## Create an Item and register the extension

```python
from datetime import UTC, datetime

import pystac
from pystac.extentions.retry import RetryExtension

item = pystac.Item("order-001", None, None, datetime(2026, 1, 1, tzinfo=UTC), {})
retry = RetryExtension.ext(item, add_if_missing=True)
retry.apply(attempt_limit=3, attempt_number=0)

assert RetryExtension.has_extension(item)
assert retry.attempt_limit == 3
```

Registration adds the schema URI to `item.stac_extensions`. Calling
`RetryExtension.ext(item)` without registration raises
`pystac.ExtensionNotImplemented`.

## Record an attempt

```python
retry.attempt_number = 1
assert item.properties["retry:attempt_number"] == 1

retry.apply(attempt_number=2)
assert retry.attempt_limit == 3
```

The wrapper updates the Item's properties directly. `apply()` preserves fields
that are not supplied. Your application is responsible for updating the count
when it initiates an ordering attempt.

## Serialize and restore

```python
import json

serialized = json.dumps(item.to_dict())
restored_item = pystac.Item.from_dict(json.loads(serialized))
restored_retry = RetryExtension.ext(restored_item)
assert restored_retry.attempt_number == 2
assert restored_retry.attempt_limit == 3
```

Continue with [validation and field removal](../how-to/use-retry.md).
