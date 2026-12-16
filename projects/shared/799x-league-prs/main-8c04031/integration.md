## Changelog
- none

## CptBeef’s main integration guide

**This replaces the earlier dev instructions.** These 50 existing drafts now start from `main` at `8c04031bfc592395e7d2a8a7af4ae88de56b9c2a`. The old 22-file conflict report described the dev versions. Do not apply those old patches. Keep the current heads below. Skip #27 and #31–#42. This review replaces #27 and #54–#65 replace #31–#42 in sequence.

**Two builds are available.** Normal builds keep your current release settings. The optional League command stages the alternative rules in a separate checkout. Nothing was merged or published to your branches.

| What to review | Drafts |
|---|---|
| New main behavior | #22 credits and miRaculix names, #24 gold, #29 nested Hotkeys if both panels are on, #51 reminders, #52 stale SD offers, #81 safe AR repicks |
| League options only | #21 W-RC6 XP and bounty with level-four correction, #23 Private waves, 140 gold, immediate pooling and panels, #25 Fortification, 950 HP Militia and troop balance, #26 Ring of J33bus at 40,000, #28 carry-only Random at Z, #44 native spell cleanup |
| Regression checks | #30, #43, #45–#50, #53–#79, #82 and #83. Take #54 first for the shared balance test reader. These 37 reviews do not change live gameplay. |
| Build and package verification | #80 last. The checker applies to the League build only. Main’s publishing workflow stays intact. |

### Preserve these main decisions

- Keep your hero picking core, two taverns, team pools, Mirror, ally purchases, role limits, Guardian switch, Expohate’s Renegade Wizard, and existing Witch Doctor. Gul’dan and Gragas remain removed. Older kit, zero-food and Refuse Death code stays out.
- Keep Public and bot vote restrictions, the existing shops and selector, Chemical Rage on cast, F3 and Allies transfers, and the Leaver Gold panel. Keep Burning Archers, Headhunters, Overdrive, your existing Mass formation and the Banshee 0.15 s damage point and 0.10 s backswing.
- Standard keeps your current bounty model, Public and Pro defaults, 30,000 gold Ring and disabled panels. League is a separate playtest preset. Both use the current roster and release tooling. No Solo gameplay, binary assets or release jobs changed.

### Rehearse in a clean review clone

These commands are for a local GitHub mirror checkout with the build tools installed. Use merge or squash on the reviewed net diff. Do not replay old dev commits individually. Check each head against the table below. Stop on a new upstream revision, conflict or different final tree and review the new diff.

```bash
set -e
url=https://github.com/CptBeefheart42/footmen-frenzy.git
git fetch "$url" main
test "$(git rev-parse FETCH_HEAD)" = "8c04031bfc592395e7d2a8a7af4ae88de56b9c2a"
git switch -c codex/review-main-799x FETCH_HEAD
for n in 54 {21..26} {28..30} {43..53} {55..79} 81 82 83 80; do
  git fetch "$url" "refs/pull/$n/head"
  git merge --no-ff --no-edit FETCH_HEAD
done
test "$(git rev-parse 'HEAD^{tree}')" = "e2177daf9c1bea2e0cdd1457b76f5eb5b1e5d9db"
python tools/ff check
```

I also rehearsed all 50 in reverse order and got the same tree. Recheck CI after integration. For the optional build, run the next commands from the assembled, committed checkout with Git, Python, .NET and the usual map tools available. The destination must be new. The command clones local HEAD, applies the six options in sequence with Git context checks and stages the differences in the new clone only. An application failure means a source change needs review. Never commit the optional checkout over main.

```bash
python tools/league799x.py ../799x-league-review --check
cd ../799x-league-review
git diff --cached --stat
```

Use `python .github/scripts/check_799x.py --map <standalone.w3x> --zip <package.zip>` from the League checkout on a matching pair. Check the actual package again before distribution. The local ZIP comparison used a test package.

### Live lobby checks still needed

1. Destroy a computer base with 101 gold and two eligible humans. Expect 50 and 51 exactly once. A 101-gold hill tick should pay 51 to each living eligible player. Repeat with one and zero recipients, a leaver, Auto/Split, capped gold, allied recapture and a large army. Compare frame times on both teams and check for desync.
2. Test 12 seats in AR, swaps, both repick inventories and an exhausted pool. Enforce one support, one transmuter and one carry per team. In SD check stale offers, Mirror and three shared uses. In League check Random at Z on the Carry Tavern only. Check the disabled and enabled UI combinations.
3. In League verify level four XP, Chemical Rage, Private pooling and 0/1/2/3/4/5/10 waves, Public cap 10, early +4.5 armor through 5:29, 950 HP Militia, Ring purchase and representative late-rank scripted abilities. Check authors, contributors and miRaculix item names in both builds.

<details>
<summary>50 reviewed heads and merge order</summary>

| Order | Review | Scope | Topic | Head |
|---|---|---|---|---|
| 1 | [#54](https://github.com/CptBeefheart42/footmen-frenzy/pull/54) | Regression test | Soviet Sniper shots, stuns and Reposition | `1e49a78b8` |
| 2 | [#21](https://github.com/CptBeefheart42/footmen-frenzy/pull/21) | League option | W-RC6 experience and bounties | `3875be1e5` |
| 3 | [#22](https://github.com/CptBeefheart42/footmen-frenzy/pull/22) | Standard and League | Keep miRaculix item names and align author credits | `a30e94499` |
| 4 | [#23](https://github.com/CptBeefheart42/footmen-frenzy/pull/23) | League option | Private voting, 140 starting gold and immediate pooling | `a625ad40b` |
| 5 | [#24](https://github.com/CptBeefheart42/footmen-frenzy/pull/24) | Standard and League | Split hill income and pay out defeated computer bases | `a3d7360f9` |
| 6 | [#25](https://github.com/CptBeefheart42/footmen-frenzy/pull/25) | League option | Fortification, Militia and wave intervals | `430e0dafc` |
| 7 | [#26](https://github.com/CptBeefheart42/footmen-frenzy/pull/26) | League option | Ring of J33bus at 40,000 gold | `070422b90` |
| 8 | [#28](https://github.com/CptBeefheart42/footmen-frenzy/pull/28) | League option | Random Hero only on the Carry Tavern at Z | `2f811babf` |
| 9 | [#29](https://github.com/CptBeefheart42/footmen-frenzy/pull/29) | Standard and League | Open Hotkeys from Stats when both panels are enabled | `1f83bde0b` |
| 10 | [#30](https://github.com/CptBeefheart42/footmen-frenzy/pull/30) | Regression test | Respect the current hero roster and Guardian switch | `7cf1487d4` |
| 11 | [#43](https://github.com/CptBeefheart42/footmen-frenzy/pull/43) | Regression test | Witch Doctor’s current ward kit | `c9c113905` |
| 12 | [#44](https://github.com/CptBeefheart42/footmen-frenzy/pull/44) | League option | Native effects on 27 scripted abilities | `703db67d1` |
| 13 | [#45](https://github.com/CptBeefheart42/footmen-frenzy/pull/45) | Regression test | Hero food overrides and the ten-food selection cap | `ca86510ae` |
| 14 | [#46](https://github.com/CptBeefheart42/footmen-frenzy/pull/46) | Regression test | Verify all 12 Upgrades Shops after setup | `1441e3c77` |
| 15 | [#47](https://github.com/CptBeefheart42/footmen-frenzy/pull/47) | Regression test | Verify the southwest Waveplayers Shop after setup | `ea0cba445` |
| 16 | [#48](https://github.com/CptBeefheart42/footmen-frenzy/pull/48) | Regression test | Check the existing seat-six selector on main | `e4e37d79d` |
| 17 | [#49](https://github.com/CptBeefheart42/footmen-frenzy/pull/49) | Regression test | Check the 12-seat opening debug vote | `c92dd350c` |
| 18 | [#50](https://github.com/CptBeefheart42/footmen-frenzy/pull/50) | Regression test | Check Public, EFL and Private votekick permissions | `c3395c2f2` |
| 19 | [#51](https://github.com/CptBeefheart42/footmen-frenzy/pull/51) | Standard and League | Stop reminders for destroyed leaver bases | `92dc506e9` |
| 20 | [#52](https://github.com/CptBeefheart42/footmen-frenzy/pull/52) | Standard and League | Skip already held heroes in Single Draft Random | `27967cb0b` |
| 21 | [#53](https://github.com/CptBeefheart42/footmen-frenzy/pull/53) | Regression test | Exercise damage events without a death state table | `9523dfc9d` |
| 22 | [#55](https://github.com/CptBeefheart42/footmen-frenzy/pull/55) | Regression test | Ratling Gunner spell costs and three-rank ultimate | `1167c2b40` |
| 23 | [#56](https://github.com/CptBeefheart42/footmen-frenzy/pull/56) | Regression test | Ravage’s dedicated Entangling Roots | `928019032` |
| 24 | [#57](https://github.com/CptBeefheart42/footmen-frenzy/pull/57) | Regression test | Jaina’s Breath of Frost damage and range | `bb3eee86e` |
| 25 | [#58](https://github.com/CptBeefheart42/footmen-frenzy/pull/58) | Regression test | Firelord recruitment, Volcano, Incinerate and Lava Spawn | `815a3e5b3` |
| 26 | [#59](https://github.com/CptBeefheart42/footmen-frenzy/pull/59) | Regression test | Shere-Khan recruitment, Tiger Strike and Tiger Swipe | `313259668` |
| 27 | [#60](https://github.com/CptBeefheart42/footmen-frenzy/pull/60) | Regression test | Zeus Monsoon and shared Chain Lightning | `2a03663de` |
| 28 | [#61](https://github.com/CptBeefheart42/footmen-frenzy/pull/61) | Regression test | Dino Din’s Firebolt speed and damage | `063df0ef1` |
| 29 | [#62](https://github.com/CptBeefheart42/footmen-frenzy/pull/62) | Regression test | Architect and Shredder Clockwerk summons | `0b5275484` |
| 30 | [#63](https://github.com/CptBeefheart42/footmen-frenzy/pull/63) | Regression test | the rank-six Blink minimum at 200 | `b1bf3c625` |
| 31 | [#64](https://github.com/CptBeefheart42/footmen-frenzy/pull/64) | Regression test | Death Pact at 50 mana for ranks five and six | `eadf553e1` |
| 32 | [#65](https://github.com/CptBeefheart42/footmen-frenzy/pull/65) | Regression test | Chemical Rage late-rank cost and duration | `f492f0cea` |
| 33 | [#66](https://github.com/CptBeefheart42/footmen-frenzy/pull/66) | Regression test | Avalanche and Warlock charge movement | `769d2fc98` |
| 34 | [#67](https://github.com/CptBeefheart42/footmen-frenzy/pull/67) | Regression test | Monkey King staff travel and Fury Dive | `e801b0393` |
| 35 | [#68](https://github.com/CptBeefheart42/footmen-frenzy/pull/68) | Regression test | Nerubian Queen attack, Web and Spiderling Swarm | `63bb76201` |
| 36 | [#69](https://github.com/CptBeefheart42/footmen-frenzy/pull/69) | Regression test | The Guard’s four ability costs | `ee7f4f8b1` |
| 37 | [#70](https://github.com/CptBeefheart42/footmen-frenzy/pull/70) | Regression test | Moon Walk duration and final backstab | `dfc7bc9f1` |
| 38 | [#71](https://github.com/CptBeefheart42/footmen-frenzy/pull/71) | Regression test | Brewer panda health, attack and reach | `51722f32f` |
| 39 | [#72](https://github.com/CptBeefheart42/footmen-frenzy/pull/72) | Regression test | Drunken Templar Absinthe radius | `43b4efa11` |
| 40 | [#73](https://github.com/CptBeefheart42/footmen-frenzy/pull/73) | Regression test | Elemental Spirit Hellfire cooldown and strike area | `24ea378ba` |
| 41 | [#74](https://github.com/CptBeefheart42/footmen-frenzy/pull/74) | Regression test | Shared Cleaving Attack splash and damage | `6002eb4ed` |
| 42 | [#75](https://github.com/CptBeefheart42/footmen-frenzy/pull/75) | Regression test | Feral Spirit pack size and wolf stats | `3ecdf6f80` |
| 43 | [#76](https://github.com/CptBeefheart42/footmen-frenzy/pull/76) | Regression test | Falcon bears, Keeper treants and Summoner quilbeasts | `90563b91d` |
| 44 | [#77](https://github.com/CptBeefheart42/footmen-frenzy/pull/77) | Regression test | Kodo, Nightmare and Frost Wyrm stats | `7cb72d03c` |
| 45 | [#78](https://github.com/CptBeefheart42/footmen-frenzy/pull/78) | Regression test | Dark Binding, Forked Bolt and Doom | `d9a067c90` |
| 46 | [#79](https://github.com/CptBeefheart42/footmen-frenzy/pull/79) | Regression test | Immolation, aura and spell helper values | `bd940e412` |
| 47 | [#81](https://github.com/CptBeefheart42/footmen-frenzy/pull/81) | Standard and League | Protect All Random repicks and preserve team role limits | `f937cd053` |
| 48 | [#82](https://github.com/CptBeefheart42/footmen-frenzy/pull/82) | Regression test | Check the Chemical Rage bounty at four hero levels | `62dc3a80b` |
| 49 | [#83](https://github.com/CptBeefheart42/footmen-frenzy/pull/83) | Regression test | Troop attack timing and Banshee’s 0.15 second damage point | `68bf9ae59` |
| 50 | [#80](https://github.com/CptBeefheart42/footmen-frenzy/pull/80) | Verification | Main integration, optional League build and package verification | `91f3df1fd` |

</details>

The balance test compares 755 stored values and script assignments with League v6. It includes inactive ranks and does not establish that every spell behaves identically in the client. The separate AR probe ran seeds 1–20 with 12 seats per build. All 40 lobbies had 12 distinct heroes and all 160 teams respected the three role limits.

### Verification on the combined changes

- `python tools/ff check` built and verified the maps and compiled JASS. The full Windows tooling suite still has two failures and four errors also seen on unmodified main. The failures involve local Git fixtures, paths, permissions and the Solo build-chain fixture. The external bot parser was unavailable.
- Final `python -m tests.simulation.run` suites against the built scripts passed 497 standard and 556 League checks, zero failures. `python -m tests.simulation.contract` passed 113 and 129 documentation checks. `python -m unittest tests.test_799x_league_values tests.test_league799x` passed both tests in each checkout.
- The League package check verified 150 functions and identical standalone and ZIP map bytes. These are combined results. Run maintainer CI and a multiplayer lobby before release. No live Warcraft III session was run. Prepared with Codex.
