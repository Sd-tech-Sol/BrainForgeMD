# Changelog

*Read this in [French / en français](CHANGELOG.fr.md).*

All notable BrainForgeMD changes are documented here.

## Unreleased

## 0.1.1 - 2026-12-26

### Fixed

- Package metadata now names the author, Sébastien Dubé, and points to the `Sd-tech-Sol/BrainForgeMD` repository
  (the 0.1.0 wheel still carried the former account name).
- A `state.json` that is not valid UTF-8 no longer stops the run: the state is rebuilt and everything is converted
  again, like the other damaged cases.
- WebVTT subtitles no longer copy `NOTE`, `STYLE` and `REGION` blocks, cue identifiers or cue settings into the transcript.

## 0.1.0 - 2026-09-04

### Added

- Recursive mixed-file to Markdown corpus pipeline.
- Stable document, version, and chunk identities with SHA-256 provenance.
- RAG chunk exports.
- Structural GraphRAG node and edge exports.
- Built-in converters for text, source code, structured data, tables, HTML, notebooks, email, subtitles, SQLite, Parquet, and safe archives.
- Optional Docling and MarkItDown backends for rich documents and media.
- Incremental conversion state for unchanged sources.
- Archive traversal, nesting-depth, file-count, and expanded-size protections.
- Self-output exclusion.
- Common build, cache, VCS, and environment directory exclusions.
- Symlink skipping by default.
- Cross-platform testing on Windows, macOS, and Linux.
- Python 3.11, 3.12, and 3.13 CI coverage.
- Automated package build workflow.
- English-first public documentation with French translations.
- Explicit AI-assisted development disclosure.

### Fixed before first public release

- Cross-platform archive path validation on Windows short-path aliases and macOS `/var` → `/private/var` path resolution.
- Ruff violations found by the first CI run.
- GitHub Actions runtime versions updated to Node 24-compatible actions.
- Installation documentation corrected to use the GitHub repository until a package registry release exists.

### Current release status

Version `0.1.0` is present in the source package metadata, but no tagged GitHub release and no PyPI package have been published yet.
