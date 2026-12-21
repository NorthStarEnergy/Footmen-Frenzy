# Footmen Frenzy handoff

## 799X League map pushes

1. **Part 1 (v10)** keeps the gameplay changes through League v8 and enables League Guardian (`H043`) in taverns and Single Draft. His spells are Time Warp, Force Field, Psionic Recall and Guardian Shield. Keep the Stats button and hotkey editor off as in v9.
2. **Part 2** starts from Part 1. Add Gragas and Gul’Dan, then restore the Stats button with Hotkeys accessible from Stats. Enable both `stats_panel` and `hotkeys_panel` under `settings.ui` in the League project. Check both heroes in the pick pool and test spell and item rebinding in a lobby.

## December 10, 2026 snapshot

Resume in the existing Footmen Frenzy repository. The working checkout was on `Units` when this handoff was written. Start with [AGENTS.md](AGENTS.md) and the [iteration changelog](CHANGELOG.md). The last completed work set up source checkpoints for 799X, Solo Foots, and FFA Foots. The next gameplay change is open.

## Choose the starting map

These filenames were observed under local `Documents/Warcraft III/Maps/Tests` on December 10. The release baseline column identifies the protected archive used by the builder. Check the requested family and track before editing, especially if the next change targets League.

| Family | Release baseline | Installed Shared Balance or FFA test | Installed League test |
|---|---|---|---|
| 799X | Shared Fixes v85 | 799X Spell Fixes v3.w3x | 799X League Recovered Troops Charge 12s.w3x |
| Solo Foots | UPDATE09 | Solo Foots Spell Fixes v3.w3x | Solo Foots League Recovered Troops Charge 12s.w3x |
| FFA Foots | v17 | FFA Foots Spell Fixes v3.w3x | — |

Read the selected family’s `projects/<project>/project.json`. Before carrying forward a fix from an installed map, compare the relevant installed payload with the editable source. This handoff records the installed filenames only. Mini Foots is shelved and standalone 799-CASINO is retired.

## Finish the next iteration

1. Preserve existing workspace edits. Make the requested change in the appropriate source and give the new test a distinct filename.
2. For Shared Balance or FFA, use the normal build entry point. For example, substitute the chosen filename and actual change summary in `.\Build-Map.ps1 -Project 799x -Name '<new filename>.w3x' -ChangeNote '<what changed and why>'`. The builder checks the archive, installs the map and verifies the test and main copies. League has a separate install track documented in [README.md](README.md).
3. For source-only work or a directly installed verified build, record the iteration with `python tools/iteration_backup.py --initial --note "<what changed and why>"`. For a queued transfer, use `python tools/iteration_backup.py --retry`.
4. Report the delivered filename, verification result, and whether anyone tested it in Warcraft III. No live gameplay test was performed for this handoff.

## Recover the source

The first combined checkpoint is Git commit `13515f1c2447ebffe10730aa6786791479892003`. Later checkpoints appear on the [GitHub backup branch](https://github.com/NorthStarEnergy/Footmen-Frenzy/tree/codex/footmen-iterations). Use Git LFS when restoring from GitHub. RYAN holds independently extractable dated ZIPs and a copy of the changelog under `\\RYAN\Users\Ryan1\Transfer\Footmen Frenzy`. Restore into a fresh folder to preserve the current workspace.
