# 799X League v11

Apply v10-to-v11.patch to the isolated League v10 checkout with git apply --ignore-space-change. Keep the shared bonus functions together with the new League helpers in this build. Do not copy the shared file into other map tracks on its own.

Use the League v10 build process with the output name 799X League v11.w3x. Run verify11.py from the isolated build directory. To reproduce simulations, transpile the assembled JASS to build/lua/799x.lua and place 799x_drain.lua, 799x_veil.lua, 799x_koth_no_self_attack.lua plus the patched scenarios 799x_normalized.lua and 799x_reward_deaths.lua in build/cases. Run run11.py and check each case exit code. The two logs cover 249 checks and 8 additional kill-event checks. No live gameplay test.

The accelerated slots retain W-RC3 average gold including dice, native XP using adjacent levels, and eligible bonus XP per minute. Unburrowing retains rolled settings. Chemical Rage pays the flat hero bounty. See reports/799x-v11-rewards/comparison.html for assumptions, caveats, and all 51 slots.

v10 SHA256 b0227be27abcd62b4f1443b368df216ffcb5c2df5597561fdcfc932908f829a1
v11 SHA256 e34471799e2140ff648d63e6f815755563a049c736d7fedec5edd49e20ecef19
