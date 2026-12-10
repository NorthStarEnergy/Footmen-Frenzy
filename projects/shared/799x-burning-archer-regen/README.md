# Burning Archer mana regeneration — 799X v2

Change **only Burning Archer (`nskf`) base mana regeneration from 2 to 1 mana/sec**.
Starting/max mana remain 150/150. Burning Arrows still costs 7 mana per shot.
The RC6 mass restoration, hero balance, spawning, XP and Colossals are preserved.

## Baseline and isolated source

Baseline: `799X RC6 Mass Restored v1.w3x`, SHA-256
`972e9622000930c2614e6843d9ed20df92834c04cf9009694967403251a6d1c9`.
The complete protected baseline is in `release/`; `src/` is an overlay.
The existing main `projects/799x/src` contains different user work and is not
overwritten. Only the Shared Balance 799X test/main slots are updated.

Output: **799X RC6 Mass Archer Regen v2.w3x**.

Run `change.py prepare`, `change.py build`, and `change.py verify` with the
working Python installation from the repository root. The script invokes the
repository's unmodified builder in `build/799x-burning-archer-regen-v2`.
It depends on the prior `799x-rc6-mass` feature for read-only archive enumeration
and existing-checkout preservation checks.

Verification checks the field value and absence of a Skin override, preserves
the script byte-for-byte, confirms 150/150 mana and 7-mana arrows, and compares
every original archive entry. Reversing this one field must recover the old
unit payload exactly. Only `war3map.w3u` and the map title/info are changed.

Install the validated output with `tools/Install-Wc3Map.ps1 -Channel Tests
-MapType 799X -TestTrack 'Shared Balance'`, run `change.py delivery`, then record
the direct-install iteration with `tools/iteration_backup.py --initial --note`.
Both active copies must have matching hashes; the prior v1 copies are archived.

Evidence is retained in `evidence/`. No live Warcraft III game was tested.
