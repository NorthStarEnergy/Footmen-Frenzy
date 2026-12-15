# 799X League review for CptBeefheart42

These seven draft changes target footmen-frenzy dev at bcf2188cae28deceeaaa5165297716c67f5a6aed. See branches.json for individual commits and the numbered Markdown files for review steps. Use the patches once or merge the corresponding branches once. Do not apply both.

## Reproduce in a clean checkout

Extract this folder outside the checkout. Set REVIEW to its absolute path in a Bash shell with the upstream build dependencies installed. Start at the exact commit above on a clean local integration branch. Stop on any failure.

~~~bash
set -e
test "$(git rev-parse HEAD)" = bcf2188cae28deceeaaa5165297716c67f5a6aed
test -z "$(git status --porcelain)"
(cd "$REVIEW" && sha256sum -c SHA256SUMS.txt)
for PATCH in "$REVIEW"/[1-7]-*.patch; do
  git -c core.whitespace=cr-at-eol apply --check "$PATCH"
  git -c core.whitespace=cr-at-eol apply "$PATCH"
done
python3 tools/ff build 799x --name "799X W-RC6 Dev review v6.w3x"
python3 tools/ff check
~~~

Numerical order was verified locally. For separate PRs, land Private mode before team gold for the shared test harness. Land the release checker last. Rebuild and repeat the full suite if dev moves.

## Release checks

Set MAP and ZIP to the standalone map and release bundle. Run the following on the combined build and save the approved map SHA-256 independently.

~~~bash
python3 .github/scripts/check_799x.py --map "$MAP" --zip "$ZIP"
~~~

After uploading, point MAP and ZIP at fresh downloads and repeat with --expected-sha256 followed by the approved digest. Stop release if either artifact differs. Review the function manifest and run upstream CI and the external bot parser.

The installed League v6 uses main. This port retains dev draft, substitutions, starting item and hero bounty handling. Grunts and Ghouls in slots 17, 23, 27 and 44 retain dev spawn intervals of 5.5 or 5.75 seconds. The other 47 intervals match v5.

Local combined checks covered compilation, 199 simulation assertions, nine unit tests and 137 packaged functions. Live multiplayer remains required. Follow each numbered test plan. In particular destroy a computer teammate's base with two allies present, check each client's frame timing, verify gold recovery and repeat hill payouts with two, one and zero eligible bases. Check odd totals round up per eligible player and allied hill kills preserve progress without extra gold. Record the replay and candidate hash.

Apply 7-names after the first six when reproducing locally. dev-gate.json is the v5 pre-naming run. dev.json records v6. The v6 release check matched all 137 functions and the packaged map. The 199 simulated assertions were on v5 with identical scripts.
