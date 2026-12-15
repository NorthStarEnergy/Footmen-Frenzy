# [799X delivery guide on GitHub](https://github.com/CptBeefheart42/footmen-frenzy/pull/80)

The seven patches in this folder are complete per-PR diffs against the recorded dev commit. Use them in place of any older local copies of these same PRs. The ordered manifest in verified-50.json pins the full 50 and validated.json records the release check. These files are a source checkpoint. No installed map was changed.

## CptBeef’s 799X merge checklist

**Use 50 drafts. Merge this one last.** The rehearsal used dev at `bcf2188cae28deceeaaa5165297716c67f5a6aed`. The order below covers the full handoff, including the three follow-ups. The PRs are separate review branches. This verifier alone does not contain the gameplay changes.

| Order | Apply | Why |
|---|---|---|
| 1 | #21–#26, then #28–#30 | W-RC6 rewards, game rules, economy, UI, taverns and Gul’dan |
| 2 | #43–#53 | Ward, native spell, food, shop, gold, voting and Random fixes |
| 3 | #54–#79 | League hero balance and summon stats. Take the current heads of #55 and #59. |
| 4 | #81 | One All Random draw per seat and immediate AR repick |
| 5 | #82 | Chemical Rage gets the W-RC6 8d3 morph award on cast only |
| 6 | #83 | League troop stats and timing, including combined Kodo test expectations from #77 |
| 7 | #80 | This packaging workflow, reviewed hashes and shared-code count for the completed set |

**Skip #27 and #31–#42.** This PR replaces #27. #54–#65 respectively replace #31–#42 in order. If any older alternative landed, reconcile its fields and tests before taking the replacement. Keep #28 and #52 for manual Random and #21 and #65 for the separate reward and spell rules.

### Reproduce the review locally

From a clean contributor clone with the required assets, use a disposable review branch. These commands do not push or publish anything. Check that the current dev and draft heads still match the reviewed revisions before using the verification results below. If any merge conflicts, stop and review that PR.

```bash
set -e
upstream=https://github.com/CptBeefheart42/footmen-frenzy.git
git fetch "$upstream" dev
git switch -c codex/review-799x-50 FETCH_HEAD
for n in {21..26} {28..30} {43..79} 81 82 83 80; do
  git fetch "$upstream" "refs/pull/$n/head"
  git merge --no-ff --no-edit FETCH_HEAD
done
git rev-parse 'HEAD^{tree}'
python tools/ff check
```

The reviewed Git tree is `b56f5f7a09e53c0ae3fa46e6ddc3f7c27e6c7ff0`. With newer upstream content, inspect the diff and repeat validation. The prior #30 duplicate count no longer applies. This branch sets the measured count to 2,071 for both maps combined. Review changes before updating any baseline or hashes.

### Verify the actual release

1. Build the candidate through the standard release workflow. Run `python .github/scripts/check_799x.py --release build/release` and require PASS for all 158 functions and the identical map in the ZIP. The workflow checks the packaged output before publication.
2. Use a full lobby to test All Random with all 12 seats, then a repick, a swap and an expired repick. Verify manual Random only on page two at Z, three shared uses and Boots of Speed. Check that Guardian, Gul’dan and Gragas are eligible without forced offers. Verify zero food on Ratling Gunner alongside #45.
3. Recheck incoming damage after Chemical Rage, the level-four XP cutoff and Craggy Exterior at 399/400/401 range. The expected ranged retaliation is inside or on the 400 boundary, matching the tooltip. Check the #83 spawn table, projectiles and attack cancellation. Leave Ghoul/Grunt replacements and Mass behavior as designed on dev.
4. Kill a computer base with gold, test leaver splits, and verify hill gold excludes dead bases and rounds up across living teammates. Watch for client lag and desync. Confirm all 12 upgrade shops, four Waveplayers Shops and opening debug vote restrictions.
5. Confirm Private starts at 140 gold with pooling open, Private Colossals allow 0/1/2/3/4/5/10, Public caps at 10, Militia has 950 HP, Ring of J33bus costs 40,000 and the early armor aura expires at 5:30. Check Stats → Hotkeys, Mira item names and author credits.

### Hero PR reference


| Merge | Topic | Skip |
|---|---|---|
| #54 | Soviet Sniper shots, stuns and Reposition | #31 |
| #55 | Ratling Gunner spell costs and three-rank ultimate | #32 |
| #56 | Ravage’s dedicated Entangling Roots | #33 |
| #57 | Jaina’s Breath of Frost damage and range | #34 |
| #58 | Firelord recruitment, Volcano, Incinerate and Lava Spawn | #35 |
| #59 | Shere-Khan recruitment, Tiger Strike and Tiger Swipe | #36 |
| #60 | Zeus Monsoon and shared Chain Lightning | #37 |
| #61 | Dino Din’s Firebolt speed and damage | #38 |
| #62 | Architect and Shredder Clockwerk summons | #39 |
| #63 | Keep the rank-six Blink minimum at 200 | #40 |
| #64 | Keep Death Pact at 50 mana for ranks five and six | #41 |
| #65 | Keep Chemical Rage late-rank cost and duration | #42 |
| #66 | Avalanche and Warlock charge movement | Additional |
| #67 | Monkey King staff travel and Fury Dive | Additional |
| #68 | Nerubian Queen attack, Web and Spiderling Swarm | Additional |
| #69 | The Guard’s four ability costs | Additional |
| #70 | Moon Walk duration and final backstab | Additional |
| #71 | Brewer panda health, attack and reach | Additional |
| #72 | Drunken Templar Absinthe radius | Additional |
| #73 | Elemental Spirit Hellfire cooldown and strike area | Additional |
| #74 | Shared Cleaving Attack splash and damage | Additional |
| #75 | Feral Spirit pack size and wolf stats | Additional |
| #76 | Falcon bears, Keeper treants and Summoner quilbeasts | Additional |
| #77 | Kodo, Nightmare and Frost Wyrm stats | Additional |
| #78 | Dark Binding, Forked Bolt and Doom | Additional |
| #79 | Immolation, aura and spell helper values | Additional |
| This review | Release verification | #27 |

## Verification of the proposed integration

- The local merge rehearsal on dev bcf2188 applied all 50 selected drafts without conflicts. Run the checks on the full selection, including #80 last.
- [x] The build and packed-map checks passed for 799X and Solo. The simulation stage of `python tools/ff check` passed 467 checks with zero failures, including the three 799X variants. The result contract documentation passed 109 checks. The external efl-bot parser checkout was unavailable.
- [x] `python -m unittest discover -s tests -p 'test_799x*.py'` passed 44 tests. `python -m unittest tests.test_troop_balance tests.test_shared_code tests.test_overnight_hero_kits` passed 17 after reconciling the old stat expectations and the combined duplicate count.
- [x] `python .github/scripts/check_799x.py --map <799x.w3x> --zip <package.zip>` passed for 158 functions and an identical ZIP entry.
- [ ] Run the full `python tools/ff check` on the maintainer’s CI before publishing. The full local tooling suite was not green. Windows path and private-file permission tests and the historical Solo UPDATE25 binary fixture remain blockers. Two Git fixture tests failed locally with shallow history and Windows cleanup commands. The external bot parser and live client remain unchecked.
- [ ] No Warcraft III client session or live multiplayer test was performed. Run the client checks above.

Target is `dev`. This is a 799X playtest proposal. Solo gameplay is unchanged. Prepared with Codex.
