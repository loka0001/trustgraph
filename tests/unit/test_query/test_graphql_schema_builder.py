"""
Unit tests for the GraphQL schema built from RowSchema definitions
"""

import pytest

from trustgraph.query.graphql import GraphQLSchemaBuilder
from trustgraph.schema import RowSchema, Field


SCHEMA = RowSchema(
    name="invoices",
    fields=[
        Field(name="id", type="string", primary=True),
        Field(name="paid", type="boolean"),
        Field(name="total", type="float"),
    ],
)


async def run_query(row):
    """Run a real GraphQL query over one stored row (all values are text)"""

    async def query_rows(*args):
        return [row]

    builder = GraphQLSchemaBuilder()
    builder.add_schema("invoices", SCHEMA)

    return await builder.build(query_rows).execute(
        "{ invoices { id paid total } }",
        context_value={"workspace": "w", "collection": "c"},
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("stored, expected", [
    ("True", True),
    ("true", True),
    ("1", True),
    ("False", False),
    ("false", False),
    ("0", False),
])
async def test_boolean_fields_are_returned(stored, expected):
    result = await run_query({"id": "a", "paid": stored, "total": "9.5"})

    assert result.errors is None
    assert result.data == {
        "invoices": [{"id": "a", "paid": expected, "total": 9.5}]
    }


@pytest.mark.asyncio
async def test_missing_boolean_is_null():
    result = await run_query({"id": "a"})

    assert result.errors is None
    assert result.data["invoices"][0]["paid"] is None


@pytest.mark.asyncio
async def test_unknown_boolean_text_is_still_reported():
    result = await run_query({"id": "a", "paid": "maybe"})

    assert "non boolean value" in result.errors[0].message
    assert result.data["invoices"][0]["paid"] is None


@pytest.mark.asyncio
async def test_boolean_text_in_a_string_field_is_unchanged():
    result = await run_query({"id": "true", "paid": "true"})

    assert result.data["invoices"][0] == {
        "id": "true", "paid": True, "total": None,
    }
