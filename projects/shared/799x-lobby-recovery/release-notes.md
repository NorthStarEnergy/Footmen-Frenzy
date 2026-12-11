# 799X RC6 Balance Recovery

This is the newest **NorthStar 799X Shared Balance test candidate**. It repacks Shared Balance v8 on the Hero Test 1 archive that successfully reached a match. The original hotkey editor is retained; the redesigned HUD is excluded.

- Personal draft taverns appear 320 units from each base toward the centre at 70% scale.
- RC6-style footman opening: visible eight-second batches, 90-second premass, original bonus waves and autosend cutoff. The normal 799X tech unlocks remain 4:00, 9:00 and 12:00.
- Shared Balance v8 production intervals, including a 7.5-second Knight, an eight-second Dark Knight and Warlocks in slots 10 and 40.
- Berserker attack interval is 1.15 seconds; its passive adds 0.5 HP/sec. Burning Archer regenerates 1 mana/sec.
- Both Abominations have Cannibalize on C with a 120-second cooldown. Peasant Blink, Build and Repair use Z, X and C.
- Carries forward the earlier v8 hero, spell and tooltip changes.

## Verification and install

The map script compiled, and all 1,426 non-bookkeeping archive payloads were compared against Shared Balance v8. The only differences were the names in the JASS configuration and map info. SHA-256 of `799X RC6 Balance Recovery.w3x`: `481b95914559773c134614895ba5d926b263aa6430248961de2a247cc24034ca`.

The candidate has **not** been confirmed to start from the Warcraft III lobby. The isolated automated run stopped because Battle.net did not start. Hero Test 1 remains the active local fallback. To test without replacing it, put the candidate in a separate subfolder under `Documents/Warcraft III/Maps/Tests/799X` and create a fresh lobby.

This build uses NorthStar's Shared Balance sources. It is not a port of these changes into the League source branch.
