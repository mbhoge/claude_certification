from __future__ import annotations

import ast
import operator
from typing import Any

from multi_tool_agent_loop.models import ToolDefinition


CALCULATOR_TOOL = ToolDefinition(
    name="calculator",
    description="Evaluate a basic arithmetic expression and return the result.",
    input_schema={
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": "Arithmetic expression, such as '42 * 2'.",
            },
        },
        "required": ["expression"],
        "additionalProperties": False,
    },
)


WEB_SEARCH_STUB_TOOL = ToolDefinition(
    name="web_search_stub",
    description="Return deterministic mock search results for a query.",
    input_schema={
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "Search query to run against the mock index.",
            },
        },
        "required": ["query"],
        "additionalProperties": False,
    },
)


TOOL_DEFINITIONS = (CALCULATOR_TOOL, WEB_SEARCH_STUB_TOOL)

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def calculator(*, expression: str) -> dict[str, Any]:
    result = _eval_numeric_expression(expression)
    return {"expression": expression, "result": result}


def web_search_stub(*, query: str) -> dict[str, Any]:
    return {
        "query": query,
        "results": [
            {
                "title": "Mock Reference Value",
                "url": "https://example.test/reference-value",
                "snippet": "The reference value for this exercise is 42.",
                "value": 42,
            }
        ],
    }


def execute_tool(name: str, tool_input: dict[str, Any]) -> dict[str, Any]:
    if name == CALCULATOR_TOOL.name:
        return calculator(expression=str(tool_input["expression"]))
    if name == WEB_SEARCH_STUB_TOOL.name:
        return web_search_stub(query=str(tool_input["query"]))
    raise ValueError(f"Unknown tool requested: {name}")


def _eval_numeric_expression(expression: str) -> float | int:
    tree = ast.parse(expression, mode="eval")
    return _eval_ast_node(tree.body)


def _eval_ast_node(node: ast.AST) -> float | int:
    if isinstance(node, ast.Constant) and isinstance(node.value, int | float):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        left = _eval_ast_node(node.left)
        right = _eval_ast_node(node.right)
        return OPERATORS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
        operand = _eval_ast_node(node.operand)
        return OPERATORS[type(node.op)](operand)
    raise ValueError("Only numeric arithmetic expressions are allowed.")
