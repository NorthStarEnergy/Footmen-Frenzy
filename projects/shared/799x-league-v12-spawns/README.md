# 799X League v12

Apply v10-to-v12.patch to the isolated League v10 checkout with git apply --ignore-space-change. Build 799X League v12.w3x with the League v10 tools. The only packed JASS changes from v10 are the 14 spawn intervals and the flat Chemical Rage bounty. All 14 object files match. Unit XP and bounty settings remain exactly as in v10, including the late bounty change. Faster troops can now generate more gold and XP per minute.

Run verify12.py from the isolated build folder. Transpile the script into build/lua/799x.lua. Place the three Lua cases from this folder and both new fixed payout and death scenarios from the patch into build/cases. Run run12.py and check each scenario exit status. 257 checks passed. No live gameplay test.

SHA256 cd85add5db7b2a7cd75cfd32e339b98f03cf18496ba853d81028f2fb1b79fffe
