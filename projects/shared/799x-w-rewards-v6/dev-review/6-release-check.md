# Verify the packaged League release

Review after all five gameplay changes. Verify both standalone and zipped maps with the checker and independently review the function manifest. Confirm a wrong price, stale script or substituted ZIP fails before publication.

Review after the gameplay patches. This guard is intentionally tied to the combined build.

## Verification

The combined dev candidate built with the upstream JASS compiler. The integrated test run passed 199 checks and nine focused unit tests. The prepublication check matched the map in a local ZIP and verified 137 functions. These results cover the combined series. Please run CI on this branch and repeat the gameplay checks in a multiplayer lobby. Live gameplay, frame timing and the external bot parser remain unverified.

## Changelog

- none
