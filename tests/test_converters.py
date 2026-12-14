import json
import sqlite3
from email.message import EmailMessage
from pathlib import Path

from brainforgemd.converters.email import EmlConverter
from brainforgemd.converters.notebook import NotebookConverter
from brainforgemd.converters.sqlite import SqliteConverter
from brainforgemd.converters.subtitles import SubtitleConverter
from brainforgemd.converters.text import CodeConverter, CsvConverter, JsonConverter


def test_csv_converter(tmp_path: Path) -> None:
    path = tmp_path / "data.csv"
    path.write_text("name,value\nalpha,1\nbeta,2\n", encoding="utf-8")
    result = CsvConverter().convert(path)
    assert "| name | value |" in result.markdown
    assert result.metadata["rows_emitted"] == 3


def test_json_converter(tmp_path: Path) -> None:
    path = tmp_path / "data.json"
    path.write_text('{"b": 1, "a": 2}', encoding="utf-8")
    result = JsonConverter().convert(path)
    assert '"a": 2' in result.markdown


def test_code_converter(tmp_path: Path) -> None:
    path = tmp_path / "hello.py"
    path.write_text("print('hello')\n", encoding="utf-8")
    result = CodeConverter().convert(path)
    assert "```python" in result.markdown


def test_notebook_never_executes_cells(tmp_path: Path) -> None:
    path = tmp_path / "sample.ipynb"
    notebook = {
        "cells": [{"cell_type": "code", "source": ["raise RuntimeError('must not run')"], "outputs": [], "metadata": {}, "execution_count": None}],
        "metadata": {}, "nbformat": 4, "nbformat_minor": 5,
    }
    path.write_text(json.dumps(notebook), encoding="utf-8")
    result = NotebookConverter().convert(path)
    assert "must not run" in result.markdown


def test_eml_converter(tmp_path: Path) -> None:
    message = EmailMessage()
    message["Subject"] = "Test mail"
    message["From"] = "sender@example.com"
    message["To"] = "receiver@example.com"
    message.set_content("Hello from email")
    path = tmp_path / "mail.eml"
    path.write_bytes(message.as_bytes())
    result = EmlConverter().convert(path)
    assert "# Test mail" in result.markdown
    assert "Hello from email" in result.markdown


def test_sqlite_read_only_extract(tmp_path: Path) -> None:
    path = tmp_path / "data.sqlite"
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE things(id INTEGER, name TEXT)")
    conn.execute("INSERT INTO things VALUES (1, 'alpha')")
    conn.commit()
    conn.close()
    result = SqliteConverter().convert(path)
    assert "Table `things`" in result.markdown
    assert "alpha" in result.markdown


def test_srt_cues_keep_numbering_out_of_the_transcript(tmp_path: Path) -> None:
    path = tmp_path / "captions.srt"
    path.write_text(
        "1\n00:00:01,000 --> 00:00:02,000\nFirst line\n\n2\n00:00:03,000-->00:00:04,000\nSecond line\n",
        encoding="utf-8",
    )
    result = SubtitleConverter().convert(path)
    assert "- **00:00:01,000 --> 00:00:02,000** First line" in result.markdown
    assert "- **00:00:03,000-->00:00:04,000** Second line" in result.markdown
    assert result.metadata["cues"] == 2


def test_webvtt_skips_note_style_region_and_cue_identifiers(tmp_path: Path) -> None:
    path = tmp_path / "talk.vtt"
    path.write_text(
        "WEBVTT - demo\n\n"
        "NOTE reviewer comment\nthat spans two lines\n\n"
        "STYLE\n::cue { color: yellow }\n\n"
        "REGION\nid:fred width:40%\n\n"
        "intro\n00:00:01.000 --> 00:00:02.500 align:start position:10%\nHello there\n\n"
        "2\n00:00:03.000 --> 00:00:04.000\nSecond cue\n",
        encoding="utf-8",
    )
    result = SubtitleConverter().convert(path)
    transcript = result.markdown.split("## Transcript", 1)[1]
    assert "- **00:00:01.000 --> 00:00:02.500** Hello there" in transcript
    assert "- **00:00:03.000 --> 00:00:04.000** Second cue" in transcript
    for leaked in ("reviewer comment", "::cue", "id:fred", "intro", "align:start"):
        assert leaked not in transcript
    assert result.metadata["cues"] == 2
