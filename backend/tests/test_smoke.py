import pytest

from account_optimizer import __version__
from account_optimizer.cli import main


def test_version_is_set() -> None:
    assert __version__ == "0.1.0"


def test_cli_prints_version(capsys: pytest.CaptureFixture[str]) -> None:
    main()
    assert capsys.readouterr().out.strip() == f"account-optimizer {__version__}"
