"""Convert calculator results to JSON-ready values.

Amounts become decimal strings, never floats, so no precision is lost on the way out.
"""

from dataclasses import fields, is_dataclass
from decimal import Decimal
from typing import Any


def to_jsonable(obj: Any) -> Any:
    """Recursively convert dataclasses, tuples and ``Decimal`` to JSON-ready values."""
    if isinstance(obj, Decimal):
        return str(obj)
    if is_dataclass(obj) and not isinstance(obj, type):
        return {f.name: to_jsonable(getattr(obj, f.name)) for f in fields(obj)}
    if isinstance(obj, dict):
        return {str(k): to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, list | tuple):
        return [to_jsonable(v) for v in obj]
    return obj
