# 799X W-RC6 Rewards v3

This is the December 15 League test build. The [install record](installed.json) lists matching League copies, the archived v2 pair and unchanged Shared Balance copies.

| Change | In this build |
|---|---|
| Pro | All players start with 140 gold. F3, `-pool` and the Allies menu work immediately for allied transfers. The Colossal vote still chooses 5 or 10 waves. |
| Public | Ten Colossal waves, including No Pool, bot-hosted and host-timeout games. Public voting, 100 starting gold and the 230-second trading delay when pooling is enabled remain. |
| Fortification Aura | The starting base and both Tier 1 branches of Human, Orc, Night Elf and Undead give nearby friendly units +4.5 armor within 1,000 range until 5:30. The tooltip shows the restored value. |
| Militia | Both Human Tier 2 paths have 950 base HP. The object and both base descriptions agree. Armor and attack speed are unchanged. |
| Ring of J33bus | The Altar of Legends still charges 40,000 gold. The Ring still gives 70% cleave in a 250 radius. |

## Rebuild and verify

Use the [complete patch](main-to-rewards-v3.patch) once on CptBeefheart42 commit `8c04031bfc592395e7d2a8a7af4ae88de56b9c2a`. If patches 1 through 15 are already applied, use only [the v2 to v3 patch](16-league-balance.patch). Both paths were applied and reversed locally. The [rebuild record](rebuild.json) contains the checksums and file list.

With PATCH set to the chosen absolute patch path and the upstream build tools installed, run

~~~sh
git -c core.whitespace=cr-at-eol apply --check "$PATCH"
git -c core.whitespace=cr-at-eol apply "$PATCH"
python3 tools/ff build 799x --name "799X W-RC6 Rewards v3.w3x"
~~~

The patch includes a release check for the map and its ZIP copy. It verifies the Ring price and shop, Militia health, Fortification values and base assignments, Pro pooling delay and 127 reviewed functions, including the start and wave rules. The [local verification](verification.json) passed for v3 and rejected both v2 and a partial build. All 1,445 archive entries were compared against v2. The upstream compiler and five settings and Ring tests passed, as did [183 simulation checks](simulations.md). The tests use a simulated Warcraft environment. In-game performance, native aura application, multiplayer behavior and upstream CI still require verification.

The earlier XP discrepancy for 11 troop types and the potential same-team hill recapture remain open. Neither was changed in this iteration.
