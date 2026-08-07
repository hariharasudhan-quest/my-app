import argparse

import cli


def _stats_output(capsys, storage):
    cli.cmd_stats(argparse.Namespace(), storage)
    captured = capsys.readouterr()
    return captured.out.strip()


def test_stats_empty(capsys, tmp_path):
    storage = cli.Storage(path=str(tmp_path / "tasks.json"))
    assert _stats_output(capsys, storage) == "Total: 0 | Pending: 0 | Done: 0"


def test_stats_mixed(capsys, tmp_path):
    storage = cli.Storage(path=str(tmp_path / "tasks.json"))
    for title in ("a", "b", "c", "d", "e"):
        storage.add(title)
    storage.mark_done(1)
    storage.mark_done(2)
    assert _stats_output(capsys, storage) == "Total: 5 | Pending: 3 | Done: 2"


def test_stats_all_done(capsys, tmp_path):
    storage = cli.Storage(path=str(tmp_path / "tasks.json"))
    for title in ("a", "b", "c"):
        storage.add(title)
    for i in range(1, 4):
        storage.mark_done(i)
    assert _stats_output(capsys, storage) == "Total: 3 | Pending: 0 | Done: 3"


def test_stats_all_pending(capsys, tmp_path):
    storage = cli.Storage(path=str(tmp_path / "tasks.json"))
    for title in ("a", "b"):
        storage.add(title)
    assert _stats_output(capsys, storage) == "Total: 2 | Pending: 2 | Done: 0"


def test_stats_subcommand_registered():
    parser = cli.build_parser()
    actions = [a for a in parser._actions if isinstance(a, argparse._SubParsersAction)]
    subcommands = set(actions[0].choices.keys())
    assert "stats" in subcommands


def test_stats_via_cli_main(capsys, tmp_path, monkeypatch):
    monkeypatch.setenv("TASKR_DB", str(tmp_path / "tasks.json"))
    cli.main(["add", "one"])
    cli.main(["add", "two"])
    cli.main(["done", "1"])
    cli.main(["stats"])
    out = capsys.readouterr().out
    assert "Total: 2 | Pending: 1 | Done: 1" in out
