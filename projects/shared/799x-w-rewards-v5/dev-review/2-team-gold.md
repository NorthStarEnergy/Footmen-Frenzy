# Protect hill income and distribute leaver gold

Only connected humans with living bases share rounded-up hill payouts. Recreate a same-team hill without a reward or timer reset. Kill a computer base with a full army, check inheritance once, and compare frame times on both teams. Try a disconnect during cleanup.

The leaver UI tests also use the key and frame simulation helpers in the Private mode patch. Review those changes together.

## Verification

The combined dev candidate built with the upstream JASS compiler. The integrated test run passed 199 checks and nine focused unit tests. The prepublication check matched the map in a local ZIP and verified 137 functions. These results cover the combined series. Please run CI on this branch and repeat the gameplay checks in a multiplayer lobby. Live gameplay, frame timing and the external bot parser remain unverified.

## Changelog

- 799X: Gold: Protect hill income and distribute leaver gold
