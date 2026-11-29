# Dr. Mundo (WIP)

Type `-mundo` during a match in the 799X, Solo Foots, or FFA Foots Mundo test build. The first use spawns him at your starting location. Using the command again selects him or revives him there.

| Ability | Behavior |
| --- | --- |
| Infected Cleaver | Flies up to 1,100 units at 1,100 units per second. The first eligible enemy triggers a 180-radius hit. Damage increases with flight distance and Mundo’s missing health at cast time. Only the first target receives the wound, and Mundo heals once per impact. |
| Poison Gas | Right-click to enable or disable autocast. Gas spends both health and mana from the first cloud. Over 10 seconds the damage and both costs double. At rank 1 the drain rises from 12 to 24 HP and from 6 to 12 mana per second. Each additional rank adds 4 HP and 2 mana per second to the starting rates. Gas shuts off when Mundo cannot pay either cost. He has 250 base mana and 1 base mana regeneration per second. The icon starts green, turns amber at 3.5 seconds, and turns red at 7 seconds. Turning gas off resets its heat. |
| Maul | Targets an enemy ground unit and throws it up to 200–350 units behind Mundo. Terrain can shorten the throw. |
| Undying | Grants regeneration and combat bonuses. Taking lethal damage during Undying starts his final 10 seconds. |

## Development files

Use the `functions.j` and object records under the target family. Place the declarations from `globals.j` in the map globals once, retain the family missile engine and shared combat helpers, and call `MU_Init()` once during initialization. Assets use their map-relative paths. The `-mundo` command is specific to the playable tests.
