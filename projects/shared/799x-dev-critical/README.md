# 799X gameplay fixes for CptBeefheart42/footmen-frenzy

Each gameplay patch targets dev at bcf2188cae28deceeaaa5165297716c67f5a6aed. The checker patch follows #27 at 95373930ef41619aaf40240cfede2ec69fb1998c. Keep #28 and the manual Random change together before validating #27. The guard for the dormant Refuse Death listener can be reviewed separately.

- `southwest-upgrades.patch` — Give seats 10 to 12 their own n003 at the shared southwest shop location, as on the other three teams.
- `southwest-waveplayers.patch` — Place the fourth neutral n045 beside the southwest shops. Leave the shop inventory and the other quadrants unchanged.
- `seat-six-selector.patch` — Place the missing h01G for Player(5) with the other selectors. Use the existing host and cleanup rules.
- `opening-debug-vote.patch` — Limit debug activation to the first 60 seconds. Count four different active humans, with one vote sufficient only below four humans. Keep the EFL block and result marker.
- `restrict-votekicks.patch` — Reject both aliases before starting a vote or spending a cooldown. Keep the separate administrator kick command unchanged.
- `leaver-reminders.patch` — Stop watching destroyed bases even when the handle survives. Give a single pooling hint and keep periodic no-pool reminders. Payout logic stays separate.
- `random-used-heroes.patch` — Filter used indices and live picks from the existing hTRZ draw. Retain role locks, disabled heroes and the no-charge empty-pool path.
- `guard-damage-table.patch` — Guard the damage callback before reading the uninitialized DK_Hash. Leave initialized lookups and survival mechanics untouched.
- `release-check-v5.patch` — Review with the Single Draft Random fix and #28. Pin the updated combined sale and its eligibility helper. Keep every other reviewed function unchanged.

Run `python tools/ff check` from the upstream checkout. The combined 25 drafts plus these fixes passed 25 focused checks. The same fixes on dev passed 19. The local release check matched 149 reviewed functions and the zipped map. The wider Windows tooling run had environment and fixture failures. Playtesting in Warcraft III is still required. These source patches do not replace installed maps.
