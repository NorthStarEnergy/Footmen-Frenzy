# Soviet Sniper balance — December 10, 2026

Applied to the exact installed Mask 400 Roster predecessors for 799X, Solo Foots,
and FFA Foots. `inputs.json` records their hashes. The complete predecessors and
editable changed payloads are preserved under `build/sniper-balance-v1/projects`.
The repository's original project snapshots were not overwritten.

## Approved balance changes

Values follow ability ranks from lowest to highest.

| Spell | Property | Before | After |
|---|---|---|---|
| Reposition | Rank 1 invisibility movement bonus | 20% | 10% |
| Reposition | Fade time | 0/0/0/0/0.6/0.6 seconds | 0.75 seconds at every rank |
| Reposition | Post-invisibility attack-speed buff duration | 5/6/7/8/9/10 seconds configured | 5 seconds at every rank |
| Faerie Fire | Armor reduction | 3/5/7/10/12/16 | 3/4/5/6/8/10 |
| Searing Shot | Scripted damage | 150/250/325/400/500/700 | 125/200/275/350/450/550 |
| Searing Shot | Hero stun | 1.5/1.75/2/2.25/2.5/3 seconds | 1/1.25/1.5/1.75/2/2 seconds |
| Searing Shot | Additional stun damage at ranks 5–6 | 300 configured | 0 |
| Searing Shot | Additional Carrion Swarm damage at ranks 5–6 | 200 configured | 0 |
| Golovu Shot | Damage-line sampling endpoint | 3250/3500/3750 | 1500/1750/2000 |
| Golovu Shot | Scripted damage | 450/600/900 | 450/600/900, unchanged |

The line remains sampled in 50-unit steps with a 110-unit hit radius. The endpoint
values above describe the final sample center; the existing hit radius extends
beyond it. Projectile visualization now ends at the corresponding line endpoint.

Reposition's rank 2–6 invisibility movement bonuses remain 15/20/25/30/35%.
Attack-speed amounts remain 25/50/70/80/90/100%. Its post-invisibility movement
bonus shares the same native buff, so that bonus also lasts five seconds.
Invisibility duration, bonus attack damage, mana cost, and cooldown are unchanged.

## Implementation corrections

- Reposition now reads its actual `AREW` spell rank and checks its actual `REPO`
  invisibility buff. A fade guard prevents awarding the secondary buff during
  the 0.75-second transition. Recasting removes the preceding secondary buff.
- Reposition saves and restores original attack ranges and acquisition range
  on expiry/death, replacing the previous hard-coded 300/350 resets. Its existing
  temporary 700 attack-range setting is retained.
- The secondary Reposition dummy spell has explicit zero mana, cooldown, and
  cast time at every rank, with a five-second normal and hero duration.
- Sniper uses a dedicated Faerie Fire copy, `Asnf`; original `Afae` records are
  byte-identical to the predecessors.
- Searing Shot's native template damage/geometry is disabled at every rank;
  its scripted projectile supplies the damage. Its stun dummy has zero damage,
  mana, and cooldown at every rank. Normal-unit stun settings are unchanged.
- Golovu Shot is explicitly limited to its three implemented ranks. Unused
  rank 4–6 fields were removed, and native Shockwave damage is zero.
- Tooltips updated for the new settings and corrected runtime descriptions.

## Validation and delivery

The standard `tools/build_map.py` compiled each changed JASS script with pjass,
verified archive roundtrip bytes, and compared untouched named entries with the
complete baseline. `verify.py` checked packed spell values, three-map parity,
tooltips, permitted object/function changes, the untouched original Faerie Fire,
Soldier's Mask at 400 gold, and Blooddancer's absent unit definition.

The validated outputs were delivered with `tools/Install-Wc3Map.ps1`, preserving
the previous test and main copies. Matching SHA256 values and one active map
per selected folder were verified. League and live Foots folders were not changed.

- `Maps/Tests/799X/Shared Balance/799X Sniper Balance v1.w3x`
- `Maps/Tests/Solo Foots/Shared Balance/Solo Foots Sniper Balance v1.w3x`
- `Maps/Tests/FFA Foots/FFA Foots Sniper Balance v1.w3x`

Each has an identical copy directly inside its corresponding `Maps/<family>`.
The local test-map wiki is regenerated from these installed builds.

Evidence: `build/sniper-balance-v1/sniper-verification.json`,
`build/sniper-balance-v1/delivery-verification.json`, and the build verification
JSON alongside each output. These are static checks; no live game testing was performed.
