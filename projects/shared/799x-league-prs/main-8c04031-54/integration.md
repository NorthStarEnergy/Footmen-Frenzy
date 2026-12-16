## Changelog
- none

## CptBeef’s integration guide for the 54 selected reviews

This replaces the old dev and 50-review instructions. The **four new reviews** are #84 for neutral hill income on both maps, #85 for fourth hill timing on 799X, #86 for idle cleanup on 799X and #87 for Windows test portability. The revised code heads are #24, #25, #44, #81 and #80. The reminder and Single Draft checks in #51 and #52 were also reverified. Older test totals in untouched PRs are historical.

### Priorities

1. Review #84 with #24. The previous team earned gold after a stage change. The income timer now stops on a neutral rebuild. #24 excludes dead bases, computers and departed players from payments and handles a queued tick. The Destroyer's Collect Gold follows the pooling lock, including No-Pool. Destroy still pays out once.
2. Review #86 alongside the immediate cleanup in #24. Check late units, repeated eliminations and frame times in a real lobby. Review #85 for the proposed 45-minute stage measured from the first hill spawn. Solo keeps its own schedule.
3. Use #51 for stale reminders, #52 for stale Random offers and #81 for All Random repicks. Use the revised #44 for five scripted spell fixes in standard and League. Its remaining 22 records are optional. #25 keeps its earlier troop numbers and fixes object text round trips. #87 changes test fixtures only.
4. Take #54 before the hero tests and #80 last. Leave #27 and #31 through #42 out. #80 replaces #27 and #54 through #65 replace #31 through #42 in order. Every selected branch is a single commit on `8c04031bfc592395e7d2a8a7af4ae88de56b9c2a`. Use your normal review and import process on the maintainer side. No change to your publishing jobs.

### Standard and optional League

The standard map keeps your roster, tavern core, Mirror, role limits, Guardian switch, Expohate correction, current XP and bounties, voting defaults, 30,000-gold Ring and disabled panels. No forced heroes. #22 covers credits and item names. #29 links Hotkeys from Stats when both are enabled. The 37 regression reviews check your current decisions without reinstating older hero kits.

League is a separate local build. #21 selects W-RC6 XP and bounties with the level-four correction. #23 selects Private, 140 starting gold, immediate Private pooling, 0/1/2/3/4/5/10 waves, Public cap 10 and both UI panels. #25 selects the early armor, 950 HP Militia and troop settings, #26 selects the 40,000 Ring of J33bus, #28 places Random at Z on the Carry Tavern only and #44 supplies the extra scripted spell edits.

### Local import rehearsal

Use a fresh clone with the normal build prerequisites and the release-store cache. These Bash commands apply the selected commits locally. Check the table before applying a new revision. Stop and review any mismatch, new base or conflict. Do not push the rehearsal branch to the public mirror.

```bash
set -e
url=https://github.com/CptBeefheart42/footmen-frenzy.git
git fetch "$url" main
test "$(git rev-parse FETCH_HEAD)" = "8c04031bfc592395e7d2a8a7af4ae88de56b9c2a"
git switch -c codex/review-54 FETCH_HEAD
for n in 54 21 22 23 24 25 26 28 29 30 43 44 45 46 47 48 49 50 51 52 53 55 56 57 58 59 60 61 62 63 64 65 66 67 68 69 70 71 72 73 74 75 76 77 78 79 81 82 83 84 85 86 87 80; do
  git fetch "$url" "refs/pull/$n/head"
  git cherry-pick FETCH_HEAD
done
test "$(git rev-parse 'HEAD^{tree}')" = "17058307ae2bb2a06ab384345da487165574f9d3"
python tools/ff check
```

I also rebased each review onto the result of the preceding import and verified 54 linear commits with this exact tree. This is a check for this base and these heads only.

For League run the following from the assembled, committed checkout. The destination must be new. The command copies cached dependencies into an isolated clone, sets the public mirror as its read-only source and applies the options there. Do not commit the staged preset over main.

```bash
python tools/league799x.py ../799x-league-review --check
cd ../799x-league-review
git diff --cached --stat
test "$(git write-tree)" = "86f840aa4b5baecadaca0cf7fd90bf35bf0ca0a5"
```

Check the actual League artifacts in the prepared checkout with `python .github/scripts/check_799x.py --map <standalone.w3x> --zip <release.zip>`. The local package verification used a test ZIP. Do not use the League checker on a standard build.

### Live checks before a release

- Hold the hill over every stage boundary and check no payment until recapture. Test an allied recapture, an eliminated team and a new owner. Check the 45-minute transition in normal and Overdrive.
- With 1,921 gold and two humans, destroy the computer base and verify 960/961 once. For a 9-gold hill tick expect 5 each. Repeat with one and zero eligible bases, a full wallet, leavers, the Destroyer, Auto, Split and all pooling settings. Compare both teams’ frame times and check for desync.
- Use 12 seats and verify AR repicks, exhausted pools, SD stale offers, Mirror, roles, swaps and deadlines. Test the five #44 abilities at ranks 4, 5 and 6 against units and buildings. Confirm that the scripted effects still work.
- Verify credits and item names, then test the selected profile’s XP, pooling, wave options and UI. Use the external bot parser and the release package from your own CI before distribution.

<details>
<summary>All 54 reviewed heads in import order</summary>

| Order | Review | Scope | Subject | Commit |
|---|---|---|---|---|
| 1 | [#54](https://github.com/CptBeefheart42/footmen-frenzy/pull/54) | Test | Test Soviet Sniper shots, stuns and Reposition (supersedes #31) | `c545949ffa401e865e0c9c0c2e29763eb0749978` |
| 2 | [#21](https://github.com/CptBeefheart42/footmen-frenzy/pull/21) | League only | League option for W-RC6 experience and bounties | `56c7d4aba33e154ce8a3234b408a812523dcc1dc` |
| 3 | [#22](https://github.com/CptBeefheart42/footmen-frenzy/pull/22) | Both profiles | Keep miRaculix item names and align author credits | `17971ddef5f98acaabdfbf72f5891d10bbc54ae8` |
| 4 | [#23](https://github.com/CptBeefheart42/footmen-frenzy/pull/23) | League only | League option for Private voting, 140 starting gold and immediate pooling | `9dc8b7940c43d802e329727528e9b87ade13d3ed` |
| 5 | [#24](https://github.com/CptBeefheart42/footmen-frenzy/pull/24) | Both profiles | Pay live bases once and enforce the pooling lock on Collect Gold | `ac74c3dc22636bb88f18a031c337b028488e58d6` |
| 6 | [#25](https://github.com/CptBeefheart42/footmen-frenzy/pull/25) | League only | League option for Fortification, Militia and wave intervals | `5cfe003c0c5eb7a077162fc464586d2c43c857f4` |
| 7 | [#26](https://github.com/CptBeefheart42/footmen-frenzy/pull/26) | League only | League option for Ring of J33bus at 40,000 gold | `5edd815eb35d86acf51f3b6cb05b3f903f7167c1` |
| 8 | [#28](https://github.com/CptBeefheart42/footmen-frenzy/pull/28) | League only | League option for Random Hero only on the Carry Tavern at Z | `81b9278d2f3c14b458bfae71eb756627c63b5e3d` |
| 9 | [#29](https://github.com/CptBeefheart42/footmen-frenzy/pull/29) | Both profiles | Open Hotkeys from Stats when both panels are enabled | `cca0f1c2d11226295fe9f3e22cb92b28d07d0623` |
| 10 | [#30](https://github.com/CptBeefheart42/footmen-frenzy/pull/30) | Test | Respect the current hero roster and Guardian switch | `a9fa25231a5d7597e89b2e54b6a8693814f47489` |
| 11 | [#43](https://github.com/CptBeefheart42/footmen-frenzy/pull/43) | Test | Test Witch Doctor’s current ward kit | `fcc0d55900ccb4e152d3693c58b711f2352a6dee` |
| 12 | [#44](https://github.com/CptBeefheart42/footmen-frenzy/pull/44) | Both profiles | Clear rank 5 and 6 native damage on five scripted spells | `0b04dbfa15221e7466ba37c37a4f2d97655a72b8` |
| 13 | [#45](https://github.com/CptBeefheart42/footmen-frenzy/pull/45) | Test | Test Hero food overrides and the ten-food selection cap | `dfa466480e4bbc0be31c78152cfbcf7d3dd86e09` |
| 14 | [#46](https://github.com/CptBeefheart42/footmen-frenzy/pull/46) | Test | Verify all 12 Upgrades Shops after setup | `2e60c20c13a72dcaf6ebdf477959a6d37fcb9495` |
| 15 | [#47](https://github.com/CptBeefheart42/footmen-frenzy/pull/47) | Test | Verify the southwest Waveplayers Shop after setup | `fbdea10ae955014d977534c0d43e3fcb9c6709e0` |
| 16 | [#48](https://github.com/CptBeefheart42/footmen-frenzy/pull/48) | Test | Check the existing seat-six selector on main | `f2119c4e3c1d145d96f980afd7c749aa1688def6` |
| 17 | [#49](https://github.com/CptBeefheart42/footmen-frenzy/pull/49) | Test | Check the 12-seat opening debug vote | `09f3eeee5c6b96a52c690cab391aff3bf670a721` |
| 18 | [#50](https://github.com/CptBeefheart42/footmen-frenzy/pull/50) | Test | Check Public, EFL and Private votekick permissions | `32e08992dd3d8bf546778513a09f6958f202a733` |
| 19 | [#51](https://github.com/CptBeefheart42/footmen-frenzy/pull/51) | Both profiles | Stop reminders for destroyed leaver bases | `febba6157eda2c09c5d3e15db33aa1f82e4c9c96` |
| 20 | [#52](https://github.com/CptBeefheart42/footmen-frenzy/pull/52) | Both profiles | Skip already held heroes in Single Draft Random | `4fee63bb1d71253b22c0367c903c1593ddcd1b5f` |
| 21 | [#53](https://github.com/CptBeefheart42/footmen-frenzy/pull/53) | Test | Exercise damage events without a death state table | `68904c614f05cf58251e601587aa0db07e88c8f5` |
| 22 | [#55](https://github.com/CptBeefheart42/footmen-frenzy/pull/55) | Test | Test Ratling Gunner spell costs and three-rank ultimate (supersedes #32) | `1e67fba8b3f00aaf6db4b32667f051458311fafa` |
| 23 | [#56](https://github.com/CptBeefheart42/footmen-frenzy/pull/56) | Test | Test Ravage’s dedicated Entangling Roots (supersedes #33) | `e3c2bff2079edd06b5bd875ceecfef37952f65dc` |
| 24 | [#57](https://github.com/CptBeefheart42/footmen-frenzy/pull/57) | Test | Test Jaina’s Breath of Frost damage and range (supersedes #34) | `150503d62f8fb7d634a59d2d203d158996cae639` |
| 25 | [#58](https://github.com/CptBeefheart42/footmen-frenzy/pull/58) | Test | Test Firelord recruitment, Volcano, Incinerate and Lava Spawn (supersedes #35) | `73038ccdcb84b6d411d11101cb7b8fa4586d8d2f` |
| 26 | [#59](https://github.com/CptBeefheart42/footmen-frenzy/pull/59) | Test | Test Shere-Khan recruitment, Tiger Strike and Tiger Swipe (supersedes #36) | `37114144bfb964000d859fb26e9fff0799bc463f` |
| 27 | [#60](https://github.com/CptBeefheart42/footmen-frenzy/pull/60) | Test | Test Zeus Monsoon and shared Chain Lightning (supersedes #37) | `d539de38a8f3f549a55c82e2a2eedea0c9e41c9a` |
| 28 | [#61](https://github.com/CptBeefheart42/footmen-frenzy/pull/61) | Test | Test Dino Din’s Firebolt speed and damage (supersedes #38) | `7a641ed8da2d5edc262a955bf4cc2e20761bc89e` |
| 29 | [#62](https://github.com/CptBeefheart42/footmen-frenzy/pull/62) | Test | Test Architect and Shredder Clockwerk summons (supersedes #39) | `13b91fbfd73c1877fd180591bca7268cd5483cd9` |
| 30 | [#63](https://github.com/CptBeefheart42/footmen-frenzy/pull/63) | Test | Test the rank-six Blink minimum at 200 (supersedes #40) | `8c078d7bbe0c1631f5420eb713ff4269145eeb5a` |
| 31 | [#64](https://github.com/CptBeefheart42/footmen-frenzy/pull/64) | Test | Test Death Pact at 50 mana for ranks five and six (supersedes #41) | `83a04549ea88367f321eef5ff6bc3fde5650b99c` |
| 32 | [#65](https://github.com/CptBeefheart42/footmen-frenzy/pull/65) | Test | Test Chemical Rage late-rank cost and duration (supersedes #42) | `5d4e39a3ab08238446cc8e7d5e200eecfcfd7cdb` |
| 33 | [#66](https://github.com/CptBeefheart42/footmen-frenzy/pull/66) | Test | Test Avalanche and Warlock charge movement | `9f8aa6b103cdff4fd8bf72ea1f23ea2cb4b7805d` |
| 34 | [#67](https://github.com/CptBeefheart42/footmen-frenzy/pull/67) | Test | Test Monkey King staff travel and Fury Dive | `20af7991dd973abb3799972712322e9a9e10fcae` |
| 35 | [#68](https://github.com/CptBeefheart42/footmen-frenzy/pull/68) | Test | Test Nerubian Queen attack, Web and Spiderling Swarm | `434dc1e4f1a00e41140da0d9e12bd97d9862f149` |
| 36 | [#69](https://github.com/CptBeefheart42/footmen-frenzy/pull/69) | Test | Test The Guard’s four ability costs | `2e82d30ffd3fa90b817b7498fafe38646958b4ac` |
| 37 | [#70](https://github.com/CptBeefheart42/footmen-frenzy/pull/70) | Test | Test Moon Walk duration and final backstab | `e31972208360b16084a33a7109459818a9e96c5e` |
| 38 | [#71](https://github.com/CptBeefheart42/footmen-frenzy/pull/71) | Test | Test Brewer panda health, attack and reach | `c4243170b39960b24f743fbe8218a19117e97b9e` |
| 39 | [#72](https://github.com/CptBeefheart42/footmen-frenzy/pull/72) | Test | Test Drunken Templar Absinthe radius | `0164a2f529a8e6b7339f4cc25f419826917a3815` |
| 40 | [#73](https://github.com/CptBeefheart42/footmen-frenzy/pull/73) | Test | Test Elemental Spirit Hellfire cooldown and strike area | `e166a308347831bad811ed29a221bedb0641e5a4` |
| 41 | [#74](https://github.com/CptBeefheart42/footmen-frenzy/pull/74) | Test | Test Shared Cleaving Attack splash and damage | `7ddad5a4223dd4bde4f0f9e51aa23ca909d37086` |
| 42 | [#75](https://github.com/CptBeefheart42/footmen-frenzy/pull/75) | Test | Test Feral Spirit pack size and wolf stats | `fa7d5bd9f2d697742ea1a5c11dbe80cf21f54879` |
| 43 | [#76](https://github.com/CptBeefheart42/footmen-frenzy/pull/76) | Test | Test Falcon bears, Keeper treants and Summoner quilbeasts | `4518354a00137d7ea55a0e0690e02396bd18d828` |
| 44 | [#77](https://github.com/CptBeefheart42/footmen-frenzy/pull/77) | Test | Test Kodo, Nightmare and Frost Wyrm stats | `01948e5dc62e1753ffb888cfac6342c8eb0a47b2` |
| 45 | [#78](https://github.com/CptBeefheart42/footmen-frenzy/pull/78) | Test | Test Dark Binding, Forked Bolt and Doom | `a500687167dc5e80894764bca92938719245e2f8` |
| 46 | [#79](https://github.com/CptBeefheart42/footmen-frenzy/pull/79) | Test | Test Immolation, aura and spell helper values | `f60beb8ba69cdd1929a4c5dd64f43d5093ee1d03` |
| 47 | [#81](https://github.com/CptBeefheart42/footmen-frenzy/pull/81) | Both profiles | Protect All Random repicks and preserve team role limits | `ff33ca1067315137ea2b428c4f5dd0b8e93a20e8` |
| 48 | [#82](https://github.com/CptBeefheart42/footmen-frenzy/pull/82) | Test | Check the Chemical Rage bounty at four hero levels | `3e0ba117602e9f07d19d386e7d22623d4b839152` |
| 49 | [#83](https://github.com/CptBeefheart42/footmen-frenzy/pull/83) | Test | Test Troop attack timing and Banshee’s 0.15 second damage point | `e6505ad91193fc16e0f1444e87d469082e361405` |
| 50 | [#84](https://github.com/CptBeefheart42/footmen-frenzy/pull/84) | Both profiles | Stop old team income when the hill returns to neutral | `78d5b9b340a7195f0e2bef6b05649fe15d99ffe4` |
| 51 | [#85](https://github.com/CptBeefheart42/footmen-frenzy/pull/85) | Both profiles | Start the fourth hill and announce each active reward | `a69d8cdb1a530e7baadc7842485430674581798b` |
| 52 | [#86](https://github.com/CptBeefheart42/footmen-frenzy/pull/86) | Both profiles | Disarm inactive army scans after the grace period | `0567782a85117ed963c7d77d512be2b813a77bb9` |
| 53 | [#87](https://github.com/CptBeefheart42/footmen-frenzy/pull/87) | Tool tests | Run the Git and file mode fixtures on Windows | `237003a993f18db77af03c70c90ba0509fcebf4f` |
| 54 | [#80](https://github.com/CptBeefheart42/footmen-frenzy/pull/80) | Gate | Integration order and package checks for 54 reviews on main (supersedes #27) | `742268c9aa61818484cf777a4f915e5cb181d8a3` |

</details>

## How it was tested

These are results for the complete 54-review integration at main `8c04031`. Recheck the individual change in your CI and rerun after integration.

- Standard `python tools/ff check` passed. 207 tooling tests ran (6 skipped), 519 simulation checks and 120 result-documentation checks passed.
- `python tools/league799x.py ../799x-league-review --check` passed. 214 tooling tests ran (6 skipped), 578 simulation checks and 136 result-documentation checks passed.
- The local League package check matched 156 functions and identical standalone and ZIP map bytes. A linear import of all 54 commits reproduced the tested tree.
- No live Warcraft III lobby or external efl-bot parser was available. Use maintainer CI and a multiplayer test before release. Prepared with Codex.
