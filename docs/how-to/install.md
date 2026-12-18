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

# Install

Python 3.11 or newer and PySTAC 1.16.1 or newer (below 2.0) are required.

## From PyPI

```bash
pip install pystac-ext-retry
```

To validate Items against JSON Schema, install PySTAC's validation extra:

```bash
pip install "pystac[validation]>=1.16.1,<2"
```

## From source

```bash
git clone https://github.com/Terradue/pystac-ext-retry.git
cd pystac-ext-retry
pip install -e ".[test]"
```

Check the extension import:

```bash
python -c "from pystac.extentions.retry import RetryExtension; print(RetryExtension.get_schema_uri())"
```

For Hatch commands, see [testing and documentation](testing.md).
