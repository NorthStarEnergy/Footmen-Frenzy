# League hero balance follow-up

This 799X source patch targets the combined #21 through #53 tree based on dev bcf2188 with #27 at 108f645. It intentionally supersedes several earlier Recovery values. Apply after the full set. Do not apply to unmodified dev or overwrite the current League installation.

1. Run `git apply --check league.patch brewer.patch hero-tests.patch` from the combined checkout, using the full paths to the three patches.
2. Apply all three with `git apply league.patch brewer.patch hero-tests.patch`. The second patch updates just the reviewed hash for Brewer's summon stats. That function matches League v6. The test patch sets the League recruitment expectations for 799X and keeps Solo unchanged.
3. Run `python tools/ff check` and use the release checker on the resulting 799X map and release ZIP before publishing.
4. In a full test lobby, verify the hero stats at recruitment, rank 6 spells and ultimate level caps. Check Reposition after cancellation, death and an ordinary attack. Test both Staff travel distances, Trample and Charge collision, Absinthe, Queen's web and the summoned units. Verify the three newer heroes can roll naturally and test the remaining learn text in the client.

## Scope

The CSV lists 314 object fields and eight recruitment settings. In addition, the script restores Searing Shot damage (150/250/325/400/500/700), Golovu travel (2000) and counter, Jungle stop distance (950), River distance (1000), Absinthe radius (350/400/500), Trample and Charge movement, and Brewer's HP and attack progression. Reposition keeps range restoration with one timer tick for buff registration. Spiderling Swarm uses the effective League radii 225/250/275.

Retained the current hero roster, replacement kits, dummy damage protections, per-cast tracking, observer and draft rules, and unrelated economy changes. Guardian, Gul'dan and Gragas have no equivalent active League kit. Witch Doctor, Cat and Akama retain their replacement spells. Reposition retains its five-second follow-up. The 188 native spell fixes are outside this change. Some tooltips and learn descriptions need an in-client review.

This is a review candidate. No live client session or upstream merge was performed.
