# 799X RC2 Team Gold v1

This is a local League test based on [CptBeefheart42’s RC2](https://github.com/CptBeefheart42/footmen-frenzy/releases/tag/7.10.0-rc2). The December 10 Balance Recovery candidate and active Shared Balance fallback remain unchanged.

## What the match showed

The 00:41 autosave on December 15 identifies the RC2 map. Team 2 had humans in slots 4 and 5 and a computer in slot 6. The result log lists Orange's elimination at 21:01. The replay includes both a lag report and the two teammates saying they missed the gold. The result log credits 1,920 gold out of Orange and 960 into each human slot. RC2's counters record the scripted amount. They cannot establish what each client displayed. The log also gives all three slots the same 1,567 hill gold, including Orange.

The original hill timer counted playing slots, then paid the entire team without checking eligibility. Its fixed extra coin for the first member of a two-player team could overpay even an evenly divisible amount. The original base death path ran a synchronous wave of unit deaths before paying out, using shared temporary player variables. This is a possible source of stutter and stale state. No client performance trace was available to identify the cause.

## Changes

- Require an active, connected human with a living base. Exclude computers, leavers, kicked and eliminated slots. Both periodic income and capture gold use the same rule. Neutralize the hill if no eligible players remain.
- Round each hill share up. For a 9-gold tick, one human receives 9, two receive 5 each, and three receive 3 each. Count the credited gold on the board. Disable the native killer bounty to avoid paying twice.
- Transfer the fallen base's available balance before unit cleanup. Show the actual increase and new balance to each recipient. The split transfers existing gold. An odd coin goes to the last eligible slot on final payment. While a leaver's base is standing, an odd coin stays there until the next split.
- Make the Destroyer and Leaver Gold controls use the same recipient check. Keep ordinary player-directed pooling separate.
- Pause and hide abandoned troops, then process at most six queued deaths every 1/32 second. This targets the burst of death callbacks. The existing delayed removal of inactive units stays in place.
- Use the Balance Recovery price of 50,000 gold for Ring of J33Bus at the Altar of Legends. Stock RC2 costs 30,000.
- Rename the original Leaver Gold button argument to avoid a built-in type name in pjass.

## Reproduce and verify

Save the original release in `build/upstream/CptBeefheart42/7.10.0-rc2/` using its published filename. Run `python projects/shared/rc2-team-gold/patch.py` from the project root with the configured StormLib and pjass tools, then `python projects/shared/rc2-team-gold/verify.py`. The patch checks the source hash before editing a separate copy. It changes runtime JASS, the title string and the single item price. Existing World Editor trigger sources remain those of RC2. Reproduce from the supplied overlay if rebuilding.

All 1,445 entries checked. Only the three specified payloads and MPQ attributes changed. The regular Shared Balance builder requires the local Witch Doctor ward kit. This release preserves RC2's kit and uses the verified-map installer with the League track. The payout tests translate the packed integer helpers into a simulated player state. They cover 8,586 scenarios plus a balance cap and a mid-game departure.

Before live use, start a fresh lobby with two humans and one computer on the team. Take the hill, verify each recipient's balance at the 9-gold stage, then destroy the computer's base while it has a large army. Check both payout messages, the next hill tick, troop cleanup and frame times on both clients. Repeat with a leaver, a single survivor and no survivors. No live game was run during this build.

Source SHA-256 `b657f0c2b80ce871819170999671be4ff0db4340596415b46d5203f72e996116`

Installed SHA-256 `26278928d7d11240190e799d3e826550e56781bbf0e03eefce2fe92c2021bbda`

