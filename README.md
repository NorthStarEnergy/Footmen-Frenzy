# Footmen Frenzy

Footmen Frenzy maps, standalone Poker, shared build/install tools, and development history.

| Project | Current baseline | Branch | WC3 test folder |
|---|---|---|---|
| 799X (12 players) | Shared Fixes v85 | Footmen-Frenzy-12p | Tests/799X |
| Solo (4 players) | UPDATE09 | Solo-Foots-4p | Tests/Solo Foots |
| FFA + King (8 players) | v17 | FFA-Foots-8p | Tests/FFA Foots |
| Poker (1–6 players) | v1.6 | Local project | Tests/WC3 Poker |

Poker opens directly into a six-seat, winner-take-all no-limit Hold'em Sit & Go. Each entrant starts with 2,500 chips. Blinds open at 10/20, rise to 15/30 after three minutes, then reach 25/50 with a 5-chip ante per player. Each new level takes effect on the next deal. The sidebar shows the current blinds, ante, and level clock. A single human plays heads-up against the house.

Players who lose their last chip can watch the rest of the tournament. The last player wins all the chips. Afterward, click **Join rematch** to opt in. Any ready player can click **Start game** when at least two players are ready, or when they are the only human left in the lobby. Each rematch starts with fresh stacks and level-one blinds.

Wagers appear on the felt in big blinds. Enter a raise total in BB, adjust it in one-BB steps, drag the stack slider, or select a sizing preset. Press Bet or Raise to commit the total. The [widescreen table preview](projects/poker/table-preview.png) shows a five-player flop.

Mini Foots (8 players) is shelved. Its last published map and editable source are preserved in [the v61 archive](https://github.com/NorthStarEnergy/Footmen-Frenzy/tree/archive/mini-foots-v61/projects/mini).

The casino is available to level-90-and-up admins in the 799X RC49, Solo RC20, and FFA v89 test maps. Open Casino from the in-game menu or type `-casino`. The 799X open poker table needs two admins. A single tester can use House poker in 799X, Practice in Solo, or the house opponent in FFA. Poker tables show the buy-in on the action button. Each blackjack player has a private table with wager controls below the cards. Click the eye beside an active game to watch that player's cards and decisions. Click My table to return. Both games use the player's wallet.

The standalone 799-CASINO map is retired. Its final v13 map and recovered source are preserved at local Git tag `archive/799-casino-v13`. The installed archive is under `Maps/Archive/799-CASINO/Retired v13`.

## Get the project

Install Git and Git LFS, clone this repository, then run `git lfs pull`. Binary maps and imported assets are stored with LFS; pointer files cannot be opened in Warcraft III.

- `projects/<project>/src`: editable files extracted from the exact current release.
- `projects/<project>/release`: complete verified baseline map, including unnamed/protected assets.
- `project.json` and `source-manifest.json`: baseline identity, checksum, and extracted-file inventory.
- `tools`: shared archive, build, and install code.
- `development`: imported historical build scripts, checks, reports, and UI definitions. These are reference history, not the current build entry point. Historical paths and dependencies may refer to the preserved original working folders.

All branches begin with the same complete four-project baseline. Use the named map branch for its changes. Common, Heroes, and Units are shared-development branches, not automatically synchronized modules. Merge reviewed shared changes into the affected map branches.

## Build and install a new test

Windows, Python 3.10+, and a 64-bit StormLib DLL are required. Copy `tools.local.example.json` to `tools.local.json` and set your local tool paths. Changed JASS additionally requires pjass plus Warcraft III common.j and Blizzard.j. Third-party tool binaries are not bundled.

```powershell
.\Build-Map.ps1 -Project 799x -Name FF799X_v86_TEST.w3x
.\Build-Map.ps1 -Project solo -Name Solo_Foots_UPDATE10.w3x
.\Build-Map.ps1 -Project ffa -Name Solo_Foots_8P_FFA_v18.w3x
.\Build-Map.ps1 -Project poker -Name Poker_v1_7.w3x
```

Edit `src` first. This changes the output filename; update map titles in the source separately when appropriate. The builder copies the complete baseline, replaces changed payloads, compiles changed JASS, verifies roundtrip bytes and untouched named entries, and writes its verification report under ignored `build/`. Removing a source file does not delete an archive entry. Game and World Editor testing remain necessary for gameplay changes.

The PowerShell entry point then installs into local `Documents/Warcraft III/Maps/Tests/<map type>`, archives the previous test inside `Test Archives`, and synchronizes `Maps/<map type>`. Exactly one active test remains. Previous main copies go into `Maps/Archive/<map type>`. It never deploys into `Maps/Foots` unless separately requested and never writes maps into OneDrive or singular `Maps/Test`. Use `-Python` or `-MapsRoot` to override local executable/destination paths.

Poker keeps its current map in `Maps/WC3 Poker` and previous main versions in `Maps/WC3 Poker/Archive`. Its matching test copy is in `Maps/Tests/WC3 Poker`.

799X and Solo Foots keep two active test folders inside each family. Open `Shared Balance` for this project's builds or `League` for the CptBeefheart42 maps. Each folder holds one active map and its own Test Archives. The Shared Balance main copy remains directly in the map family folder. The League main copy is in the family's League subfolder. After the split, normal project builds update Shared Balance. To install a verified league map, pass `-Channel Tests -TestTrack League` to the installer. FFA keeps its existing layout.

For a prebuilt validated map, use `tools/Install-Wc3Map.ps1 -Source <path> -Channel Tests -MapType <family>`.

## Iteration backups

For 799X, Solo and FFA, pass `-ChangeNote "Describe the gameplay or source change"` to Build-Map.ps1. After delivery verification the build appends to the repository’s CHANGELOG.md, publishes the active families’ editable sources, shared project assets, release baselines and build entry points to GitHub branch `codex/footmen-iterations`, and saves a dated ZIP and the changelog in `\\RYAN\Users\Ryan1\Transfer\Footmen Frenzy`. Each ZIP can be extracted independently. For a source-only iteration, run `python tools/iteration_backup.py --initial --note "Describe the source change"`. If a destination is unavailable, keep `build/iteration-backups` and run `python tools/iteration_backup.py --retry` to finish delivery.

## Balance wiki

Double-click **[Open Balance Wiki.html](Open%20Balance%20Wiki.html)** in the project folder and choose your map.

The chooser also links to each family's editable source and release snapshot. Run `.\Export-Wiki.ps1 -Source all` to refresh every version in the chooser.

Run this from the repository root to regenerate the offline wiki for each active family's installed test map.

~~~powershell
.\Export-Wiki.ps1
~~~

Open the printed HTML path. Select a portrait to follow a hero, summon, ability, effect, item or upgrade and see what uses it. The Colossal waves pages show the bosses' base stats and wave scaling. Advanced provides the raw IDs, source values, pencil edits and a review of objects and imports with no traced gameplay use. Each edition records its input filename and SHA256. For HTML fragments, JSON, stock-data setup and staging changes, see the [balance wiki guide](tools/wiki/README.md).

## Verification

```powershell
python tools/check_repository.py
python tools/build_map.py 799x --verify-only
```

The first command checks release hashes, required sources, and Python tool syntax without Warcraft tools. The second compares extracted source bytes with a baseline using StormLib; it is intended for an unchanged snapshot. CI checks repository structure and release integrity on Windows with LFS enabled. It does not simulate Warcraft gameplay.

## Migration and retained files

Imported November 5, 2026 from the existing Footmen Frenzy and Solo working folders. All four release checksums match the installed current maps. Original working folders remain as recovery copies. Generated intermediate maps, downloaded runtimes, caches, old binary archives, unrelated NorthStar/SCADA files, and the unrelated source-folder Git history were not uploaded. Current imported assets are preserved in the baseline maps and extracted source; older binary versions remain in the original local archives. See `development/migration-manifest.json` for the transferred development files.

No new license is asserted over Warcraft III or inherited third-party models, textures, sounds, or scripts. Existing asset ownership and permissions continue to apply.
