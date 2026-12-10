
import ast
import math
import operator
from collections.abc import Callable
from typing import Any, ClassVar

from agentforge.core.exceptions import (
    ToolExecutionError,
    ToolValidationError,
)
from agentforge.tools.base import BaseTool, ToolResult


class CalculatorTool(BaseTool):
    """Safely evaluates basic mathematical expressions."""

    name = "calculator"
    description = (
        "Evaluates mathematical expressions using basic arithmetic."
    )

    _binary_operations: ClassVar[
        dict[type[ast.operator], Callable[[float, float], float]]
    ] = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
    }

    _unary_operations: ClassVar[
        dict[type[ast.unaryop], Callable[[float], float]]
    ] = {
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

    def validate_arguments(self, arguments: dict[str, Any]) -> None:
        super().validate_arguments(arguments)

        if set(arguments) != {"expression"}:
            raise ToolValidationError(
                "Calculator requires exactly one argument: 'expression'."
            )

        expression = arguments["expression"]

        if not isinstance(expression, str) or not expression.strip():
            raise ToolValidationError(
                "Expression must be a non-empty string."
            )

        if len(expression) > 200:
            raise ToolValidationError(
                "Expression cannot exceed 200 characters."
            )

    def _evaluate(self, node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return self._evaluate(node.body)

        if isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or not isinstance(
                node.value, (int, float)
            ):
                raise ToolValidationError(
                    "Only numeric values are allowed."
                )

            return float(node.value)

        if isinstance(node, ast.BinOp):
            binary_operation = self._binary_operations.get(type(node.op))

            if binary_operation is None:
                raise ToolValidationError(
                    "Unsupported mathematical operation."
                )

            left = self._evaluate(node.left)
            right = self._evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 100:
                raise ToolValidationError("Exponent is too large.")

            result = binary_operation(left, right)

            if not isinstance(result, (int, float)) or not math.isfinite(result):
                raise ToolValidationError(
                    "Result is not a finite real number."
                )

            return float(result)

        if isinstance(node, ast.UnaryOp):
            unary_operation = self._unary_operations.get(type(node.op))

            if unary_operation is None:
                raise ToolValidationError(
                    "Unsupported unary operation."
                )

            return unary_operation(self._evaluate(node.operand))

        raise ToolValidationError(
            "Expression contains an unsupported operation."
        )

    async def execute(self, arguments: dict[str, Any]) -> ToolResult:
        self.validate_arguments(arguments)

        expression = arguments["expression"]

        if not isinstance(expression, str):
            raise ToolValidationError("Expression must be a string.")

        try:
            syntax_tree = ast.parse(expression, mode="eval")
            result = self._evaluate(syntax_tree)

            return ToolResult(
                tool_name=self.name,
                success=True,
                output=result,
                metadata={"expression": expression},
            )

        except (SyntaxError, ZeroDivisionError, OverflowError) as exc:
            raise ToolExecutionError(
                f"Calculator could not evaluate the expression: {exc}"
            ) from exc
