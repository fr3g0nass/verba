import pytest

import verba
from verba.cli import main


def test_version_is_defined():
    assert verba.__version__


def test_cli_version(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert verba.__version__ in capsys.readouterr().out
