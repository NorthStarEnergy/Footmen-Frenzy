# CptBeef main recovery for 54 selected PRs

This is the replacement for the 50-review checkpoint. See [the current integration guide](https://github.com/CptBeefheart42/footmen-frenzy/pull/80) and integration.md for the reviewed order and player checks. Earlier reports and drafts are historical.

For offline recovery only, use a clean clone of CptBeefheart42/footmen-frenzy and create a fresh local branch at `8c04031bfc592395e7d2a8a7af4ae88de56b9c2a`. Run `git apply --index --whitespace=nowarn /path/to/main-to-reviewed-54.patch`. The patch SHA-256 is `b02f9e207296739abcbbe707a03ca89bf2478d479cc79a2489624c63f59300e4` and `git write-tree` must give `17058307ae2bb2a06ab384345da487165574f9d3`. Forward and reverse applications, a reverse-order replay and all 54 sequential rebase imports were checked locally. Do not apply the patch on top of merged changes. Commit the recovered tree locally before invoking the optional League command, which reads HEAD.

The extra 799X preset uses a separate checkout. The expected staged tree is `86f840aa4b5baecadaca0cf7fd90bf35bf0ca0a5`. The ZIP validation covered a disposable test package. No map was installed or released in this iteration.

## How it was tested

These are results for the complete 54-review integration at main `8c04031`. Recheck the individual change in your CI and rerun after integration.

- Standard `python tools/ff check` passed. 207 tooling tests ran (6 skipped), 519 simulation checks and 120 result-documentation checks passed.
- `python tools/league799x.py ../799x-league-review --check` passed. 214 tooling tests ran (6 skipped), 578 simulation checks and 136 result-documentation checks passed.
- The local League package check matched 156 functions and identical standalone and ZIP map bytes. A linear import of all 54 commits reproduced the tested tree.
- No live Warcraft III lobby or external efl-bot parser was available. Use maintainer CI and a multiplayer test before release. Prepared with Codex.
