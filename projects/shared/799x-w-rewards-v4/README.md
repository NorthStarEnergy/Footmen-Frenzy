# League Rewards v4

Public, Private and Tournament are now distinct menu options. Private retains the former Pro settings and scoring ID. Players vote for 0, 1, 2, 3, 4, 5 or 10 waves. Most votes wins. Ties and empty votes default to 10 after a maximum of ten seconds. Zero disables the Colossal timer. Public remains capped at ten and Tournament retains host selection.

Apply main-to-rewards-v4.patch to the upstream commit in rebuild.json, or apply 17-private-mode.patch alone on v3. Run python tools/ff build 799x --name "799X W-RC6 Rewards v4.w3x" with the upstream build dependencies. Both patches were checked forward and in reverse. See verification.json, installed.json and simulations.md for the local checks. No live Warcraft test was performed.
