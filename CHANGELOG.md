# Footmen iteration changelog

## 2026-12-10T11:02:42+00:00 · Source checkpoint

Start the combined iteration history with the current 799X, Solo Foots and FFA Foots sources.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-10T11:10:53+00:00 · Source checkpoint

Add the project handoff with installed test maps, build and recovery instructions. Include HANDOFF.md in future checkpoints.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-10T14:42:06+00:00 · Source checkpoint

Installed and verified 799X RC6 Mass Restored v1.w3x (SHA256 972e9622000930c2614e6843d9ed20df92834c04cf9009694967403251a6d1c9). Restored W-RC6 footman base spawning, original eligibility/cap/stat/protection/autosend branch and mass lifecycle; disabled hidden center-wall staging. Only three gameplay functions and the map title changed from Spell Fixes v3; no XP or Colossal bonus added. Source overlay, complete current-map baseline, donor reference, nine passing regression checks and delivery evidence are under projects/shared/799x-rc6-mass. Existing main checkout edits and League/Solo/FFA/Mini preserved. Both active Shared Balance copies verified; prior test and main copies archived. No live Warcraft game test.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-10T14:58:41+00:00 · Source checkpoint

Installed 799X RC6 Mass Archer Regen v2.w3x, SHA256 c3ba1eaf1d01e15eccce6cce15e1fed8859b2b74f5f418e6a1726252c2f734db. Set Burning Archer nskf base mana regeneration from 2 to 1 mana/sec only. Starting/max mana remain 150/150 and arrows cost 7 mana. RC6 mass restoration and all JASS preserved byte-for-byte. Checked all 1424 original archive entries; only the unit object payload and title/info changed. Verified both active copies and archived prior v1 copies. Feature source/baseline/evidence under projects/shared/799x-burning-archer-regen; existing main source edits preserved. No live game test.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-10T15:14:02+00:00 · Source checkpoint

Installed 799X RC6 Mass Tooltip Review v3.w3x, SHA256 738ed9811f315ba116fc59b7e4ce4bcc502efc5dd8573cac33903a952045cef7. Refreshed all 51 production base tooltip panels, Burning Archer and Unholy Frenzy tips, Tiger Swipe and Tiger Strike learn tips, and stale Reposition mana and Ravage root cooldown text (74 edits across object layers). Inventoried 12746 tooltip rows including literal runtime writes. The script and non-tooltip object data are byte-identical to Archer Regen v2. Verified both Shared Balance copies, last map archived. Source overlay and evidence: projects/shared/799x-tooltip-review. Static verification only; no live match.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-10T15:17:41+00:00 · Source checkpoint

Installed 799X RC6 Mass Tooltip Review v4.w3x, SHA256 932b849a627b4ecfcf0238a086c41af0bbc175e99cb6f26101321d16f7c7e44b. Supersedes v3: the earlier parser read 9.5s as 9; corrected the decimal parser, rebuilt from clean Archer Regen v2 and preserved Ravage Roots original 8.5/9.5-second wording. 66 verified text edits versus v2, including all 51 production base panels, Burning Archer and Unholy Frenzy, Tiger Swipe and Tiger Strike learn text, and Reposition ranks 1–3. All 4102 recognized cast claims match. JASS and non-tooltip data unchanged, both map copies and archived versions verified. No live game test.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-10T15:30:25+00:00 · Source checkpoint

Installed Solo Foots Peasant Hotkeys v4.w3x, SHA256 81b8c26ecb485e920fd74526616586e9b263fc37a1464229dc52c9a4a3abf29b, to Solo Shared Balance and archived Spell Fixes v3. Matched full 799X worker Blink exactly: Z, bottom-left. Moved the native neutral Build command to X, second bottom-row slot, and clarified the recruitable Peasant tooltip. Repair remains C. Checked Arcane Tower of Terror: Reveal Q, Frostbolt D, Nuke X and Dispel C occupy distinct slots, upgrade F; no tower edits. All 1416 predecessor payloads accounted for; executable JASS and gameplay object data unchanged. Source overlay and verification at projects/shared/solo-peasant-build-command. Packed-data verification completed.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-10T17:18:58+00:00 · Source checkpoint

Installed 799X RC6 Mass Cannibalize v5.w3x (SHA256 a894a4d2833e9e668df7eab4f358d18ab41a53e25f6ec73564a9a926af579554) to both Shared Balance locations. Added a dedicated native Cannibalize to Abomination and Dark Abomination: C, first free bottom-row slot; consumes a nearby corpse to heal 48 HP/sec for 25 seconds, capped at 1200. Updated unit and four production-base tooltips. Existing Cannibalize users, projectile/other unit values and executable JASS preserved. Checked 1424 predecessor entries, matching installed hashes, prior v4 copies archived. Source overlay and evidence: projects/shared/799x-abomination-cannibalize. No live game test.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-10T17:36:07+00:00 · Source checkpoint

Installed 799X RC6 Mass Cannibalize v6.w3x (SHA256 c63011be99b1c2f3c10cad00aded175db677dbcd613cf8d076f43899b535afab). Set the Abomination and Dark Abomination Cannibalize cooldown to 120 seconds and updated its tooltip. Healing remains 48 HP/sec for up to 25 seconds, capped at 1200, on C. Read back both installed Shared Balance copies and all 1424 predecessor entries; v5 archived. No live match tested.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-10T19:12:28+00:00 · Source checkpoint

Installed and verified 799X RC6 Shared Balance v8, Solo Foots Shared Balance v5, and FFA Foots Shared Balance v4. Synchronized all 51 troop spawn intervals, set Berserker attack interval to 1.15s and added 0.5 HP/sec to its passive, set Burning Archer to 1 mana/sec, and gave both Abominations Cannibalize on C with a 120s cooldown. Ported the visible RC6 footman opening to Solo and FFA, updated troop and spell tooltips, and standardized Peasant Blink Z, Build X, Repair C. Warlocks remain in slots 10 and 40. Compiled JASS and compared all predecessor archive entries; verified both installed copies and archived the predecessors. Refreshed the local Balance Wiki for all three. Source overlays and verified hashes are in projects/shared/troop-balance-parity. No live match was tested.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-10T21:08:58+00:00 · Source checkpoint

Installed Solo Foots Shared Balance v6 with both tech unlocks 20 seconds later (1:50 and 4:00) and FFA Foots Shared Balance v5 with tech at 1:50 and 2:20. Only the two normal startup timer values and map titles changed. Compiled both scripts; verified every packed archive entry, matching test and main copies, and the archived predecessors. Updated the local Solo and FFA wiki exports. Source and evidence: projects/shared/solo-ffa-tech-timing. No live match was tested.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-10T22:31:37+00:00 · Source checkpoint

Installed Hotkey HUD v1 for 799X, Solo and FFA. The Warcraft-style command card previews Death Knight spell positions with editable bottom-row bindings and all six inventory keys. Existing binding behavior is retained. Compiled and checked each map archive and verified installed copies and predecessors. No live client test.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-11T03:33:46+00:00 · Source checkpoint

Documented the newest 799X RC6 Balance Recovery test candidate. Rebuilt the pre-HUD Shared Balance v8 gameplay on the previously playable Hero Test 1 archive, with personal taverns at 70% scale and 320 units toward centre. JASS compiled and 1426 archive payloads matched v8 apart from the map titles. Automated lobby verification was blocked before launch; Hero Test 1 remains the active fallback. Refreshed the candidate and fallback wikis and verified the Solo, FFA and W-RC6 wiki map identities. Release notes and evidence: projects/shared/799x-lobby-recovery.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-15T09:13:47+00:00 · Source checkpoint

Installed 799X RC2 Team Gold v1 in both League folders from CptBeefheart42's verified 7.10.0-rc2. Split hill income and capture gold evenly among connected humans with living bases, rounding up. Pay inheritance before cleanup, show the credited amount and balance, and process computer and leaver troop deaths in batches. Match our 50,000-gold Ring of J33Bus. Compiled JASS, checked 1,445 archive entries, passed 8,586 simulated payout cases plus cap and departure checks, and verified both installs and both archived predecessors. Shared Balance unchanged. No live game or frame-time test. Source and verification in projects/shared/rc2-team-gold. SHA256 26278928d7d11240190e799d3e826550e56781bbf0e03eefce2fe92c2021bbda.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-15T10:20:14+00:00 · Source checkpoint

Installed 799X W-RC6 Rewards v1 in both League locations and archived both copies of Team Gold v1. Used CptBeefheart42 main 8c04031 with our merged changes. Restored 799W-RC6 XP and native kill bounties in Public and Inhouse. After the first real hero reaches level four, trailing players get double XP until their own hero reaches four. Kept the 50,000-gold Ring, living human hill split, inheritance and batched cleanup. Shared Balance unchanged. Checked all 269 reward assignments and 1,445 archive entries, 56 simulations and 202 selected checks. Upstream pinned PJASS passed. The separate local compiler flags the unchanged upstream button parameter. No live game or frame-time test. Rebuild patch and verification in projects/shared/799x-w-rewards. Map SHA256 5768c0e2b0f876566e0ad52c5e5bea77f8d564a9469e4b302bbe4af9045951d7.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-15T12:15:09+00:00 · Source checkpoint

Installed 799X W-RC6 Rewards v2 in both League folders. Changed the Ring of J33bus sold by the Altar of Legends from 50,000 to 40,000 gold. All 1,445 archive entries checked, JASS unchanged. Verified both archived v1 copies and unchanged Shared Balance. The release check accepted v2 and rejected the older price. No live game test. See projects/shared/799x-w-rewards-v2.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-15T12:26:06+00:00 · Source checkpoint

Installed 799X W-RC6 Rewards v3 in both League folders. Pro starts all players at 140 gold with immediate ally pooling. Capped Public at ten Colossal waves. Restored the 4.5 armor Fortification Aura within 1,000 range until 5:30 on nine bases and 950 HP on both Militia spawn paths. Kept the Ring of J33bus at 40,000. Verified 1,445 archive entries, 183 simulation checks, both v2 archives and unchanged Shared Balance. No live game test. Rebuild and release checks in projects/shared/799x-w-rewards-v3. SHA256 92289e1ddae30bde637e7072691a4be8e47405a758a2211e69a99e4aea739154.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-15T12:34:21+00:00 · Source checkpoint

Installed 799X W-RC6 Rewards v4. Renamed Pro to Private and the old Private option to Tournament. Private players vote for 0, 1, 2, 3, 4, 5 or 10 Colossal waves. Zero disables Colossals. Ties or no votes default to 10. Verified both League installs and v3 archives, unchanged Shared Balance, compilation, 1,445 archive entries and 202 simulation checks. No live test. Source in projects/shared/799x-w-rewards-v4.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-15T13:07:32+00:00 · Source checkpoint

Installed 799X W-RC6 Rewards v5. Fixed the 22 W spawn level overrides and blocked duplicate same-team hill rewards without resetting control or progress. Verified both copies, both v4 archives, 1445 entries and 204 simulation checks. Prepared six dev review branches separately with 199 simulation checks and 9 unit tests. No live Warcraft test. See projects/shared/799x-w-rewards-v5.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-15T13:16:15+00:00 · Source checkpoint

Installed 799X League Rewards v6. Restored W-RC6 miRaculix item and Mad Wizard names and credited RJE, miRaculix, Cptbeefheart & OH.noes. Verified both v6 copies, both v5 archives and unchanged packed scripts on main and dev. No live test. Seven review patches under projects/shared/799x-w-rewards-v6.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-15T13:25:06+00:00 · Source checkpoint

799X dev review v7b source only. Removed all four reserved tavern selections. Random Hero appears only on the second carry page at Z. All eight patches applied on dev, 208 checks and packaged 148-function verification passed. No live test. Installed League v6 unchanged.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-15T13:47:08+00:00 · Source checkpoint

Optional 799X Stats and Hotkeys source change in PR 29. The Hotkeys button now sits inside Stats. Compiled on clean dev, checked packed JASS and passed three UI simulations. No live game test or map install. See projects/shared/799x-stats-side.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-15T17:22:54+00:00 · Source checkpoint

Audit 42 missing hero overrides against Recovery and preserve 16 separate 799X dev patches with tests for CptBeef. Packed integration matched all 317 review fields and 188 spell fixes.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-15T19:17:21+00:00 · Source checkpoint

Saved eight separate 799X review patches for the southwest shops, seat six selector, debug vote, ally votes, leaver notices, duplicate Random picks and the damage table guard, plus the matching release check.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-15T19:47:22+00:00 · Source checkpoint

Prepared a source-only 799X League v6 hero balance follow-up for the combined 33 drafts. Preserved current kits and repaired scripted hero stats, spell values and summons with the matching Brewer release check.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-15T19:49:29+00:00 · Source checkpoint

Include the verified Shere-Khan recruitment expectations for 799X League in the hero follow-up. Solo expectations remain unchanged.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-15T20:30:37+00:00 · Source checkpoint

Published separate League v6 hero drafts 54 through 80 with tests and CptBeef's merge instructions. Keep 20 earlier drafts and replace 27 and 31 through 42.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-15T22:15:17+00:00 · Source checkpoint

Verified the 50-PR 799X handoff for CptBeef. Fixed All Random and repicks, restored the Chemical Rage bounty and League troop values, aligned Ratling food and added final release checks. Merge PR 80 last.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-16T02:53:13+00:00 · Source checkpoint

Resolve the 50 CptBeef drafts on main 8c04031 and preserve both merge orders, League opt-in rules, all reviewed revisions and the verified forward and reverse recovery patch. Standard and League simulations passed 497 and 556 checks. Windows tooling, external bot and live lobby verification remain open.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-16T02:58:16+00:00 · Source checkpoint

Record all 50 verified single-commit PR revisions against CptBeef main 8c04031 and their GitHub merge status. Rehearsed the maintainer's linear import in order and verified the identical tested tree e2177daf. Preserve recovery patch line endings. The gameplay sources are unchanged from the previous checkpoint.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-16T03:00:18+00:00 · Source checkpoint

Keep the 50-PR offline recovery patch byte-for-byte in Git using a root attributes rule. This supersedes the line-normalized Git copy at 932b7fa. No gameplay changes.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-16T04:06:22+00:00 · Source checkpoint

Save the 54 reviewed CptBeef main revisions and the reversible source patch. Added neutral hill resets, fourth hill scheduling, inactive-army cleanup and portable tests in drafts 84 through 87. Updated the gold, spell, troop, repick and package reviews. Both full checks passed on main 8c04031 with 519 standard and 578 League simulation checks. No installed map changed.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-21T06:00:18.482390+00:00 · League v7

Installed 799X League v7. Restored 100 gold and 230-second competitive pooling, tuned troops and spells, added Decoy Bomb impact damage and verified 119 targeted checks. Both v6 copies archived. No live test. Local backup only. SHA256 a26945ab57c0982951efb1b712facdcef6f5154a62482c75a8f5cc2512447874.

## 2026-12-21T06:21:36.306174+00:00 · League v8

Installed 799X League v8. Restored Cat, Akama, Witch Doctor and independent spells, matched Ravage to W-RC3, updated hero stats and spells, set RC3 tech prices and uniform switching costs. Verified 126 simulation checks and 14 object round trips. No live lobby. Archived v7. Local backup only. SHA256 5c527a9d623fcf9703a43c91f1d1ef340d76cc96b03fc7b8be454212adea49d1.

## 2026-12-21T06:27:06+00:00 · Source checkpoint

Installed 799X League v9 for Part 1 with Stats and the hotkey editor disabled. All 14 object files match v8. Part 2 adds Gragas and Gul'Dan and restores both panels. No live game test.

Current workspace sources for 799X, Solo Foots, and FFA Foots.

## 2026-12-21T07:13:06.5631321Z · League v10 Guardian

Enabled Guardian for Part 1. Verified both installed copies and archived v9. Concurrent hill changes included in b0227be27abcd62b4f1443b368df216ffcb5c2df5597561fdcfc932908f829a1. Three roster checks passed. Local checkpoint only. No live test.

## 2026-12-21T07:15:33.268228+00:00 · League v10 verification

Confirmed the installed Guardian build includes hill ownership and allied attack protection, Lawyer summon and interval fixes, Jaina damage correction, Scout cooldown and Holy Dog Aura duration. Verified 142 simulation checks and 14 object round trips. Both v9 archives preserved. Local checkpoint only. No live game test.

## 2026-12-21T08:09:13.188779+00:00 · League v11 spawn rewards

Adjusted seven troop intervals and kept Crypt Fiends at 6.5 seconds. Matched W-RC3 average gold and XP per minute across 51 slots, including late bounties. Restored CPT flat Chemical Rage bounty and retained v10 catch-up and hill payouts. Both League copies verified, both v10 copies archived. Passed JASS and archive checks and 257 simulation checks. Local checkpoint only. No live gameplay test.

## 2026-12-21T08:15:42.438584+00:00 · League v12 restored troop rewards

Restored v10 per-kill troop bounties and experience including fixed unit levels. Retained v11 spawn intervals, flat Chemical Rage bounty, catch-up and hill payout. Both League copies verified, both v11 copies archived. Passed JASS and archive checks and 257 simulation checks. Local checkpoint only. No live gameplay test.

## 2026-12-21T08:46:03.272845+00:00 · League v13 Part 1

Kept the Witch Doctor wards, restored Akama Shadow Clone and deferred the rework and Guardian to Part 2. Restored RC3 Archer and Huntress timing, medium armor and single attacks on Banshee, Wraith and Militia. Fixed race-switch range and armor parity and isolated Naga Summoner armor. Cleared 127 rank 5 and 6 overrides while retaining Decoy impact. Both League copies verified, v12 preserved. Passed 328 simulation checks, JASS compilation and 14 object round trips. Local checkpoint only. No live game test.

## 2026-12-21T10:15:00+00:00 · ffa — FFA Foots Shared Balance v8.w3x

Update eight-player FFA and King to League v13 balance with the Part 2 heroes and panels. Start with 100 gold, unlock tech at 3:30, 8:00 and 10:30, match troop intervals and switch upgrades, repair draft and hill handling and add Decoy impact. Preserve the earlier FFA working tree. Passed 101 simulated checks and 14 object round trips. No live lobby test.

Installed and verified. Map SHA256 `05a8e2ab8deee80ffb389179a29ce6668c1d6fa840e201c5d511f4859956dd0d`. 1625 payloads checked.

## 2026-12-21T10:28:26+00:00 · ffa — FFA Foots Shared Balance v9.w3x

Balance all eight FFA bases with matching shop rows, 450 buyer range and equal access. Remove four-corner push and kill zones, fix shop hotkeys, prevent page changes from resetting stock, remove repeat free amulet purchases and refund the full 450 for a capped summon. Keep v8 hero, troop and economy balance. Passed 128 simulation checks, layout and object checks. No live lobby test.

Installed and verified. Map SHA256 `e65cf63f57d5ea9d30951c97d4eaf930dadb1dbec459286cf687b25bd1bde0d6`. 1625 payloads checked.
