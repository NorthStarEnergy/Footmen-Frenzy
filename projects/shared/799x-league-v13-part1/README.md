# 799X League v13 Part 1

Apply v12-to-v13.patch in the isolated v12 source tree and use the League build tools with the name 799X League v13.w3x. Keep the 799x project separate from Shared Balance. To verify, run verify13.py from the isolated checkout with the original reports folder two levels above it. Use the transpiled build/lua script and place the fixed_deaths, fixed_payouts, part1_roster and switch_combat scenarios from tests/simulation/scenarios with their 799x_ prefixes in build/cases alongside 799x_koth_no_self_attack.lua. Run run13.py. The 40 scenarios produced 328 passing checks. V12 comparison failures include both requested new armor values and old parity errors. No live client test.

Use part2-heroes.patch on the v13 sources only when resuming Part 2. It restores Akama's Veil and Drain changes, enables Guardian and restores the new Guardian spell handlers. Regenerate hotkeys after applying it. Both patches passed git apply --check. Witch Doctor stays in Part 1.

The two attack types using magic among the 51 spawn slots are Banshee and Wraith. Both explicitly enable attack 1 only. The Militia uses only its primary normal attack. The engine range adjustment uses a secondary range field even for single attacks. Eligibility and timing stay per base. Combat stats now use the original troop's settings and upgrades. Only the original RC3 bounty and XP tables apply, with their existing alternate-slot differences. The alternate Dryad bounty differs for Dark Dryad (105 versus 108 base) and several alternate slots retain their starting gold after 47 minutes.

Installed SHA256 b966cc05bd3c1872457cbe678cb5de9dd9ca397f0971f84369b9f0030bd3cbf1
