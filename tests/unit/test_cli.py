"""Komut satırı yardımcıları ve approve komutu."""

import json

import pytest
from selenium.common.exceptions import WebDriverException

from visionguard import cli, config


def test_split_list():
    assert cli.split_list("a, b,,c") == ["a", "b", "c"]
    assert cli.split_list(None) == []


def test_selected_pages():
    assert cli.selected_pages(None) == config.PAGES
    assert [p.name for p in cli.selected_pages(["login"])] == ["login"]
    with pytest.raises(SystemExit):
        cli.selected_pages(["yok"])


def test_repeated_pages_run_once():
    assert [p.name for p in cli.selected_pages(["detail", "detail", "home"])] == ["detail", "home"]


def test_parser_defaults():
    args = cli.build_parser().parse_args(["run", "--scenarios", "overlap", "--provider", "rule_based"])
    assert args.scenarios == "overlap" and args.func is cli.cmd_run and not args.headed


def latest_run(tmp_path, monkeypatch, decision):
    current = tmp_path / "home_current.png"
    current.write_bytes(b"yeni-goruntu")
    latest = tmp_path / "latest.json"
    data = {"current": {"home": str(current)}, "decisions": {"home": decision}}
    latest.write_text(json.dumps(data), encoding="utf-8")
    monkeypatch.setattr(cli, "LATEST_FILE", latest)
    monkeypatch.setattr(config, "baseline_dir", lambda: tmp_path)


def test_approve_copies_last_capture_to_baseline(tmp_path, monkeypatch):
    latest_run(tmp_path, monkeypatch, "WARN")
    assert cli.main(["approve", "home"]) == 0
    assert (tmp_path / "home.png").read_bytes() == b"yeni-goruntu"


def test_approve_refuses_failed_page_without_force(tmp_path, monkeypatch):
    latest_run(tmp_path, monkeypatch, "FAIL")
    with pytest.raises(SystemExit, match="--force"):
        cli.main(["approve", "home"])
    assert not (tmp_path / "home.png").exists()
    assert cli.main(["approve", "home", "--force"]) == 0


def test_approve_without_run_fails(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "LATEST_FILE", tmp_path / "yok.json")
    with pytest.raises(SystemExit):
        cli.main(["approve", "home"])


@pytest.mark.parametrize(
    "error",
    [WebDriverException("net::ERR_NAME_NOT_RESOLVED"), ValueError("Görüntü boyutları farklı")],
)
def test_environment_and_configuration_errors_exit_with_2(monkeypatch, error):
    # Keşifsel testte bulundu: bu hatalar traceback ile 1 (görsel FAIL) koduyla bitiyordu.
    def broken(args):
        raise error

    monkeypatch.setattr(cli, "cmd_run", broken)
    assert cli.main(["run"]) == 2
