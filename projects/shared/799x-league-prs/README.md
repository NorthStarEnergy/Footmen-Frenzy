# Current 799X handoff

Use the [50-PR merge guide](verified50/README.md) and [verified commit list](verified50/verified-50.json). The files below document the earlier review only. For #30, #55, #59 and #80 use the updated versions under verified50. Include #81–83 before #80.

---

# 799X League v6 merge guide

Use **47 drafts** for the tested combination. The [upstream guide](https://github.com/CptBeefheart42/footmen-frenzy/pull/80) includes the full handoff for CptBeef.

1. Keep the 20 earlier drafts #21–#26, #28–#30 and #43–#53. Merge those in numeric order.
2. Skip #27 and #31–#42. Each has a replacement in the table below.
3. Merge the new drafts in table order, with the release check last. The Blink, Death Pact and Chemical Rage alternatives add tests to protect values already on dev.
4. Run the CI checks and client playtests in the individual reviews before publishing. If a superseded draft has already landed, reconcile its changes and tests first.

| Merge | Topic | Supersedes |
|---|---|---|
| [#54](https://github.com/CptBeefheart42/footmen-frenzy/pull/54) | Soviet Sniper shots, stuns and Reposition | [#31](https://github.com/CptBeefheart42/footmen-frenzy/pull/31) |
| [#55](https://github.com/CptBeefheart42/footmen-frenzy/pull/55) | Ratling Gunner spell costs and three-rank ultimate | [#32](https://github.com/CptBeefheart42/footmen-frenzy/pull/32) |
| [#56](https://github.com/CptBeefheart42/footmen-frenzy/pull/56) | Ravage’s dedicated Entangling Roots | [#33](https://github.com/CptBeefheart42/footmen-frenzy/pull/33) |
| [#57](https://github.com/CptBeefheart42/footmen-frenzy/pull/57) | Jaina’s Breath of Frost damage and range | [#34](https://github.com/CptBeefheart42/footmen-frenzy/pull/34) |
| [#58](https://github.com/CptBeefheart42/footmen-frenzy/pull/58) | Firelord recruitment, Volcano, Incinerate and Lava Spawn | [#35](https://github.com/CptBeefheart42/footmen-frenzy/pull/35) |
| [#59](https://github.com/CptBeefheart42/footmen-frenzy/pull/59) | Shere-Khan recruitment, Tiger Strike and Tiger Swipe | [#36](https://github.com/CptBeefheart42/footmen-frenzy/pull/36) |
| [#60](https://github.com/CptBeefheart42/footmen-frenzy/pull/60) | Zeus Monsoon and shared Chain Lightning | [#37](https://github.com/CptBeefheart42/footmen-frenzy/pull/37) |
| [#61](https://github.com/CptBeefheart42/footmen-frenzy/pull/61) | Dino Din’s Firebolt speed and damage | [#38](https://github.com/CptBeefheart42/footmen-frenzy/pull/38) |
| [#62](https://github.com/CptBeefheart42/footmen-frenzy/pull/62) | Architect and Shredder Clockwerk summons | [#39](https://github.com/CptBeefheart42/footmen-frenzy/pull/39) |
| [#63](https://github.com/CptBeefheart42/footmen-frenzy/pull/63) | Keep the rank-six Blink minimum at 200 | [#40](https://github.com/CptBeefheart42/footmen-frenzy/pull/40) |
| [#64](https://github.com/CptBeefheart42/footmen-frenzy/pull/64) | Keep Death Pact at 50 mana for ranks five and six | [#41](https://github.com/CptBeefheart42/footmen-frenzy/pull/41) |
| [#65](https://github.com/CptBeefheart42/footmen-frenzy/pull/65) | Keep Chemical Rage late-rank cost and duration | [#42](https://github.com/CptBeefheart42/footmen-frenzy/pull/42) |
| [#66](https://github.com/CptBeefheart42/footmen-frenzy/pull/66) | Avalanche and Warlock charge movement | Additional |
| [#67](https://github.com/CptBeefheart42/footmen-frenzy/pull/67) | Monkey King staff travel and Fury Dive | Additional |
| [#68](https://github.com/CptBeefheart42/footmen-frenzy/pull/68) | Nerubian Queen attack, Web and Spiderling Swarm | Additional |
| [#69](https://github.com/CptBeefheart42/footmen-frenzy/pull/69) | The Guard’s four ability costs | Additional |
| [#70](https://github.com/CptBeefheart42/footmen-frenzy/pull/70) | Moon Walk duration and final backstab | Additional |
| [#71](https://github.com/CptBeefheart42/footmen-frenzy/pull/71) | Brewer panda health, attack and reach | Additional |
| [#72](https://github.com/CptBeefheart42/footmen-frenzy/pull/72) | Drunken Templar Absinthe radius | Additional |
| [#73](https://github.com/CptBeefheart42/footmen-frenzy/pull/73) | Elemental Spirit Hellfire cooldown and strike area | Additional |
| [#74](https://github.com/CptBeefheart42/footmen-frenzy/pull/74) | Shared Cleaving Attack splash and damage | Additional |
| [#75](https://github.com/CptBeefheart42/footmen-frenzy/pull/75) | Feral Spirit pack size and wolf stats | Additional |
| [#76](https://github.com/CptBeefheart42/footmen-frenzy/pull/76) | Falcon bears, Keeper treants and Summoner quilbeasts | Additional |
| [#77](https://github.com/CptBeefheart42/footmen-frenzy/pull/77) | Kodo, Nightmare and Frost Wyrm stats | Additional |
| [#78](https://github.com/CptBeefheart42/footmen-frenzy/pull/78) | Dark Binding, Forked Bolt and Doom | Additional |
| [#79](https://github.com/CptBeefheart42/footmen-frenzy/pull/79) | Immolation, aura and spell helper values | Additional |
| [#80](https://github.com/CptBeefheart42/footmen-frenzy/pull/80) | Verify the League hero build and Brewer summon stats | [#27](https://github.com/CptBeefheart42/footmen-frenzy/pull/27) |

## Verification

All 47 drafts merged without conflicts in a local Git reconstruction from dev `bcf2188cae28deceeaaa5165297716c67f5a6aed`. The test build matched the 322 selected values, passed 44 source tests, 299 799X simulations, 31 Solo simulations and the 149-function release check. The build used the refreshed duplicate-function count file. The merge has the older ceiling from #30 and the same gameplay sources. No Warcraft III client session or deployment was performed.

These patches are the split publication set. Use these PRs in place of applying the earlier combined review patches a second time.
