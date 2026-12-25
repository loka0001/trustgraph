"""
Unit tests for the options that locate records in tg-load-structured-data:
root_path (JSON) and record_path (XML)
"""

import json

import pytest

from trustgraph.cli.load_structured_data import _parse_data_by_format


ITEMS = [{"name": "a"}, {"name": "b"}]

XML = (
    "<catalog><items>"
    "<item><name>a</name></item>"
    "<item><name>b</name></item>"
    "</items></catalog>"
)


def parse_json(data, root_path, sample_size=None):
    return _parse_data_by_format(
        json.dumps(data),
        {"type": "json", "options": {"root_path": root_path}},
        sample_size,
    )


def parse_xml(record_path):
    return _parse_data_by_format(
        XML, {"type": "xml", "options": {"record_path": record_path}}
    )


@pytest.mark.parametrize("root_path", [
    "$.data.items",
    "$.data.items[*]",
    "data.items",
])
def test_nested_json_root_path(root_path):
    assert parse_json({"data": {"items": ITEMS}}, root_path) == ITEMS


@pytest.mark.parametrize("root_path", ["$.items", "$.items[*]", "items"])
def test_top_level_json_root_path(root_path):
    assert parse_json({"items": ITEMS}, root_path) == ITEMS


def test_json_key_with_a_dot():
    assert parse_json({"data.items": ITEMS}, "$.data.items") == ITEMS


def test_json_root_path_respects_sample_size():
    data = {"data": {"items": ITEMS}}
    assert parse_json(data, "$.data.items", sample_size=1) == ITEMS[:1]


def test_json_root_path_to_the_whole_document():
    assert parse_json({"name": "a"}, "$") == [{"name": "a"}]


@pytest.mark.parametrize("root_path", ["$.nope", "$.data.nope", "$.data.items.nope"])
def test_missing_json_root_path_is_an_error(root_path):
    with pytest.raises(ValueError, match="not found in JSON data"):
        parse_json({"data": {"items": ITEMS}}, root_path)


@pytest.mark.parametrize("record_path", [
    "/catalog/items/item",
    "/catalog//item",
    "/ROOT/items/item",
    "//item",
    "items/item",
])
def test_xml_record_path(record_path):
    assert parse_xml(record_path) == ITEMS
