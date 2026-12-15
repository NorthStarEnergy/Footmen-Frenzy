# Add Private wave voting and immediate pooling

Public stops at ten waves. Private starts with 140 gold per player, allied transfers at once and a vote for 0, 1, 2, 3, 4, 5 or 10. Ties default to 10. Check F3, -pool and Allies at time zero. Tournament keeps host selection. Preserve the internal Pro flag for scoring.

The leaver UI tests also use the key and frame simulation helpers in the Private mode patch. Review those changes together.

## Verification

The combined dev candidate built with the upstream JASS compiler. The integrated test run passed 199 checks and nine focused unit tests. The prepublication check matched the map in a local ZIP and verified 137 functions. These results cover the combined series. Please run CI on this branch and repeat the gameplay checks in a multiplayer lobby. Live gameplay, frame timing and the external bot parser remain unverified.

## Changelog

- 799X: Mode: Add Private wave voting and immediate pooling
