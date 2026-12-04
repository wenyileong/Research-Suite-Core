# Changelog

## 0.5.0 (4 December 2026)

The suite side of the Lab's integration proposals (`docs/SUITE_INTEGRATION.md` in the Lab).

- Finding the Lab: the folder its installer records in the registry (`HKCU\Software\InternationalTaxNetworkLab\InstallDir`) is now read, and for every tool the recorded folder comes before the usual install folder, which is only a guess.
- Opening the Lab: *Open the Lab* (Tools page and Lab page) passes the current project with `--import` and the window's language with `--language` (`en-GB` or `zh-Hans`), so the Lab opens on the same project in the same language. Arguments are passed as a list, never through a shell.
- Lab exports: an `export.json` beside the CSV files records the project, the release and import settings it came from, the store's content identifier, the core version and schema generation, and a SHA-256 hash of each CSV file, so provenance survives the folder being moved. The Lab reads only the CSV files, so earlier Lab versions are unaffected.
- Import notes: reports now carry `note_codes` (a code and parameters per note) beside the English `notes`, and the Import page shows them in English or Simplified Chinese. Reports from earlier versions still show their English notes.
- Tests that every note has a text in every language with the same placeholders, that arguments reach a launched tool intact, that the registry is read before the usual install folder, and that `export.json` matches the files written.
- 118 tests.

## 0.4.0 (24 October 2026)

- The launcher becomes the suite's workspace: a sidebar of seven pages (Tools, Project, Import, Review, Data, Lab and snapshots, Check), each with a line on what it is for, in English and Simplified Chinese.
- Tools page: a four-step guide (project, import, review, Lab) that ticks itself off.
- Import page: release folder picker, the assumptions as explained options, import in the background with progress, results with counts and plain-language reasons for every row set aside; invented example data to try without a release.
- Review page: holders and places needing a jurisdiction, with suggestions, a searchable picker and *use all suggestions*; choices saved in the project and the release imported again. Revenue conflicts listed.
- Data page: searchable ownership, control and revenue tables; double-click a row to open its source document.
- Lab and snapshots page: export in the Lab's format, open the Lab, take, list and verify snapshots. Check page: whole-project check with errors and warnings.
- `rscore.services`: every capability as one function shared by the command line and the window. `rscore.demo`: the invented example release.
- Safeguards: tests that every command has a window action, that every text key and rejection reason exists in both languages, and a self-test of every page and the example import, run under a virtual display in the test workflow and on the packaged exe in the Windows build. `docs/interface_guidelines.md`.
- Control relations no longer warn that no stake is reported.
- 110 tests.

## 0.3.0 (24 October 2026)

- A-share Company Intelligence importer (`python -m rscore import-ashare`): maps listed companies, shareholders, subsidiaries, controlling shareholders, control chains and annual revenue into the shared store, with a source record per disclosure document and page. Natural persons are excluded and never named in the store or reports. Misparsed rows are rejected with reasons: shifted shareholder tables (whole table), stakes outside (0, 100], stakes summing above 100, revenue candidates that disagree, implausibly small revenue.
- Place-name matcher (`rscore.places`): Chinese and English names to jurisdiction codes; unmatched or ambiguous places go to review with a suggestion. Aliases seeded into `jurisdiction_aliases`.
- Review loop: `review_jurisdictions.csv` filled in and passed back with `--overrides`; `review_revenue.csv` for conflicting revenue.
- Command line `python -m rscore` with `import-ashare`, `export-lab`, `snapshot` and `validate`.
- Findings from the first live release (`docs/findings/ashare_release_20261023.md`): shifted shareholder tables, a missed pseudonymisation, and revenue scale and digit errors in the scraper.
- 98 tests, including the Lab's own importer accepting an imported example group.

## 0.2.0 (23 October 2026)

- Suite launcher, `ResearchSuite.exe`: one window that finds the three tools (saved location, beside or inside the launcher's folder, the usual install folder, or the registry) and opens them; Locate saves a tool's location; English and Simplified Chinese interface; settings in `%APPDATA%\ResearchSuite\launcher.json`.
- Suite icon, with its editable SVG source and a script that redraws every size.
- Windows packaging: PyInstaller specification with version information, third-party notices generated from the build environment, `build_windows.bat`, and a GitHub Actions workflow that tests, builds, smoke-tests and uploads the exe.
- Third-party notices fall back to the official Tcl and Tk licence texts (`packaging/licences/`) where the build Python does not ship them, as on GitHub's Windows runners for Tcl.
- Test workflow on Python 3.11 to 3.13. 70 tests in all.

## 0.1.0 (23 October 2026)

First version: Phase 1 of the development roadmap and the first part of Phase 2.

- Licence audit of the three existing tools (`docs/licence_audit_2026-10-23.md`). No copyleft code is bundled in any distributed build; the Lab's build should add full third-party licence texts.
- Clean-room process, specification template and inspiration register.
- Data model specification v1, aligned with the International Tax Network Lab's conventions and validation rules.
- `rscore` package (standard library only): conventions, schema of 15 content tables, SQLite store with migrations and validated writes, jurisdiction registry, canonical hashing, snapshot export and verification, and export to the Lab's dataset format.
- 60 tests, including an optional check against the Lab's own importer.
