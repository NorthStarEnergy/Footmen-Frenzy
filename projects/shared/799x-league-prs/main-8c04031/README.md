# 799X main integration • December 15, 2026

The [integration guide](https://github.com/CptBeefheart42/footmen-frenzy/pull/80) supersedes the older dev instructions. The 50 selected drafts were rebuilt on main 8c04031bfc592395e7d2a8a7af4ae88de56b9c2a. Each review carries a single commit. The linear import rehearsal and both merge orders produced tree e2177daf9c1bea2e0cdd1457b76f5eb5b1e5d9db. See heads.csv for the full revision list.

For offline source recovery only, use a fresh CptBeefheart42/footmen-frenzy clone at that main commit. Apply main-to-reviewed-50.patch with `git apply --index --whitespace=nowarn` in a new checkout. Confirm `git write-tree` matches the tree above. This patch already includes the 50 reviews. Do not apply it on top of the merged PRs. The forward and reverse applications were verified locally. The patch SHA-256 is `7ffa0ded33e9871958cb2012aa8d44940fa2acb5e4bef93cee789bad14eb40ed`.

Use the normal build for standard settings. Commit the recovered files locally before preparing League, because the League command reads local HEAD. Use `python tools/league799x.py ../799x-league-review --check` in the combined checkout with the required tools. The separate folder must be new. Leave the staged League options in that folder only.

### Verification on the combined changes

- `python tools/ff check` built and verified the maps and compiled JASS. The full Windows tooling suite still has two failures and four errors also seen on unmodified main. The failures involve local Git fixtures, paths, permissions and the Solo build-chain fixture. The external bot parser was unavailable.
- Final `python -m tests.simulation.run` suites against the built scripts passed 497 standard and 556 League checks, zero failures. `python -m tests.simulation.contract` passed 113 and 129 documentation checks. `python -m unittest tests.test_799x_league_values tests.test_league799x` passed both tests in each checkout.
- The League package check verified 150 functions and identical standalone and ZIP map bytes. These are combined results. Run maintainer CI and a multiplayer lobby before release. No live Warcraft III session was run. Prepared with Codex.
