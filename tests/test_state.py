from __future__ import annotations

import json
from pathlib import Path

import pytest

import brainforgemd.state as state_module
from brainforgemd.pipeline import Pipeline, PipelineSettings
from brainforgemd.state import STATE_VERSION, load_state, save_state

EMPTY = {"version": STATE_VERSION, "files": {}}


def _state_file(output_root: Path) -> Path:
    path = output_root / ".brainforgemd" / "state.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def test_missing_state_starts_empty(tmp_path: Path) -> None:
    assert load_state(tmp_path) == EMPTY


def test_save_then_load_round_trips_without_leftover_temp_file(tmp_path: Path) -> None:
    state = {"version": STATE_VERSION, "files": {"notes/été.txt": {"sha256": "abc"}}}
    save_state(tmp_path, state)
    assert load_state(tmp_path) == state
    assert [p.name for p in (tmp_path / ".brainforgemd").iterdir()] == ["state.json"]


@pytest.mark.parametrize(
    "raw",
    [
        pytest.param(b'{"version": 2, "files": {"\xff": 1}}', id="invalid-utf8"),
        pytest.param(b'{"version": 2, "files": {', id="truncated-json"),
        pytest.param(b"[]", id="not-an-object"),
        pytest.param(json.dumps({"version": 1, "files": {}}).encode(), id="old-version"),
        pytest.param(json.dumps({"version": STATE_VERSION, "files": []}).encode(), id="files-not-a-mapping"),
    ],
)
def test_damaged_state_falls_back_to_empty(tmp_path: Path, raw: bytes) -> None:
    _state_file(tmp_path).write_bytes(raw)
    assert load_state(tmp_path) == EMPTY


def test_oversized_state_is_not_read(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _state_file(tmp_path).write_text(json.dumps({"version": STATE_VERSION, "files": {"a": {}}}), encoding="utf-8")
    monkeypatch.setattr(state_module, "MAX_STATE_BYTES", 8)
    assert load_state(tmp_path) == EMPTY


def test_pipeline_rebuilds_after_state_file_is_corrupted_with_binary_bytes(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    (source / "note.txt").write_text("hello", encoding="utf-8")
    output = tmp_path / "output"
    assert Pipeline().run(source, output, PipelineSettings()).converted == 1

    _state_file(output).write_bytes(b"\xff\xfe\x00garbage")

    assert Pipeline().run(source, output, PipelineSettings()).converted == 1
    assert load_state(output)["files"]
