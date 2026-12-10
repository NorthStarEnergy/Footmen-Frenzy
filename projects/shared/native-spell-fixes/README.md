# Spell Fixes v3

Reviewed rank-5/6 native payload fixes for 799X, Solo and FFA. Input hashes and the 188 field assignments per family are in inputs.json. Complete predecessors and staged editable sources are under build/native-spell-fixes-v3/projects.

The selected scripted wave spells have their unintended native damage/caps and newly introduced geometry fields restored to zero. Reviewed Earthquake-based spells have native building damage and slow disabled. Pirate and Santa native normal/hero durations return to zero. Hellseeker follow-through returns to zero; Reap's unused native area and Dragon Tamer's unused native damage buff/area are disabled.

Frost Nova-based native spells, Craggy Exterior self-armor, untraced helper records, all JASS, unit/item data, and prior approved hero balance changes are preserved exactly. No gameplay scripts changed, so the previously compiled scripts were retained byte-for-byte.

Standard build_map.py archive roundtrip and untouched-entry checks passed. verify.py confirmed only authorized ability fields changed. Install-Wc3Map.ps1 delivered test/main copies, with hashes and preserved predecessors checked in build/native-spell-fixes-v3/delivery.json. The wiki was refreshed from installed maps. No live game test performed.

Full rank progressions for this fix: reports/Spell Fixes v3/Changelog.html.
