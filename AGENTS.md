# Footmen Frenzy project instructions

Work autonomously; do not ask for routine confirmation. Preserve user changes and previous map builds.

Pass a plain-language `-ChangeNote` to Build-Map.ps1 for every 799X, Solo, and FFA iteration. For source-only iterations or a prevalidated map installed directly, run `python tools/iteration_backup.py --initial --note "<describe the iteration>"` after the changes. Resolve queued backups with `python tools/iteration_backup.py --retry`. Check CHANGELOG.md for the shared iteration history.

Mini Foots is shelved at GitHub tag `archive/mini-foots-v61`. Skip Mini Foots in shared changes, builds, installs, and publication until the owner asks to resume.

799-CASINO standalone is retired at local tag `archive/799-casino-v13`. Apply casino changes to 799X, Solo Foots, and FFA Foots. Keep the standalone archives for recovery.

This repository owns all four map projects. Read README.md and the selected projects/<project>/project.json. Use repository-relative paths; do not depend on the former ChatGPT working folders or OneDrive. Historical scripts in development are reference material; the current build entry point is Build-Map.ps1.

Every new validated test build MUST finish by using Build-Map.ps1, which builds, checks, and installs, or tools/Install-Wc3Map.ps1 for an already validated output. Do not report completion before delivery succeeds. Map families: 799x -> 799X; solo -> Solo Foots; mini -> Mini Foots; ffa -> FFA Foots. An FFA filename containing Solo does not change its family.

Use local Documents/Warcraft III/Maps/Tests/<family>. For 799X and Solo Foots, keep one active map in each of the League and Shared Balance test subfolders, with no active map directly in the family test folder. League syncs to Maps/<family>/League and Shared Balance syncs directly to Maps/<family>. Keep exactly ONE active map directly inside every unsplit family folder; previous tests belong in its Test Archives. Update Maps/<family> to the same filename and SHA256, archiving the previous main copy under Maps/Archive/<family>. Verify both copies and the old test's preservation. Never install into OneDrive or Maps/Test. Maps/Foots is reserved for separately authorized live deployments.

Keep current releases and binary assets in Git LFS. Do not commit tools.local.json, credentials, build outputs, downloaded tools, or old binary caches. Retain the complete baseline map to preserve protected/unnamed archive entries. Compile changed JASS and perform archive roundtrip checks. Report whether live game testing was performed; static checks are not gameplay verification.
