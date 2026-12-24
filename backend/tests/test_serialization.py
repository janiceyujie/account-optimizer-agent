from dataclasses import dataclass
from decimal import Decimal

from account_optimizer.serialization import to_jsonable


@dataclass(frozen=True)
class _Inner:
    amount: Decimal


@dataclass(frozen=True)
class _Outer:
    name: str
    items: tuple[_Inner, ...]
    flag: bool | None


def test_decimals_become_strings_and_tuples_lists() -> None:
    obj = _Outer("x", (_Inner(Decimal("0.1")), _Inner(Decimal(24500))), None)

    assert to_jsonable(obj) == {
        "name": "x",
        "items": [{"amount": "0.1"}, {"amount": "24500"}],
        "flag": None,
    }
