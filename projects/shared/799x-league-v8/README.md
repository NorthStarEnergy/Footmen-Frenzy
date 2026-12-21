# League v8

Installed 799X League v8. Restored Cat, Akama, Witch Doctor and independent spells, matched Ravage to W-RC3, updated hero stats and spells, set RC3 tech prices and uniform switching costs. Verified 126 simulation checks and 14 object round trips. No live lobby. Archived v7. Local backup only. SHA256 5c527a9d623fcf9703a43c91f1d1ef340d76cc96b03fc7b8be454212adea49d1.

Apply v7-to-v8.patch with git apply --ignore-space-change from the League v7 source root. The patch includes the restored definitions and scripts. make8.py records how they were recovered from the local fix32/balance checkout. The patch is the portable option. For the simulations place the two Lua cases in build/cases and run run7.py with the transpiled v8 script in build/lua. See tech8.csv for prices and v8sim.log for results.
