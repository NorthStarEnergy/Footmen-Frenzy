# Sergeant Hammer (WIP)

RJE development hero for Warcraft III. The tank model, portrait, gun and transformation sounds, Siege Mode, and Concussive Blast come from Theo’s *Footmen Frenzy Forever* 7.09. The three additional spells are specific to this kit.

| Key | Ability | Mechanics |
| --- | --- | --- |
| Q | Siege Mode | A 1.5-second transformation deploys or packs the tank. Switching has a 3-second lockout. The deployed tank is stationary, has 950–1,400 range and gains 20–100 attack damage. Enemy ground units near the target take 80% splash within 250 and 50% out to 350. |
| W | Concussive Blast | A line shot deals 75–475 damage and pushes enemy ground units back 300–600. Cooldown 11 seconds. |
| E | Marker Shell | Aim within 1,100 range. A ground marker and visible shell arc give enemies 1.4 seconds to leave the 175-radius impact. Deals 95–320 magic damage. Cooldown 9 seconds. |
| D | Field Repairs | Gain 5–15 armor and recover 10–30 HP per second for 6 seconds in either stance. Cooldown 18 seconds. |
| R | Forward Battery | The first aimed shot sets the firing position and starts a 6-second window. Aim up to two more shots from that position. Each bomb marks a 300-radius area for 1.75 seconds and deals 220/300/380 magic damage. Range is 2,600/2,900/3,200. The 60/50/40-second cooldown starts on the third shot or when the window closes. |

Q, W, E, and D have six ranks. R has three ranks, available at hero levels 6, 11, and 16. Bombs hit enemy ground units and structures. Once fired, a shell lands at its marked point even if the caster moves.

## Import

1. Import the contents of `Assets` under their exact relative paths. The model textures at the top level use bare filenames.
2. Merge the objects from the three `war3map.*.txt` files into your map’s object source. For a blank development map, the included `Sergeant Hammer.w3o` contains the same objects for the World Editor’s **Import All Object Data** command. That command replaces the destination’s object tables.
3. Merge the globals from `artillery.j` and `functions.j` into the map globals. Include the functions from `artillery.j` first, then `functions.j`. Call `RJEHammerInit()` once during initialization after `InitBlizzard()`.
4. Place hero `HsgT` or add it to a development tavern. The five learnable abilities are `AsgQ`, `AsgW`, `AsgE`, `AsgD`, and `AsgR`. Field Repairs uses hidden armor ability `AsgP`, and Siege Mode uses buff `BsgQ`.
