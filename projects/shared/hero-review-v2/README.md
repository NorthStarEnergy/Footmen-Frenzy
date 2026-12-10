# Hero Review v2

Applied on December 10, 2026 to the installed Sniper Balance v1 maps for 799X, Solo and FFA. Exact input hashes are in inputs.json; complete input maps and changed editable payloads are retained under build/hero-review-v2/projects.

- Jaina cast range reverted to RC6: 500/525/550/575/600/650. Other Breath of Frost changes retained.
- Firelord Volcano range: 1400/1500/1600 to 1300/1400/1500. Strength 18 to 17; intelligence 17 to 16.
- Ravage uses an isolated Entangling Roots copy with RC6 range and cooldown. Other heroes retain their buffs.
- Ratling spell numeric values restored from RC6. Decoy Bomb tick-75 exclusion restored. Original food cost 5 restored. The two isolated spell IDs remain to avoid changing other heroes.
- Death Pact mana restored to zero at all ranks; Chemical Rage mana and transition duration restored to zero; level-6 Blink minimum range restored to zero for Warden, Edge and Shadow Shifter.
- Cat's radius already equals Brewmaster's: 250/350/400/450/500/550. It remains unchanged. The earlier alleged RC6 Haze comparison was actually a comparison against Cleave in the same slot.
- Direct Clockwerk summons now use ncgb/ncgb/ncg1/ncg1/ncg2/ncg2, identical to Tinker's factory. The one-level Lawyer variant, present in 799X, uses ncgb. Spell summon counts/lifetimes remain unchanged.
- Shere-Khan Tiger Swipe radius remains 300/300/350/350/375/400 in both versions.

Changelog: reports/Hero Review v2/Changelog.html. It contains full progressions including unchanged rows, correct spell matching, summon statistics, script comparisons, and a separate rank-5/6 investigation. The investigation flags 46 ability records with relevant native zero-to-nonzero fields; these were not blanket reverted. Live tests are needed to measure combined native/scripted effects.

Validation: all three JASS scripts compiled; archive roundtrip and untouched-entry checks passed; verify.py checked all assigned fields inside each packed output and preserved Sniper, mask and roster changes. Install-Wc3Map.ps1 delivered matching main/test copies and archived predecessors. Delivery hashes and archive checks are recorded in build/hero-review-v2/delivery.json. No live game test was performed.
