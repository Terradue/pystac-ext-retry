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

# PySTAC Retry Extension

`pystac-ext-retry` adds typed access to retry metadata on PySTAC Items.
It implements version 0.1.0 of the STAC Retry Extension and records the
attempt limit and number of attempts initiated during an ordering lifecycle.

## Quick start

```bash
pip install pystac-ext-retry
```

```python
from datetime import UTC, datetime

import pystac
from pystac.extentions.retry import RetryExtension

item = pystac.Item("example", None, None, datetime(2026, 1, 1, tzinfo=UTC), {})
retry = RetryExtension.ext(item, add_if_missing=True)
retry.apply(attempt_limit=3, attempt_number=0)
print(item.to_dict()["properties"])
```

The current package uses the import path `pystac.extentions.retry`
(with `extentions` spelled as shown).

- [First steps](tutorials/first-steps.md): create, update, and serialize an Item.
- [How-to guides](how-to/index.md): install, validate, and run checks.
- [API reference](reference/api.md): fields and extension methods.
- [Architecture](explanation/architecture.md): schema constraints and PySTAC integration.
