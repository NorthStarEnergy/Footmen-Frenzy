Hero balance parity for Solo and FFA, December 6, 2026

comparison.html compares the previous testers with the installed 799X Hero Balance Set 5 reference. The reference archive is unchanged. Local hero hiring, map geometry and slot rules stay with their map. The shared roster excludes map-exclusive and dormant kits. The Ring of J33Bus gold cost from Set 4 is included.

port.py accepts a project key, the 799X reference and the exact previous map. SHA-256 checks pin all three inputs. dependencies.json records effective object references that were inherited from stock game data in the reference. The porter moves colliding incoming spells to private IDs, resolves each map's string table, compiles its JASS, and builds from a full copy of the recipient archive.

Use Build-Parity.ps1 with -Python and an interpreter path to build both candidates from their Set 5 predecessors and verify the packed results. With -Install the wrapper requires both predecessor maps to still be active and the previously built candidates to pass verification, then uses the repository installer. To recheck a candidate after installation, pass --verify to port.py with an archived predecessor. Build artifacts and per-object verification manifests are under build/hero-balance-parity/<project>.

The eight targeted simulation checks run the Akama and Firelord scenarios from the pinned 799X checkout against the two candidates' transpiled JASS. The FFA fixture supplies its eight player slots. The simulations do not substitute for a Warcraft III multiplayer playtest.
