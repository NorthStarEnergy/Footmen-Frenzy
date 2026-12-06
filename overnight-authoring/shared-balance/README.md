# Private test map source

This folder contains the authoring recipe for the 799X, Solo Foots and local FFA Foots Shared Balance testers. The league contribution is reviewed separately in [PR #15](https://github.com/CptBeefheart42/footmen-frenzy/pull/15).

On a Windows authoring machine place a local tools.local.json beside Build-Map.ps1, using the repository's normal StormLib, pjass, common.j and Blizzard.j configuration. The recipe looks for the exact three private predecessor archives listed in projects/shared/shared-balance/predecessors.json inside the Warcraft III map folders. It also checks the SHA-256 of the original 799W RC6 map before reading it. The private map archives and local tool configuration are excluded from this branch.

Run python tools/stage_shared_balance.py stage to create the three isolated input projects in build/shared-balance-review. The staged Build-Map.ps1 builds, verifies and installs a named test map for one family. Use the output names listed in review/Verified builds.json. After building the three maps, python tools/verify_shared_balance.py reads the packed gameplay data back. Archive timestamps may differ across builds. The recorded hashes identify the actual delivered copies.

The original Warcraft III client was not run. See review/Maintainer handoff.md for gameplay checks before a league release.
