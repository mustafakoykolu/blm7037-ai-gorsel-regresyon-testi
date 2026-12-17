"""Komut satırı yardımcıları ve approve komutu."""

import json

import pytest

from visionguard import cli, config


def test_split_list():
    assert cli.split_list("a, b,,c") == ["a", "b", "c"]
    assert cli.split_list(None) == []


def test_selected_pages():
    assert cli.selected_pages(None) == config.PAGES
    assert [p.name for p in cli.selected_pages(["login"])] == ["login"]
    with pytest.raises(SystemExit):
        cli.selected_pages(["yok"])


def test_parser_defaults():
    args = cli.build_parser().parse_args(["run", "--scenarios", "overlap", "--provider", "rule_based"])
    assert args.scenarios == "overlap" and args.func is cli.cmd_run and not args.headed


def test_approve_copies_last_capture_to_baseline(tmp_path, monkeypatch):
    current = tmp_path / "home_current.png"
    current.write_bytes(b"yeni-goruntu")
    latest = tmp_path / "latest.json"
    latest.write_text(json.dumps({"current": {"home": str(current)}}), encoding="utf-8")
    monkeypatch.setattr(cli, "LATEST_FILE", latest)
    monkeypatch.setattr(config, "baseline_dir", lambda: tmp_path)
    assert cli.main(["approve", "home"]) == 0
    assert (tmp_path / "home.png").read_bytes() == b"yeni-goruntu"


def test_approve_without_run_fails(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "LATEST_FILE", tmp_path / "yok.json")
    with pytest.raises(SystemExit):
        cli.main(["approve", "home"])
