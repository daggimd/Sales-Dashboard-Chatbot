"""
Tests for the add, subtract and divide tools (Lab 5, Tasks 4-5).
Property-based tests run each check against many generated inputs.
"""

import pytest
from hypothesis import given, strategies as st

from reasoning_agent.tools import add, subtract, divide, execute_tool, get_tool_definitions

finite = st.floats(allow_nan=False, allow_infinity=False)


@given(a=finite, b=finite)
def test_add_correctness(a, b):
    """For any two numbers, add(a, b) equals a + b."""
    assert add(a, b) == a + b


@given(a=finite, b=finite)
def test_add_is_commutative(a, b):
    """Order doesn't matter for addition: a + b == b + a."""
    assert add(a, b) == add(b, a)


@given(a=finite, b=finite)
def test_execute_tool_add(a, b):
    """The router returns the sum as a string the model can read."""
    assert float(execute_tool("add", {"a": a, "b": b})) == a + b


@given(a=finite, b=finite)
def test_subtract_correctness(a, b):
    assert subtract(a, b) == a - b


@given(a=finite, b=finite.filter(lambda x: x != 0))
def test_divide_correctness(a, b):
    assert divide(a, b) == a / b


@given(a=finite)
def test_divide_by_zero_returns_error(a):
    """Dividing by zero returns an error message instead of crashing."""
    assert divide(a, 0) == "Error: cannot divide by zero"


def test_execute_tool_divide_by_zero():
    assert execute_tool("divide", {"a": 5, "b": 0}) == "Error: cannot divide by zero"


def test_all_tools_have_schemas():
    names = {t["function"]["name"] for t in get_tool_definitions()}
    assert names == {"multiply", "add", "subtract", "divide"}


def test_unknown_tool_raises():
    with pytest.raises(ValueError):
        execute_tool("power", {"a": 2, "b": 3})


def test_missing_parameter_raises():
    with pytest.raises(ValueError):
        execute_tool("subtract", {"a": 2})