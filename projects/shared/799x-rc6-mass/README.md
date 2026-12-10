# 799X W-RC6 mass restoration v1

Output: **799X RC6 Mass Restored v1.w3x**

This restores **footman spawning and the mass lifecycle**, not hero balance, XP
catch-up, items, Colossals, other troop production or mode selection.
No proposed Colossal/catch-up XP bonus has been added.

## Inputs

- Protected current-map baseline: `release/799X Spell Fixes v3.w3x`
  - SHA-256 `d44f0c87fb48928437cced785fe38aa3b75d5287bbf70d104e60e9c4b6483151`
- Original donor: `Reforged_Footmen_Frenzy_v7.9.9W-rc6.w3x`
  - SHA-256 `830b60abd5c7cae999b5b562925d7a54c2b5ed96238277f7431eab9660bc409a`
  - Exact relevant function source is retained in `rc6-footman-reference.j`;
    `reference.json` pins its hash. The full donor remains in the existing Maps library.
- Result:
  - SHA-256 `972e9622000930c2614e6843d9ed20df92834c04cf9009694967403251a6d1c9`

## Why this feature owns its baseline and source overlay

The main `projects/799x/src` checkout differs substantially from the installed
Spell Fixes v3 map. It contains user work that this iteration must not overwrite.
The main release v85 is also older than the installed current map.

Build from this feature's complete baseline and `src` overlay. Do not substitute
the main project's source or rebuild from the old release v85. The old installed
map must be archived by the standard installer, never overwritten without recovery.
Only Shared Balance 799X is targeted; League, Solo, FFA and Mini are untouched.

## Restoration

Only three functions differ from Spell Fixes v3:

1. `Trig_eight_Actions` is restored from W-RC6, restricted to production slot zero.
   All original footman guard/stat/protection/autosend/level behavior is retained.
   The only additional statement registers new footmen in the existing `AXArmy`
   group to keep the current map's army bookkeeping correct. It does not impose
   the newer global army cap or clip W's original full spawn batch.
2. `FFGS_ProcessIndex` routes slot zero to that preserved action and returns
   **before** the new spawn/cap/staging path. Other production slots are untouched.
   The existing scheduler supplies the same eight-second interval. The old
   eight GUI trigger remains disabled, preventing a second regular spawn source.
3. `F35_MassEnabled` returns false, disabling the newer hidden/paused center-wall
   staging. Footmen visibly build up at their own base, as in W.

W's mass start, protection removal, autosend, bonus spawn and end actions and
their callback/condition helpers are token-checked against the donor. Preserved:

- Eight-second normal production, with the original pre-mass batch count.
- Ninety-second premass and the original visible base buildup.
- Bonus batches 3, 4, 5, 4, 4, 20 seconds apart, starting five seconds before mass.
- Original mass-start release/protection removal, one-unit regular batches and
  public-mode beast-scroll action.
- Normal mass duration 148.5 seconds and original end/autosend-off behavior.
- W's production toggle, living-base, base-type and living-footman-count guards.
- W's slot-zero combat/bounty/XP-level assignments.
- No new center-wall staging or added mass-speed charge on the active restored path.

## Build and verify

Run from the repository root with the configured working Python installation:

```powershell
& '<python>' projects/shared/799x-rc6-mass/restore.py prepare
& '<python>' projects/shared/799x-rc6-mass/restore.py build
& '<python>' projects/shared/799x-rc6-mass/test_restore.py
& '<python>' projects/shared/799x-rc6-mass/restore.py verify
```

`prepare` refuses to overwrite an already built output; use a new version for a
subsequent gameplay iteration. It creates `build/799x-rc6-mass-v1` and snapshots
the existing editable payload hashes. `build` invokes the repository's unmodified
`tools/build_map.py` against an isolated build root. The normal pjass compile,
header creation, ward-kit check and source roundtrip checks still run.

The feature-specific verifier reads **all 1,424 original archive entries**,
including unidentified/protected entries, and permits content changes only in
`war3map.j` and `war3map.w3i`. The original checkout payload hashes must match.
The client title/header are updated without changing other map-info fields.

The nine regression tests cover donor branch parity, the single spawn route,
slot-zero stats, actual emitted boolean guards, W's cap boundary, protection /
autosend / XP-level conditions, mass callbacks, bonus timing and unrelated XP /
Colossal code preservation. Translated guards and a timing model are **not a live
Warcraft III match or an engine/pathing test**.

## Delivery and backups

Install the already validated output with the repository installer:

```powershell
.\tools\Install-Wc3Map.ps1 `
  -Source 'build\799x-rc6-mass-v1\build\799x\799X RC6 Mass Restored v1.w3x' `
  -Channel Tests -MapType 799X -TestTrack 'Shared Balance'
```

Verify identical new hashes in Tests/799X/Shared Balance and Maps/799X, exactly one
active map in each, and preservation of Spell Fixes v3 under both archive roots.
Record delivery with `tools/iteration_backup.py --initial --note '<description>'`
as required for a directly installed verified build.

Evidence is copied into `evidence/` after delivery. No live Warcraft III testing
has been performed for this restoration.
