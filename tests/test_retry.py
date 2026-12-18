from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import pystac
import pytest
from pystac.extentions.retry import SCHEMA_URI, RetryExtension
from pystac.validation.stac_validator import JsonSchemaSTACValidator


@pytest.fixture
def item() -> pystac.Item:
    return pystac.Item("retry-example", None, None, datetime(2026, 1, 1, tzinfo=UTC), {})


@pytest.fixture
def validator() -> JsonSchemaSTACValidator:
    schema_path = Path(__file__).parent / "data" / "retry-v0.1.0-schema.json"
    validator = JsonSchemaSTACValidator()
    validator.schema_cache[SCHEMA_URI] = json.loads(schema_path.read_text())
    return validator


def test_extension_registration(item: pystac.Item) -> None:
    assert RetryExtension.get_schema_uri() == SCHEMA_URI
    assert not RetryExtension.has_extension(item)
    with pytest.raises(pystac.ExtensionNotImplemented):
        RetryExtension.ext(item)
    assert item.stac_extensions == []

    extension = RetryExtension.ext(item, add_if_missing=True)
    assert extension.obj is item
    assert RetryExtension.has_extension(item)
    RetryExtension.add_to(item)
    RetryExtension.ext(item, add_if_missing=True)
    assert item.stac_extensions == [SCHEMA_URI]
    assert RetryExtension.ext(item).properties is item.properties


def test_removing_extension_preserves_other_extensions(item: pystac.Item) -> None:
    other_schema = "https://example.com/other/schema.json"
    item.stac_extensions = [other_schema]
    RetryExtension.add_to(item)
    RetryExtension.remove_from(item)
    assert item.stac_extensions == [other_schema]
    assert not RetryExtension.has_extension(item)
    with pytest.raises(pystac.ExtensionNotImplemented):
        RetryExtension.ext(item)


def test_other_schema_version_does_not_register_extension(item: pystac.Item) -> None:
    item.stac_extensions = [SCHEMA_URI.replace("v0.1.0", "v0.0.1")]
    assert not RetryExtension.has_extension(item)
    with pytest.raises(pystac.ExtensionNotImplemented):
        RetryExtension.ext(item)


def test_properties_update_item_metadata(item: pystac.Item) -> None:
    extension = RetryExtension.ext(item, add_if_missing=True)
    assert extension.attempt_limit is None
    assert extension.attempt_number is None
    extension.attempt_limit = 3
    extension.attempt_number = 0
    assert item.properties == {"retry:attempt_limit": 3, "retry:attempt_number": 0}
    item.properties["retry:attempt_number"] = 1
    assert extension.attempt_number == 1


def test_apply_preserves_omitted_and_unrelated_fields(item: pystac.Item) -> None:
    item.properties["other:field"] = "preserved"
    extension = RetryExtension.ext(item, add_if_missing=True)
    extension.apply(attempt_limit=3, attempt_number=0)
    extension.apply(attempt_number=1)
    extension.apply()
    assert item.properties == {
        "other:field": "preserved",
        "retry:attempt_limit": 3,
        "retry:attempt_number": 1,
    }


def test_apply_rejects_unknown_fields_before_mutating(item: pystac.Item) -> None:
    extension = RetryExtension.ext(item, add_if_missing=True)
    extension.apply(attempt_limit=3, attempt_number=0)
    before = item.to_dict()
    with pytest.raises(TypeError, match="Unknown extension field: unknown"):
        extension.apply(attempt_limit=5, unknown=1)
    assert item.to_dict() == before


@pytest.mark.parametrize("field", ["attempt_limit", "attempt_number"])
def test_none_removes_property(item: pystac.Item, field: str) -> None:
    extension = RetryExtension.ext(item, add_if_missing=True)
    extension.apply(attempt_limit=3, attempt_number=1)
    setattr(extension, field, None)
    assert f"retry:{field}" not in item.properties
    assert getattr(extension, field) is None
    assert RetryExtension.has_extension(item)


@pytest.mark.parametrize("field", ["attempt_limit", "attempt_number"])
def test_explicit_null_and_clear(item: pystac.Item, field: str) -> None:
    extension = RetryExtension.ext(item, add_if_missing=True)
    item.properties["other:field"] = "preserved"
    extension.set_null(field)
    assert f"retry:{field}" in item.properties
    assert item.properties[f"retry:{field}"] is None
    assert getattr(extension, field) is None
    extension.clear(field)
    extension.clear(field)
    assert getattr(extension, field) is None
    assert item.properties == {"other:field": "preserved"}


@pytest.mark.parametrize("operation", ["clear", "set_null"])
def test_field_operations_reject_unknown_names(item: pystac.Item, operation: str) -> None:
    extension = RetryExtension.ext(item, add_if_missing=True)
    before = item.to_dict()
    with pytest.raises(KeyError, match="unknown"):
        getattr(extension, operation)("unknown")
    assert item.to_dict() == before


def test_item_json_round_trip_and_clone(
    item: pystac.Item, validator: JsonSchemaSTACValidator
) -> None:
    extension = RetryExtension.ext(item, add_if_missing=True)
    extension.apply(attempt_limit=3, attempt_number=1)
    serialized = json.loads(json.dumps(item.to_dict()))
    assert serialized["stac_extensions"] == [SCHEMA_URI]
    assert serialized["properties"]["retry:attempt_limit"] == extension.attempt_limit
    assert serialized["properties"]["retry:attempt_number"] == extension.attempt_number
    restored_item = pystac.Item.from_dict(serialized)
    restored = RetryExtension.ext(restored_item)
    assert (restored.attempt_limit, restored.attempt_number) == (3, 1)
    assert SCHEMA_URI in restored_item.validate(validator=validator)
    clone = RetryExtension.ext(item.clone())
    clone.attempt_number = 2
    assert extension.attempt_number == 1
    assert clone.attempt_number != extension.attempt_number


@pytest.mark.parametrize(
    "target",
    [
        pystac.Catalog("catalog", "Unsupported catalog"),
        pystac.Collection(
            "collection",
            "Unsupported collection",
            pystac.Extent(
                pystac.SpatialExtent([-180, -90, 180, 90]), pystac.TemporalExtent([None, None])
            ),
        ),
        pystac.Asset("https://example.com/data.tif"),
        pystac.ItemAssetDefinition({"type": "image/tiff"}),
        pystac.Link("related", "https://example.com/item.json"),
        object(),
    ],
    ids=["catalog", "collection", "asset", "item-asset", "link", "arbitrary-object"],
)
@pytest.mark.parametrize("add_if_missing", [False, True])
def test_unsupported_targets(target: object, add_if_missing: bool) -> None:
    with pytest.raises(pystac.ExtensionTypeError, match="Unsupported extension target"):
        # Deliberately violate the Item-only contract to verify runtime rejection.
        RetryExtension.ext(target, add_if_missing=add_if_missing)  # type: ignore[type-var]
    if isinstance(target, pystac.STACObject):
        assert target.stac_extensions == []


@pytest.mark.parametrize(
    "values",
    [{}, {"attempt_limit": 1}, {"attempt_number": 0}, {"attempt_limit": 3, "attempt_number": 4}],
)
def test_schema_accepts_optional_fields_and_boundaries(
    item: pystac.Item, validator: JsonSchemaSTACValidator, values: dict[str, int]
) -> None:
    extension = RetryExtension.ext(item, add_if_missing=True)
    extension.apply(**values)
    item.properties["other:field"] = "allowed"
    assert SCHEMA_URI in item.validate(validator=validator)


@pytest.mark.parametrize("field", ["retry:attempt_limit", "retry:attempt_number"])
@pytest.mark.parametrize("invalid_value", [-1, 1.5, "1", True, None, [], {}])
def test_schema_rejects_invalid_values(
    item: pystac.Item, validator: JsonSchemaSTACValidator, field: str, invalid_value: object
) -> None:
    RetryExtension.add_to(item)
    item.properties[field] = invalid_value
    with pytest.raises(pystac.STACValidationError):
        item.validate(validator=validator)


def test_schema_rejects_zero_attempt_limit(
    item: pystac.Item, validator: JsonSchemaSTACValidator
) -> None:
    RetryExtension.ext(item, add_if_missing=True).attempt_limit = 0
    with pytest.raises(pystac.STACValidationError):
        item.validate(validator=validator)


def test_schema_rejects_unknown_retry_fields(
    item: pystac.Item, validator: JsonSchemaSTACValidator
) -> None:
    RetryExtension.add_to(item)
    item.properties["retry:unknown"] = 1
    with pytest.raises(pystac.STACValidationError):
        item.validate(validator=validator)
