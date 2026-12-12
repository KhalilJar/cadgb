import cadgb
from cadgb import cli


def test_build_sample_is_clean():
    dwg, sheet = cli.build_sample()
    assert cadgb.lint(dwg.doc) == []
    info = dwg.inspect()
    assert info["dimensions"] >= 3
    assert info["entities"] > 50


def test_cli_sample_writes_dxf(tmp_path):
    out = tmp_path / "sample.dxf"
    code = cli.main(["sample", "-o", str(out), "--paper", "A3", "--scale", "50"])
    assert code == 0
    assert out.exists()


def test_cli_check_reads_back(tmp_path, capsys):
    out = tmp_path / "sample.dxf"
    cli.main(["sample", "-o", str(out)])
    capsys.readouterr()
    code = cli.main(["check", str(out)])
    assert code == 0
    printed = capsys.readouterr().out
    assert "entities=" in printed


def test_cli_without_command_prints_help(capsys):
    assert cli.main([]) == 0
    assert "usage" in capsys.readouterr().out.lower()
