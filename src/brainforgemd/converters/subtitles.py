from __future__ import annotations

import re
from pathlib import Path

from ..models import ConversionResult
from ..utils import clean_text, decode_text
from .base import Converter

# WebVTT blocks that carry no spoken text: comments, cue styling and region setup.
_VTT_NON_CUE_BLOCK = re.compile(r"^(NOTE|STYLE|REGION)(\s|$)")
_TIMING = re.compile(r"^(\S+?\s*-->\s*\S+)")


class SubtitleConverter(Converter):
    name = "subtitles"
    extensions = frozenset({".srt", ".vtt"})

    def convert(self, path: Path) -> ConversionResult:
        text, encoding = decode_text(path.read_bytes())
        text = clean_text(text)
        if path.suffix.lower() == ".vtt":
            text = re.sub(r"^WEBVTT[^\n]*\n+", "", text)
        blocks = re.split(r"\n\s*\n", text.strip())
        out = [f"# {path.stem}", "", "## Transcript", ""]
        cues = 0
        for block in blocks:
            lines = [line for line in block.splitlines() if line.strip()]
            if not lines:
                continue
            has_timing = any("-->" in line for line in lines)
            if not has_timing and _VTT_NON_CUE_BLOCK.match(lines[0]):
                continue
            # A cue may start with an identifier: a number in SRT, any text in WebVTT.
            if lines[0].isdigit() or ("-->" not in lines[0] and len(lines) > 1 and "-->" in lines[1]):
                lines = lines[1:]
            if not lines:
                continue
            timing = ""
            if "-->" in lines[0]:
                # Keep only "start --> end"; WebVTT cue settings such as align:start are layout.
                match = _TIMING.match(lines[0])
                timing = match.group(1) if match else lines[0]
            cue_text = " ".join(lines[1:] if timing else lines).strip()
            if cue_text:
                cues += 1
                out.append(f"- **{timing}** {cue_text}" if timing else f"- {cue_text}")
        return ConversionResult("\n".join(out) + "\n", self.name, path.stem, {"encoding": encoding, "cues": cues})
