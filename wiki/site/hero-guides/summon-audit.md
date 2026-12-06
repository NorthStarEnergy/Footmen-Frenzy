# Hero summon stats

Rank values below come from the three Hero Trigger Fixes builds. HP is shown as current / maximum where the trigger sets them separately. Weapon damage includes dice. Army upgrades and copied caster stats are described as formulas; no fixed number applies. This audit covers hero spells, summoned units and forms, excluding ordinary troop production, items, and neutral map events.
## Trigger overrides

| Summon | What the code sets |
|---|---|
| Drunken Templar’s brewers | 0.5 seconds after creation: maximum and current HP, armor, base weapon damage, gold bounty base, and rank-specific abilities. At rank 1 the trigger also writes primary weapon attack type and a 1.25 s cooldown to weapon slot 2. The primary weapon interval is 1.3 s. |
| Architect’s Recruit | Count and 60-second lifetime. HP, armor, damage, dice, weapon cooldown and bounty use the army tables. Melee research adds attack dice and armor research adds 2 armor per level. Applicable unit upgrades also affect HP or base damage. |
| Architect’s Raise Morale | The standard starts at full HP. The trigger sets HP, armor, four aura ranks and a 60-second lifetime. Each aura uses its own radius. |
| Dark Sorceress’s Death Ward | The trigger sets HP, gold bounty base, aura ranks and an 8.5-second life. A separate dummy casts the placement Thunder Clap. |
| Wheelchair Warlock’s duplicate | 75% of caster maximum HP rounded down; full HP and mana; caster maximum mana, armor and primary base damage; 6d2 primary damage dice; slot-2 attack cooldown copied from caster slot 2. Energy Ball and Charge match the ultimate rank. |
| Sea Giant’s Tentacles | After 0.5 seconds the trigger updates all of the caster’s tentacles of this type. HP, armor, base damage, weapon dice and Mass Entangling Roots rank are overwritten. |
| Blooddancer’s Soul Link (stored kit, outside normal starting pool) | After 0.5 seconds the caster drops to 10% life. The owner’s spirits receive new current and maximum HP, mana, armor, base damage, weapon dice and ability ranks. Rank 1 and rank 2 spirits start below full HP. |
| Dark Necromancer’s skeletons | After 0.5 seconds the trigger refreshes Death Pact within 800 of the caster. Each eligible skeleton uses its own stored rank, not a single rank applied to the entire group. |
| Tactician’s marines | After 0.5 seconds the trigger sets Throw Grenade on the owner’s summons that already have it. Ranks 1 and 2 marines lack the ability. |
| Dragon Tamer’s Deathwing | Breath of Fire follows the summon rank after 0.5 seconds. Converted Deathwing forms refresh Breath of Fire and Permanent Immolation after 3 seconds. |
| Priestess’s Owl Scouts | Purge is added and leveled 0.5 seconds after summoning. |
| Mad Wizard’s planted bomb | Maximum HP = 250 + 250 × rank; starts at full HP. Armor and the granted bomb ability match the rank. |
| Guard’s Prison | Four walls with 400 / 500 / 700 HP per wall, full on creation. Lifetime 6 / 6.5 / 7 seconds. |
| Healing Ward variants | The legacy spell IDs A0B6 and A0M2 summon ohwd, whose healing aura restores 1.5% per second at all ranks. The legacy scripts target other ward unit IDs. The current Witch Doctor spell Aw7h uses distinct rank-specific wards and retains its separate scaling. |
| Pandaren split and wolf forms | The summon spell selects rank-specific unit objects. Their object stats apply unless a separate trigger changes them. |
## Rank details by map

### 799X

Verified map 799X Ghoul Attack.w3x. SHA256 `c5e7839f911af5248897724682658154a3555142049ccf0306dd494361f592b0`.

#### Tentacles (A0E0)

- **Rank 1.** Summons 3 tentacles for 12 seconds. After 0.5 seconds all of your tentacles of this type have 1000/1000 HP, 7 armor, 50–58 attack damage. Mass Entangling Roots uses rank 1. Attack range 750, interval 1.2s. Also has Hardened Skin, Slow Poison and Spell Immunity.<br>Mana 200  •  Cooldown (s) 260  •  Cast range 500
- **Rank 2.** Summons 3 tentacles for 14 seconds. After 0.5 seconds all of your tentacles of this type have 1500/1500 HP, 12 armor, 75–80 attack damage. Mass Entangling Roots uses rank 2. Attack range 750, interval 1.2s. Also has Hardened Skin, Slow Poison and Spell Immunity.<br>Mana 225  •  Cooldown (s) 260  •  Cast range 500
- **Rank 3.** Summons 3 tentacles for 16 seconds. After 0.5 seconds all of your tentacles of this type have 2000/2000 HP, 15 armor, 81–91 attack damage. Mass Entangling Roots uses rank 3. Attack range 750, interval 1.2s. Also has Hardened Skin, Slow Poison and Spell Immunity.<br>Mana 250  •  Cooldown (s) 260  •  Cast range 500

#### Soul Link (A078)

- **Rank 1.** Summons a spirit for 90 seconds. After 0.5 seconds the caster is set to 10% life. All of your Soul Link spirits are set to 2250/2500 HP, 20 armor, 52–68 attack damage and 500 mana. Their granted combat abilities use rank 1. Mana 300  •  Cooldown (s) 220  •  Cast range 800
- **Rank 2.** Summons a spirit for 90 seconds. After 0.5 seconds the caster is set to 10% life. All of your Soul Link spirits are set to 3000/3500 HP, 25 armor, 68–95 attack damage and 600 mana. Their granted combat abilities use rank 2. Mana 350  •  Cooldown (s) 210  •  Cast range 800
- **Rank 3.** Summons a spirit for 90 seconds. After 0.5 seconds the caster is set to 10% life. All of your Soul Link spirits are set to 4000/4000 HP, 30 armor, 102–141 attack damage and 750 mana. Their granted combat abilities use rank 3. Mana 400  •  Cooldown (s) 200  •  Cast range 800

#### Raise Morale (A0HB)

- **Rank 1.** Plants a stationary standard for 60 seconds with 750 HP and 5 armor. Morale Aura gives +3 armor within 900. Its other auras grant +10% movement speed, +15% attack speed, +15% attack damage and +2 HP regeneration per second within 900.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 350
- **Rank 2.** Plants a stationary standard for 60 seconds with 1000 HP and 10 armor. Morale Aura gives +5 armor within 1000. Its other auras grant +15% movement speed, +25% attack speed, +25% attack damage and +3 HP regeneration per second within 1000.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 350
- **Rank 3.** Plants a stationary standard for 60 seconds with 1500 HP and 15 armor. Morale Aura gives +7 armor within 1200. Its other auras grant +20% movement speed, +35% attack speed, +35% attack damage and +4 HP regeneration per second within 1100.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 350

#### Recruit (A0AF)

- **Rank 1.** Recruits 2 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 70  •  Cooldown (s) 10  •  Cast range 800
- **Rank 2.** Recruits 3 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 60  •  Cooldown (s) 10  •  Cast range 800
- **Rank 3.** Recruits 3 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 50  •  Cooldown (s) 9  •  Cast range 800
- **Rank 4.** Recruits 3 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 40  •  Cooldown (s) 8  •  Cast range 800
- **Rank 5.** Recruits 4 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 30  •  Cooldown (s) 8  •  Cast range 800
- **Rank 6.** Recruits 4 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 20  •  Cooldown (s) 7  •  Cast range 800

#### Summon Skeleton Guards (A0C4)

- **Rank 1.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 700 HP, 1 armor<br>Attack 21–23 normal every 1.4s, range 140<br>Lifetime 60s<br>Movement 330<br>Abilities: Death Pact, Cleaving Attack, Bash<br>Mana 110  •  Cooldown (s) 31<br>After 0.5 seconds, Death Pact is set to rank 1 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 2.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 850 HP, 1 armor<br>Attack 26–28 normal every 1.5s, range 140<br>Lifetime 60s<br>Movement 340<br>Abilities: Death Pact, Cleaving Attack, Bash<br>Mana 110  •  Cooldown (s) 31<br>After 0.5 seconds, Death Pact is set to rank 2 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 3.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 1350 HP, 5 armor<br>Attack 36–38 normal every 1.4s, range 140<br>Lifetime 60s<br>Movement 370<br>Abilities: Plate Armor, Death Pact, Cleaving Attack, Bash<br>Mana 120  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 3 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 4.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 1650 HP, 6 armor<br>Attack 47–57 normal every 1.4s, range 140<br>Lifetime 60s<br>Movement 370<br>Abilities: Plate Armor, Death Pact, Cleaving Attack, Bash<br>Mana 130  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 4 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 5.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 2150 HP, 6 armor<br>Attack 54–64 normal every 1.3s, range 140<br>Lifetime 60s<br>Movement 370<br>Abilities: Plate Armor, Death Pact, Frost Attack, Lion Skin, Cleaving Attack, Bash<br>Mana 140  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 5 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 6.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 3250 HP, 12 armor<br>Attack 92–102 chaos every 1.2s, range 150<br>Lifetime 60s<br>Movement 375<br>Abilities: Plate Armor, Death Pact, Lion Skin, Spell Immunity, Cleaving Attack, Resistant Skin, Bash<br>Mana 150  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 6 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.

#### Summon Skeleton Archers (A0C5)

- **Rank 1.** Summons reinforcements.<br>Skeleton Archer<br>Each: 425 HP, 0 armor<br>Attack 15–17 magic every 1.4s, range 600<br>Lifetime 65s<br>Movement 300<br>Abilities: Death Pact, Feedback<br>Mana 100  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 1 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 2.** Summons reinforcements.<br>Skeleton Archer  ×2<br>Each: 500 HP, 0 armor<br>Attack 22–26 pierce every 1.5s, range 600<br>Lifetime 40s<br>Movement 300<br>Abilities: Orb of Annihilation, Death Pact<br>Mana 100  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 2 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 3.** Summons reinforcements.<br>Skeleton Archer  ×2<br>Each: 650 HP, 2 armor<br>Attack 36–42 pierce every 1.4s, range 700<br>Lifetime 45s<br>Movement 310<br>Abilities: Devour Magic (skeletons), Death Pact, Orb of Annihilation<br>Mana 100  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 3 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 4.** Summons reinforcements.<br>Skeleton Archer  ×2<br>Each: 700 HP, 2 armor<br>Attack 45–51 pierce every 1.4s, range 750<br>Lifetime 45s<br>Movement 320<br>Abilities: Devour Magic (skeletons), Death Pact, Orb of Annihilation<br>Mana 100  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 4 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 5.** Summons reinforcements.<br>Skeleton Archer  ×2<br>Each: 850 HP, 3 armor<br>Attack 54–62 pierce every 1.4s, range 775<br>Lifetime 45s<br>Movement 340<br>Abilities: Devour Magic (skeletons), Death Pact, Orb of Annihilation<br>Mana 125  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 5 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 6.** Summons reinforcements.<br>Skeleton Archer  ×2<br>Each: 900 HP, 4 armor<br>Attack 70–78 pierce every 1.4s, range 800<br>Lifetime 45s<br>Movement 350<br>Abilities: Devour Magic (skeletons), Death Pact, Orb of Annihilation, Spell Immunity<br>Mana 155  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 6 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.

#### Duplicate (A0AM)

- **Rank 1.** Creates a duplicate for 20 seconds with 75% of the caster&#x27;s maximum HP (rounded down), the same maximum mana and armor, and full starting HP and mana. Its attack deals the caster&#x27;s base weapon damage plus 6–12 (6d2). Energy Ball and Charge use rank 1.<br>Mana 200  •  Cooldown (s) 240  •  Cast range 800<br>The trigger copies the caster&#x27;s second weapon cooldown to the duplicate&#x27;s second weapon slot.
- **Rank 2.** Creates a duplicate for 25 seconds with 75% of the caster&#x27;s maximum HP (rounded down), the same maximum mana and armor, and full starting HP and mana. Its attack deals the caster&#x27;s base weapon damage plus 6–12 (6d2). Energy Ball and Charge use rank 2.<br>Mana 200  •  Cooldown (s) 220  •  Cast range 800<br>The trigger copies the caster&#x27;s second weapon cooldown to the duplicate&#x27;s second weapon slot.
- **Rank 3.** Creates a duplicate for 25 seconds with 75% of the caster&#x27;s maximum HP (rounded down), the same maximum mana and armor, and full starting HP and mana. Its attack deals the caster&#x27;s base weapon damage plus 6–12 (6d2). Energy Ball and Charge use rank 3.<br>Mana 200  •  Cooldown (s) 200  •  Cast range 800<br>The trigger copies the caster&#x27;s second weapon cooldown to the duplicate&#x27;s second weapon slot.

#### Summon Brewers (A0F2)

- **Rank 1.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 800 HP, 3 armor and 16–19 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 20.<br>Abilities: Cleaving Attack.<br>Mana 75  •  Cooldown (s) 30
- **Rank 2.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 1100 HP, 5 armor and 29–32 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 25.<br>Abilities: Cleaving Attack.<br>Mana 75  •  Cooldown (s) 30
- **Rank 3.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 1700 HP, 6 armor and 45–48 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 30.<br>Abilities: Cleaving Attack, Permanent Immolation, Plate Armor.<br>Mana 75  •  Cooldown (s) 30
- **Rank 4.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 2250 HP, 9 armor and 56–59 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 40.<br>Abilities: Cleaving Attack, Permanent Immolation, Taunt, Plate Armor.<br>Mana 75  •  Cooldown (s) 30
- **Rank 5.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 2850 HP, 10 armor and 73–76 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 50.<br>Abilities: Cleaving Attack, Permanent Immolation, Taunt, Plate Armor.<br>Mana 90  •  Cooldown (s) 30
- **Rank 6.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 3250 HP, 13 armor and 106–109 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 60.<br>Abilities: Cleaving Attack, Permanent Immolation, Taunt, Spell Immunity, Plate Armor.<br>Mana 100  •  Cooldown (s) 30

#### Death Ward (A0FD)

- **Rank 1.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 50 HP. Base gold bounty 5.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 550<br>On placement, Thunder Clap deals 5 damage within 450. The ward&#x27;s slow aura reduces movement by 5% and attack speed by 5% within 450.
- **Rank 2.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 100 HP. Base gold bounty 8.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 550<br>On placement, Thunder Clap deals 10 damage within 475. The ward&#x27;s slow aura reduces movement by 10% and attack speed by 10% within 475.
- **Rank 3.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 125 HP. Base gold bounty 12.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 600<br>On placement, Thunder Clap deals 30 damage within 500. The ward&#x27;s slow aura reduces movement by 15% and attack speed by 15% within 500.
- **Rank 4.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 175 HP. Base gold bounty 15.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 650<br>On placement, Thunder Clap deals 40 damage within 525. The ward&#x27;s slow aura reduces movement by 20% and attack speed by 17% within 525.
- **Rank 5.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 200 HP. Base gold bounty 17.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 675<br>On placement, Thunder Clap deals 60 damage within 550. The ward&#x27;s slow aura reduces movement by 25% and attack speed by 20% within 550.
- **Rank 6.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 250 HP. Base gold bounty 20.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 700<br>On placement, Thunder Clap deals 75 damage within 600. The ward&#x27;s slow aura reduces movement by 30% and attack speed by 30% within 600.

#### Reinforcements (A08K)

- **Rank 1.** Summons reinforcements.<br>Marine  ×2<br>Each: 500 HP, 1 armor<br>Attack 23–31 pierce every 1.3s, range 600<br>Lifetime 35s<br>Movement 320<br>Mana 90  •  Cooldown (s) 25<br>These marines have no Throw Grenade ability. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 1.
- **Rank 2.** Summons reinforcements.<br>Marine  ×2<br>Each: 550 HP, 1 armor<br>Attack 39–47 pierce every 1.2s, range 650<br>Lifetime 45s<br>Movement 320<br>Mana 90  •  Cooldown (s) 25<br>These marines have no Throw Grenade ability. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 2.
- **Rank 3.** Summons reinforcements.<br>Marine  ×2<br>Each: 800 HP, 2 armor<br>Attack 50–58 pierce every 1.2s, range 700<br>Lifetime 50s<br>Movement 320<br>Abilities: Throw Grenade, Berserk<br>Mana 95  •  Cooldown (s) 25<br>These marines have rank 3 Throw Grenade. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 3.
- **Rank 4.** Summons reinforcements.<br>Marine  ×2<br>Each: 950 HP, 3 armor<br>Attack 41–49 chaos every 1.3s, range 750<br>Lifetime 50s<br>Movement 320<br>Abilities: Throw Grenade, Berserk<br>Mana 100  •  Cooldown (s) 25<br>These marines have rank 4 Throw Grenade. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 4.
- **Rank 5.** Summons reinforcements.<br>Marine  ×2<br>Each: 1100 HP, 4 armor<br>Attack 49–57 chaos every 1.3s, range 800<br>Lifetime 50s<br>Movement 330<br>Abilities: Throw Grenade, Berserk<br>Mana 110  •  Cooldown (s) 25<br>These marines have rank 5 Throw Grenade. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 5.
- **Rank 6.** Summons reinforcements.<br>Marine  ×2<br>Each: 1300 HP, 5 armor<br>Attack 62–70 chaos every 1.2s, range 850<br>Lifetime 50s<br>Movement 330<br>Abilities: Throw Grenade, Berserk<br>Mana 125  •  Cooldown (s) 25<br>These marines have rank 6 Throw Grenade. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 6.

#### Healing Ward (A0B6)

- **Rank 1.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 500
- **Rank 2.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 500
- **Rank 3.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 550
- **Rank 4.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 600
- **Rank 5.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 650
- **Rank 6.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 700

#### Healing Ward (A0M2)

- **Rank 1.** Places a stationary ward with 50 HP and 0 armor for 15 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 11  •  Cast range 500
- **Rank 2.** Places a stationary ward with 50 HP and 0 armor for 17 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 10  •  Cast range 500
- **Rank 3.** Places a stationary ward with 50 HP and 0 armor for 20 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 9  •  Cast range 550
- **Rank 4.** Places a stationary ward with 50 HP and 0 armor for 25 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 8  •  Cast range 600
- **Rank 5.** Places a stationary ward with 50 HP and 0 armor for 30 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 7  •  Cast range 650
- **Rank 6.** Places a stationary ward with 50 HP and 0 armor for 35 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 7  •  Cast range 700

#### Summon Deathwing (A0AY)

- **Rank 1.** Summons Deathwing. After 0.5 seconds its Breath of Fire is set to rank 1 (125 initial damage).<br>Deathwing<br>Each: 1250 HP, 4 armor<br>Attack 57–69 normal every 1.5s, range 600<br>Lifetime 100s<br>Movement 300<br>Abilities: Burning Oil, Breath of Fire, Spell Immunity, Change State<br>Mana 200  •  Cooldown (s) 180<br>After changing form, the owner&#x27;s converted Deathwings have Breath of Fire and Permanent Immolation set to the owner&#x27;s current Deathwing summon rank after 3 seconds.
- **Rank 2.** Summons Deathwing. After 0.5 seconds its Breath of Fire is set to rank 2 (150 initial damage).<br>Greater Deathwing<br>Each: 2250 HP, 8 armor<br>Attack 82–96 normal every 1.4s, range 700<br>Lifetime 100s<br>Movement 340<br>Abilities: Burning Oil, Breath of Fire, Spell Immunity, Change State<br>Mana 225  •  Cooldown (s) 165<br>After changing form, the owner&#x27;s converted Deathwings have Breath of Fire and Permanent Immolation set to the owner&#x27;s current Deathwing summon rank after 3 seconds.
- **Rank 3.** Summons Deathwing. After 0.5 seconds its Breath of Fire is set to rank 3 (200 initial damage).<br>Elder Deathwing<br>Each: 3250 HP, 10 armor<br>Attack 106–112 normal every 1.4s, range 800<br>Lifetime 100s<br>Movement 350<br>Abilities: Burning Oil, Breath of Fire, Spell Immunity, Change State<br>Mana 250  •  Cooldown (s) 155<br>After changing form, the owner&#x27;s converted Deathwings have Breath of Fire and Permanent Immolation set to the owner&#x27;s current Deathwing summon rank after 3 seconds.

#### "Storm, Earth, And Fire" (ANef)

- **Rank 1.** Splits into 3 Storm warriors for 50 seconds. The hero returns if a form survives. Each form has 1250 HP, 8 armor and 52–58 normal attack damage. Attack range 600, interval 1.1s. Abilities: Spell Immunity, Resistant Skin, Feedback, Sphere. Devour Magic range 1000.<br>Mana 200  •  Cooldown (s) 260
- **Rank 2.** Splits into 3 Earth warriors for 50 seconds. The hero returns if a form survives. Each form has 2500 HP, 13 armor and 67–73 hero attack damage. Attack range 250, interval 1.2s. Abilities: Devour Magic, Taunt, Spell Immunity, Permanent Immolation, Pulverize,Pulverize, Resistant Skin. Devour Magic range 900.<br>Mana 200  •  Cooldown (s) 260
- **Rank 3.** Splits into 3 Fire warriors for 50 seconds. The hero returns if a form survives. Each form has 3000 HP, 18 armor and 98–110 hero attack damage. Attack range 300, interval 1.1s. Abilities: Taunt, Devour Magic, Pulverize,Pulverize, Cleaving Attack, Resistant Skin, Permanent Immolation, Spell Immunity. Devour Magic range 900.<br>Mana 200  •  Cooldown (s) 260

#### Terror Wolf (A03F)

- **Rank 1.** Takes wolf form for 60 seconds. The hero returns if a form survives. Each form has 3000 HP, 15 armor and 98–113 chaos attack damage. Attack range 150, interval 1s. Abilities: Blink, Critical Strike, Feedback, Permanent Immolation, Spell Immunity.<br>Cooldown (s) 220
- **Rank 2.** Takes wolf form for 60 seconds. The hero returns if a form survives. Each form has 4000 HP, 20 armor and 131–132 chaos attack damage. Attack range 150, interval 0.9s. Abilities: Blink, Critical Strike, Spell Immunity, Permanent Invisibility.<br>Cooldown (s) 250
- **Rank 3.** Takes wolf form for 60 seconds. The hero returns if a form survives. Each form has 5000 HP, 25 armor and 177–183 chaos attack damage. Attack range 150, interval 0.8s. Abilities: Blink, Spell Immunity, Critical Strike, Cleaving Attack, Permanent Invisibility.<br>Cooldown (s) 280

#### Ancestral Spirit (A0W2)

- **Rank 1.** Takes wolf form for 45 seconds. The hero returns if a form survives. Each form has 2750 HP, 14 armor and 62–70 chaos attack damage. Attack range 150, interval 1s. Abilities: Evasion, Vampiric Aura, Pounce (75 damage, 225 radius), Critical Strike, Spell Immunity, Permanent Immolation.<br>Mana 200  •  Cooldown (s) 290<br><strong>Wolf form · Pounce</strong><br>Leap to the target area. On landing, deal 75 damage to enemies within 225 range and knock them into the air for 1 second.<br>Mana 110  •  Cooldown (s) 10  •  Cast range 450
- **Rank 2.** Takes wolf form for 50 seconds. The hero returns if a form survives. Each form has 3750 HP, 16 armor and 87–95 chaos attack damage. Attack range 150, interval 1s. Abilities: Evasion, Vampiric Aura, Pounce (100 damage, 225 radius), Critical Strike, Spell Immunity, Permanent Immolation.<br>Mana 225  •  Cooldown (s) 290<br><strong>Wolf form · Pounce</strong><br>Leap to the target area. On landing, deal 100 damage to enemies within 225 range and knock them into the air for 1 second.<br>Mana 150  •  Cooldown (s) 9  •  Cast range 650
- **Rank 3.** Takes wolf form for 60 seconds. The hero returns if a form survives. Each form has 4750 HP, 18 armor and 138–159 chaos attack damage. Attack range 175, interval 0.9s. Abilities: Evasion, Vampiric Aura, Pounce (175 damage, 225 radius), Critical Strike, Spell Immunity, Permanent Immolation.<br>Mana 250  •  Cooldown (s) 290<br><strong>Wolf form · Pounce</strong><br>Leap to the target area. On landing, deal 175 damage to enemies within 225 range and knock them into the air for 1 second.<br>Mana 175  •  Cooldown (s) 8  •  Cast range 800

#### Healing Ward (Aw7h)

- **Rank 1.** Places a ward that heals nearby friendly and neutral organic units for 1% of their maximum HP per second within 500 range.<br>Lasts 15 seconds.<br>Mana 75   Cooldown 11s   Cast range 500<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 15s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 11  •  Cast range 500
- **Rank 2.** Places a ward that heals nearby friendly and neutral organic units for 1.5% of their maximum HP per second within 500 range.<br>Lasts 17 seconds.<br>Mana 75   Cooldown 10s   Cast range 500<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 17s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 10  •  Cast range 500
- **Rank 3.** Places a ward that heals nearby friendly and neutral organic units for 3% of their maximum HP per second within 500 range.<br>Lasts 20 seconds.<br>Mana 75   Cooldown 9s   Cast range 550<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 20s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 9  •  Cast range 550
- **Rank 4.** Places a ward that heals nearby friendly and neutral organic units for 3.8% of their maximum HP per second within 500 range.<br>Lasts 25 seconds.<br>Mana 75   Cooldown 8s   Cast range 600<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 25s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 8  •  Cast range 600
- **Rank 5.** Places a ward that heals nearby friendly and neutral organic units for 4.5% of their maximum HP per second within 500 range.<br>Lasts 30 seconds.<br>Mana 75   Cooldown 7s   Cast range 650<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 30s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 7  •  Cast range 650
- **Rank 6.** Places a ward that heals nearby friendly and neutral organic units for 5% of their maximum HP per second within 500 range.<br>Lasts 35 seconds.<br>Mana 75   Cooldown 7s   Cast range 700<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 35s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 7  •  Cast range 700

#### Serpent Ward (Aw7z)

- **Rank 1.** Summons 2 stationary, spell-immune Serpent Wards. Each deals 26-28 piercing damage per attack.<br>Lasts 20 seconds.<br>Mana 75   Cooldown 11s   Cast range 500<br>Serpent Ward  ×2<br>Each: 75 HP, 0 armor<br>Attack 26–28 pierce every 1.5s, range 600<br>Lifetime 20s<br>Abilities: Spell Immunity<br>Mana 75  •  Cooldown (s) 11  •  Cast range 500
- **Rank 2.** Summons 3 stationary, spell-immune Serpent Wards. Each deals 26-28 piercing damage per attack.<br>Lasts 22.5 seconds.<br>Mana 75   Cooldown 10s   Cast range 525<br>Serpent Ward  ×3<br>Each: 75 HP, 0 armor<br>Attack 26–28 pierce every 1.5s, range 600<br>Lifetime 22.5s<br>Abilities: Spell Immunity<br>Mana 75  •  Cooldown (s) 10  •  Cast range 525
- **Rank 3.** Summons 2 stationary, spell-immune Serpent Wards. Each deals 51-56 piercing damage per attack. Attacks apply Slow Poison.<br>Lasts 25 seconds.<br>Mana 75   Cooldown 9s   Cast range 550<br>Serpent Ward  ×2<br>Each: 150 HP, 1 armor<br>Attack 51–56 pierce every 1.3s, range 725<br>Lifetime 25s<br>Abilities: Slow Poison, Spell Immunity<br>Mana 75  •  Cooldown (s) 9  •  Cast range 550
- **Rank 4.** Summons 3 stationary, spell-immune Serpent Wards. Each deals 61-65 piercing damage per attack. Attacks apply Slow Poison.<br>Lasts 25 seconds.<br>Mana 75   Cooldown 8s   Cast range 575<br>Serpent Ward  ×3<br>Each: 175 HP, 2 armor<br>Attack 61–65 pierce every 1.3s, range 750<br>Lifetime 25s<br>Abilities: Slow Poison, Spell Immunity<br>Mana 75  •  Cooldown (s) 8  •  Cast range 575
- **Rank 5.** Summons 3 stationary, spell-immune Serpent Wards. Each deals 71-76 piercing damage per attack. Attacks apply Slow Poison.<br>Lasts 25 seconds.<br>Mana 75   Cooldown 7s   Cast range 600<br>Serpent Ward  ×3<br>Each: 225 HP, 2 armor<br>Attack 71–76 pierce every 1.3s, range 800<br>Lifetime 25s<br>Abilities: Slow Poison, Spell Immunity<br>Mana 75  •  Cooldown (s) 7  •  Cast range 600
- **Rank 6.** Summons 4 stationary, spell-immune Serpent Wards. Each deals 71-76 piercing damage per attack. Attacks apply Slow Poison.<br>Lasts 30 seconds.<br>Mana 75   Cooldown 6s   Cast range 650<br>Serpent Ward  ×4<br>Each: 225 HP, 2 armor<br>Attack 71–76 pierce every 1.3s, range 800<br>Lifetime 30s<br>Abilities: Slow Poison, Spell Immunity<br>Mana 75  •  Cooldown (s) 6  •  Cast range 650

#### Sentry Ward (Aw7x)

- **Rank 1.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 10 seconds.<br>Mana 75   Cooldown 30s   Cast range 400<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 10s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 75  •  Cooldown (s) 30  •  Cast range 400
- **Rank 2.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 12 seconds.<br>Mana 75   Cooldown 25s   Cast range 400<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 12s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 75  •  Cooldown (s) 25  •  Cast range 400
- **Rank 3.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 15 seconds.<br>Mana 60   Cooldown 20s   Cast range 500<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 15s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 60  •  Cooldown (s) 20  •  Cast range 500
- **Rank 4.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 20 seconds.<br>Mana 60   Cooldown 18s   Cast range 600<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 20s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 60  •  Cooldown (s) 18  •  Cast range 600
- **Rank 5.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 25 seconds.<br>Mana 50   Cooldown 15s   Cast range 650<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 25s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 50  •  Cooldown (s) 15  •  Cast range 650
- **Rank 6.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 30 seconds.<br>Mana 45   Cooldown 10s   Cast range 700<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 30s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 45  •  Cooldown (s) 10  •  Cast range 700

#### Prison Cell (A0GL)

- **Rank 1.** Creates four prison walls with 400 HP each for 6 seconds. Terrain and buildings can leave gaps. Trapped units in Death and Decay lose 4% of maximum life per second.<br>Mana 150  •  Cooldown (s) 300  •  Cast range 700
- **Rank 2.** Creates four prison walls with 500 HP each for 6.5 seconds. Terrain and buildings can leave gaps. Trapped units in Death and Decay lose 5% of maximum life per second.<br>Mana 150  •  Cooldown (s) 300  •  Cast range 700
- **Rank 3.** Creates four prison walls with 700 HP each for 7 seconds. Terrain and buildings can leave gaps. Trapped units in Death and Decay lose 6% of maximum life per second.<br>Mana 150  •  Cooldown (s) 300  •  Cast range 700

#### Mystical Bomb (A04C)

- **Rank 1.** Create an invisible bomb that can be detonated at a later point dealing damage and stunning enemy units around it.<br>Level 1 - AoE: 350 | DMG: 250 | Stun: 1s (0.5s)<br>Maximum of 2 bombs placed at once.<br>Mana 150  •  Cooldown (s) 160<br>The planted bomb has 500 HP and 1 armor.
- **Rank 2.** Create an invisible bomb that can be detonated at a later point dealing damage and stunning enemy units around it.<br>Level 2 - AoE: 375 | DMG: 300 | Stun: 1.5 (1s)<br>Maximum of 2 bombs placed at once.<br>Mana 175  •  Cooldown (s) 150<br>The planted bomb has 750 HP and 2 armor.
- **Rank 3.** Create an invisible bomb that can be detonated at a later point dealing damage and stunning enemy units around it.<br>Level 3 - AoE: 400 | DMG: 500 | Stun: 2 (1.5s)<br>Maximum of 2 bombs placed at once.<br>Mana 200  •  Cooldown (s) 140<br>The planted bomb has 1000 HP and 3 armor.

#### Scout (AEst)

- **Rank 1.** Summons 2 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×2<br>Each: 500 HP, 0 armor<br>Lifetime 33s<br>Movement 400<br>Abilities: Mana Burn, True Sight<br>Mana 100  •  Cooldown (s) 20<br>After 0.5 seconds the owl gains rank 1 Purge.
- **Rank 2.** Summons 2 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×2<br>Each: 300 HP, 0 armor<br>Attack 28–37 pierce every 1.2s, range 450<br>Lifetime 33s<br>Movement 340<br>Abilities: Mana Burn, True Sight<br>Mana 100  •  Cooldown (s) 20<br>After 0.5 seconds the owl gains rank 2 Purge.
- **Rank 3.** Summons 3 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×3<br>Each: 575 HP, 0 armor<br>Attack 42–51 pierce every 1.2s, range 550<br>Lifetime 33s<br>Movement 500<br>Abilities: Mana Burn, True Sight<br>Mana 125  •  Cooldown (s) 20<br>After 0.5 seconds the owl gains rank 3 Purge.
- **Rank 4.** Summons 3 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×3<br>Each: 600 HP, 0 armor<br>Attack 45–54 pierce every 1.2s, range 600<br>Lifetime 33s<br>Movement 500<br>Abilities: Mana Burn, True Sight<br>Mana 125  •  Cooldown (s) 20<br>After 0.5 seconds the owl gains rank 4 Purge.
- **Rank 5.** Summons 3 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×3<br>Each: 675 HP, 0 armor<br>Attack 58–67 pierce every 1.2s, range 650<br>Lifetime 33s<br>Movement 500<br>Abilities: Mana Burn, True Sight<br>Mana 125  •  Cooldown (s) 18<br>After 0.5 seconds the owl gains rank 5 Purge.
- **Rank 6.** Summons 3 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×3<br>Each: 775 HP, 1 armor<br>Attack 68–77 pierce every 1.2s, range 700<br>Lifetime 33s<br>Movement 500<br>Abilities: Mana Burn, True Sight<br>Mana 125  •  Cooldown (s) 18<br>After 0.5 seconds the owl gains rank 6 Purge.

#### Summon Elemental Dragons (A09D)

- **Rank 1.** Summon one fire dragon and one frost dragon for 40s.<br>Red Dragon Whelp  •  340 HP, 1 armor, no basic attack. Inner Fire.<br>Blue Dragon Whelp  •  340 HP, 1 armor, no basic attack. Frost Armor.<br>Mana 100  •  Cooldown (s) 35
- **Rank 2.** Summon one fire dragon and one frost dragon for 40s.<br>Red Dragon Whelp  •  500 HP, 1 armor, 26–27 pierce damage every 1.2s at range 400. Incinerate, Inner Fire.<br>Blue Dragon Whelp  •  500 HP, 1 armor, 23–24 pierce damage every 1.1s at range 400. Frost Armor, Frost Breath.<br>Mana 100  •  Cooldown (s) 35
- **Rank 3.** Summon one fire dragon and one frost dragon for 40s.<br>Red Drake  •  750 HP, 2 armor, 37–43 normal damage every 1.1s at range 600. Incinerate, Spell Resistance, Inner Fire.<br>Blue Drake  •  750 HP, 2 armor, 43–51 normal damage every 1.1s at range 600. Spell Resistance, Frost Armor, Frost Breath.<br>Mana 100  •  Cooldown (s) 35
- **Rank 4.** Summon one fire dragon and one frost dragon for 40s.<br>Red Drake  •  900 HP, 3 armor, 44–50 normal damage every 1.1s at range 650. Spell Resistance, Inner Fire, Incinerate.<br>Blue Drake  •  950 HP, 3 armor, 38–44 normal damage every 1.1s at range 650. Frost Breath, Spell Resistance, Frost Armor.<br>Mana 125  •  Cooldown (s) 35
- **Rank 5.** Summon one fire dragon and one frost dragon for 40s.<br>Red Dragon  •  1200 HP, 3 armor, 49–55 chaos damage every 1.2s at range 700. Incinerate, Spell Resistance, Inner Fire.<br>Blue Dragon  •  1200 HP, 5 armor, 52–58 chaos damage every 1.1s at range 700. Frost Breath, Spell Resistance, Frost Armor.<br>Mana 125  •  Cooldown (s) 35
- **Rank 6.** Summon one fire dragon and one frost dragon for 40s.<br>Red Dragon  •  1300 HP, 4 armor, 78–90 chaos damage every 1.1s at range 750. Spell Immunity, Inner Fire, Incinerate.<br>Blue Dragon  •  1300 HP, 6 armor, 73–85 chaos damage every 1.1s at range 750. Spell Immunity, Frost Armor, Frost Breath.<br>Mana 150  •  Cooldown (s) 35

#### Spiderling Swarm (A0NF)

- **Rank 1.** Web enemies within 200 for 4s (2.5s on heroes). Summon 5 spiderlings for 9s.<br>Spiderling  •  800 HP, 5 armor, 35–41 normal damage every 1s at range 150. Cleaving Attack, Spell Immunity, Evasion, Slow Poison.<br>Mana 150  •  Cooldown (s) 220  •  Cast range 750
- **Rank 2.** Web enemies within 225 for 5s (3s on heroes). Summon 6 spiderlings for 11s.<br>Spiderling  •  900 HP, 7 armor, 42–54 normal damage every 1s at range 150. Cleaving Attack, Spell Immunity, Evasion, Slow Poison.<br>Mana 175  •  Cooldown (s) 210  •  Cast range 800
- **Rank 3.** Web enemies within 250 for 6s (4s on heroes). Summon 7 spiderlings for 14s.<br>Spiderling  •  1000 HP, 15 armor, 44–56 normal damage every 1.1s at range 150. Cleaving Attack, Spell Immunity, Evasion, Slow Poison.<br>Mana 200  •  Cooldown (s) 200  •  Cast range 850

#### Doom (ANdo)

- **Rank 1.** Doom an eligible non-hero enemy. It cannot cast spells and takes 75 damage per second. Doom cannot be dispelled. Its death summons 2 demons for 65s.<br>Doom Guard  •  2750 HP, 11 armor, 47–61 chaos damage every 1.2s at range 400. Spiked Carapace, Death Coil, War Stomp, Resistant Skin, Cleaving Attack.<br>Mana 150  •  Cooldown (s) 220  •  Cast range 700
- **Rank 2.** Doom an eligible non-hero enemy. It cannot cast spells and takes 75 damage per second. Doom cannot be dispelled. Its death summons 2 demons for 65s.<br>Doom King  •  3700 HP, 17 armor, 76–83 chaos damage every 1.15s at range 500. War Stomp, Resistant Skin, Cleaving Attack, Death Coil, Spiked Carapace.<br>Mana 150  •  Cooldown (s) 220  •  Cast range 750
- **Rank 3.** Doom an eligible non-hero enemy. It cannot cast spells and takes 75 damage per second. Doom cannot be dispelled. Its death summons 2 demons for 65s.<br>Doom Lord  •  4200 HP, 20 armor, 121–128 chaos damage every 1.15s at range 600. War Stomp, Resistant Skin, Death Coil, Spiked Carapace, Cleaving Attack.<br>Mana 150  •  Cooldown (s) 220  •  Cast range 800

#### Summon Lava Spawn (ANlm)

- **Rank 1.** Summon 1 Lava Spawn for 60s. A spawn can split after 17 attacks. Generation limit 2.<br>Lava Spawn  •  700 HP, 2 armor, 13–34 magic damage every 1.4s at range 300.<br>Mana 100  •  Cooldown (s) 25
- **Rank 2.** Summon 2 Lava Spawn for 60s. A spawn can split after 17 attacks. Generation limit 3.<br>Lava Spawn  •  750 HP, 2 armor, 20–43 pierce damage every 1.4s at range 500.<br>Mana 100  •  Cooldown (s) 25
- **Rank 3.** Summon 2 Lava Spawn for 60s. A spawn can split after 17 attacks. Generation limit 3.<br>Lava Spawn  •  900 HP, 3 armor, 46–52 pierce damage every 1.2s at range 675.<br>Mana 100  •  Cooldown (s) 25
- **Rank 4.** Summon 2 Lava Spawn for 60s. A spawn can split after 18 attacks. Generation limit 3.<br>Lava Spawn  •  1200 HP, 3 armor, 63–69 pierce damage every 1.2s at range 725. Incinerate.<br>Mana 100  •  Cooldown (s) 35
- **Rank 5.** Summon 3 Lava Spawn for 55s. A spawn can split after 18 attacks. Generation limit 3.<br>Lava Spawn  •  1200 HP, 3 armor, 63–69 pierce damage every 1.2s at range 725. Incinerate.<br>Mana 100  •  Cooldown (s) 35
- **Rank 6.** Summon 2 Lava Spawn for 55s. A spawn can split after 18 attacks. Generation limit 3.<br>Lava Spawn  •  1250 HP, 4 armor, 68–77 normal damage every 1.2s at range 750. Spell Immunity, Incinerate.<br>Mana 150  •  Cooldown (s) 35

#### Inferno (AUin)

- **Rank 1.** Summon a fiery Infernal for 160s. The impact deals 75 damage within 275. Stuns units for 2s and heroes for 1.5s.<br>Infernal  •  2500 HP, 15 armor, 49–60 chaos damage every 1.2s at range 100. Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 175  •  Cooldown (s) 180  •  Cast range 900
- **Rank 2.** Summon a fiery Infernal for 160s. The impact deals 150 damage within 325. Stuns units for 2.5s and heroes for 2s.<br>Infernal  •  3250 HP, 7 armor, 76–87 chaos damage every 1.2s at range 130. Cleaving Attack, Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 185  •  Cooldown (s) 180  •  Cast range 900
- **Rank 3.** Summon a fiery Infernal for 160s. The impact deals 175 damage within 375. Stuns units for 3s and heroes for 2.5s.<br>Infernal  •  4000 HP, 12 armor, 101–112 chaos damage every 1.2s at range 130. Cleaving Attack, Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 200  •  Cooldown (s) 180  •  Cast range 900

#### Inferno (A0HT)

- **Rank 1.** Summon a fiery Infernal for 180s. The impact deals 50 damage within 250. Stuns units for 2s and heroes for 1.5s.<br>Infernal  •  2500 HP, 15 armor, 49–60 chaos damage every 1.2s at range 100. Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 175  •  Cooldown (s) 200  •  Cast range 900
- **Rank 2.** Summon a fiery Infernal for 160s. The impact deals 100 damage within 300. Stuns units for 2s and heroes for 1.75s.<br>Infernal  •  3250 HP, 7 armor, 76–87 chaos damage every 1.2s at range 130. Cleaving Attack, Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 200  •  Cooldown (s) 200  •  Cast range 900
- **Rank 3.** Summon a fiery Infernal for 160s. The impact deals 150 damage within 350. Stuns units for 2s and heroes for 2s.<br>Infernal  •  4000 HP, 12 armor, 101–112 chaos damage every 1.2s at range 130. Cleaving Attack, Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 250  •  Cooldown (s) 200  •  Cast range 900

#### Summon Mauroder (A0DK)

- **Rank 1.** Summon a Marauder for 60s. The impact deals 75 damage within 225. Stuns units for 1.5s and heroes for 1.5s.<br>Mauroder  •  1100 HP, 0 armor, 47–53 normal damage every 1.1s at range 650. Spell Immunity.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 900
- **Rank 2.** Summon a Marauder for 80s. The impact deals 150 damage within 275. Stuns units for 2s and heroes for 2s.<br>Mauroder  •  1500 HP, 5 armor, 56–57 normal damage every 1.1s at range 750. Spell Immunity.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 900
- **Rank 3.** Summon a Marauder for 90s. The impact deals 200 damage within 300. Stuns units for 2.5s and heroes for 2.5s.<br>Mauroder  •  2500 HP, 10 armor, 77–81 normal damage every 1.1s at range 800. Spell Immunity.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 900

#### Pocket Factory (ANs1)

- **Rank 1.** Create a factory for 40s. It produces a Clockwerk Goblin every 3.5s. Each lasts 15s and explodes for 75 damage on death.<br>Pocket Factory  •  300 HP, 0 armor, no basic attack.<br>Clockwerk Goblin  •  50 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 125  •  Cooldown (s) 35  •  Cast range 500
- **Rank 2.** Create a factory for 41s. It produces a Clockwerk Goblin every 3.5s. Each lasts 15s and explodes for 75 damage on death.<br>Pocket Factory  •  400 HP, 2 armor, no basic attack.<br>Clockwerk Goblin  •  50 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 125  •  Cooldown (s) 35  •  Cast range 515
- **Rank 3.** Create a factory for 42s. It produces a Clockwerk Goblin every 3.2s. Each lasts 15s and explodes for 130 damage on death.<br>Pocket Factory  •  450 HP, 0 armor, no basic attack.<br>Clockwerk Goblin  •  75 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 125  •  Cooldown (s) 35  •  Cast range 530
- **Rank 4.** Create a factory for 43s. It produces a Clockwerk Goblin every 3s. Each lasts 15s and explodes for 130 damage on death.<br>Pocket Factory  •  750 HP, 0 armor, no basic attack.<br>Clockwerk Goblin  •  75 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 135  •  Cooldown (s) 35  •  Cast range 545
- **Rank 5.** Create a factory for 44s. It produces a Clockwerk Goblin every 2.75s. Each lasts 16s and explodes for 170 damage on death.<br>Pocket Factory  •  900 HP, 0 armor, no basic attack.<br>Clockwerk Goblin  •  75 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 145  •  Cooldown (s) 35  •  Cast range 560
- **Rank 6.** Create a factory for 50s. It produces a Clockwerk Goblin every 2.5s. Each lasts 17s and explodes for 170 damage on death.<br>Pocket Factory  •  900 HP, 0 armor, no basic attack.<br>Clockwerk Goblin  •  75 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 30  •  Cast range 575

#### Student Debt (ANs2)

- **Rank 1.** Create a treasury for 40s. It produces a Moneybag every 3.5s. Each lasts 13s and explodes for 75 damage on death.<br>Pocket Factory  •  300 HP, 0 armor, no basic attack. Holy Light.<br>Moneybag  •  125 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 25  •  Cast range 500
- **Rank 2.** Create a treasury for 40s. It produces a Moneybag every 3.5s. Each lasts 14s and explodes for 75 damage on death.<br>Pocket Factory  •  400 HP, 2 armor, no basic attack. Holy Light, Abolish Magic.<br>Moneybag  •  125 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 35  •  Cast range 515
- **Rank 3.** Create a treasury for 42s. It produces a Moneybag every 3.2s. Each lasts 15s and explodes for 100 damage on death.<br>Pocket Factory  •  450 HP, 0 armor, no basic attack. Brilliance Aura, Holy Light, Abolish Magic.<br>Moneybag  •  125 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 35  •  Cast range 530
- **Rank 4.** Create a treasury for 45s. It produces a Moneybag every 3s. Each lasts 16s and explodes for 100 damage on death.<br>Pocket Factory  •  750 HP, 0 armor, no basic attack. Brilliance Aura, Holy Light, Abolish Magic.<br>Moneybag  •  125 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 30  •  Cast range 545
- **Rank 5.** Create a treasury for 47s. It produces a Moneybag every 2.75s. Each lasts 16s and explodes for 150 damage on death.<br>Pocket Factory  •  900 HP, 0 armor, no basic attack. Flaming Lasso, Holy Light, Abolish Magic, Brilliance Aura.<br>Moneybag  •  200 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 30  •  Cast range 560
- **Rank 6.** Create a treasury for 50s. It produces a Moneybag every 2.25s. Each lasts 17s and explodes for 150 damage on death.<br>Pocket Factory  •  900 HP, 0 armor, no basic attack. Flaming Lasso, Holy Light, Abolish Magic, Brilliance Aura.<br>Moneybag  •  200 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 200  •  Cooldown (s) 30  •  Cast range 575

#### Portal (A0OH)

- **Rank 1.** Open a portal for 25s. It produces a troll every 3s. Each troll lasts 20s.<br>Portal  •  1200 HP, 3 armor, no basic attack. Unholy Aura.<br>Dark Troll  •  500 HP, 0 armor, 32–40 normal damage every 1s at range 500. Spell Immunity, Berserk.<br>Mana 175  •  Cooldown (s) 200  •  Cast range 300
- **Rank 2.** Open a portal for 30s. It produces a troll every 2.75s. Each troll lasts 23s.<br>Portal  •  2000 HP, 4 armor, no basic attack. Unholy Aura.<br>Dark Troll  •  650 HP, 1 armor, 43–64 normal damage every 0.9s at range 550. Berserk, Spell Immunity.<br>Mana 175  •  Cooldown (s) 190  •  Cast range 300
- **Rank 3.** Open a portal for 35s. It produces a troll every 2.75s. Each troll lasts 25s.<br>Portal  •  2500 HP, 5 armor, no basic attack. Unholy Aura.<br>Dark Troll  •  800 HP, 3 armor, 53–77 normal damage every 0.9s at range 600. Spell Immunity, Berserk.<br>Mana 175  •  Cooldown (s) 180  •  Cast range 300

#### Black Arrow (ANba)

- **Rank 1.** Add 5 attack damage. If an eligible target dies within 4s, raise 1 minions for 15s.<br>Skeleton Warrior  •  500 HP, 0 armor, 17–20 normal damage every 1.2s at range 125. Plate Armor.<br>Mana 7  •  Cast range 1300
- **Rank 2.** Add 10 attack damage. If an eligible target dies within 4s, raise 1 minions for 20s.<br>Skeleton Warrior  •  650 HP, 0 armor, 26–29 normal damage every 1.2s at range 140. Plate Armor.<br>Mana 7  •  Cast range 1300
- **Rank 3.** Add 20 attack damage. If an eligible target dies within 5s, raise 2 minions for 20s.<br>Skeleton Warrior  •  750 HP, 1 armor, 35–38 normal damage every 1.2s at range 150. Evasion, Plate Armor, Spell Damage Reduction, Spell Resistance.<br>Mana 6  •  Cast range 1300
- **Rank 4.** Add 25 attack damage. If an eligible target dies within 5s, raise 2 minions for 20s.<br>Skeleton Warrior  •  800 HP, 2 armor, 41–44 normal damage every 1.2s at range 175. Evasion, Plate Armor, Spell Damage Reduction, Spell Resistance.<br>Mana 5  •  Cast range 1300
- **Rank 5.** Add 30 attack damage. If an eligible target dies within 5s, raise 2 minions for 25s.<br>Skeleton Warrior  •  950 HP, 3 armor, 48–51 normal damage every 1.2s at range 200. Evasion, Unholy Frenzy, Plate Armor, Spell Damage Reduction, Spell Resistance.<br>Mana 5  •  Cast range 1300
- **Rank 6.** Add 50 attack damage. If an eligible target dies within 5s, raise 2 minions for 30s.<br>Skeleton Warrior  •  1100 HP, 5 armor, 56–59 normal damage every 1.1s at range 225. Evasion, Unholy Frenzy, Plate Armor, Spell Damage Reduction, Spell Resistance.<br>Mana 5  •  Cast range 1300

#### Locust Swarm (AUls)

- **Rank 1.** Release 32 locusts for 25s. Up to 22 may attack a single target. Each returns health equal to 400% of the damage it deals. Radius 800.<br>Locust  •  65 HP, 0 armor, 26–27 spell damage every 0.7s at range 10.<br>Mana 150  •  Cooldown (s) 180
- **Rank 2.** Release 35 locusts for 25s. Up to 25 may attack a single target. Each returns health equal to 400% of the damage it deals. Radius 825.<br>Locust  •  65 HP, 0 armor, 33–34 spell damage every 1s at range 10.<br>Mana 200  •  Cooldown (s) 180
- **Rank 3.** Release 40 locusts for 25s. Up to 35 may attack a single target. Each returns health equal to 400% of the damage it deals. Radius 850.<br>Locust  •  65 HP, 0 armor, 39–40 spell damage every 1s at range 10.<br>Mana 225  •  Cooldown (s) 180

#### Murder (A0KT)

- **Rank 1.** Release 25 crows for 15s. Up to 14 may attack a single target. Each returns health equal to 200% of the damage it deals. Radius 850.<br>Crow  •  65 HP, 0 armor, 36–37 spell damage every 0.7s at range 50.<br>Mana 150  •  Cooldown (s) 260
- **Rank 2.** Release 32 crows for 17s. Up to 16 may attack a single target. Each returns health equal to 220% of the damage it deals. Radius 875.<br>Crow  •  65 HP, 0 armor, 46–47 spell damage every 0.7s at range 50.<br>Mana 175  •  Cooldown (s) 260
- **Rank 3.** Release 38 crows for 20s. Up to 20 may attack a single target. Each returns health equal to 275% of the damage it deals. Radius 900.<br>Crow  •  65 HP, 0 armor, 63–64 spell damage every 0.7s at range 50.<br>Mana 200  •  Cooldown (s) 260

### SOLO

Installed map SHA256 `8a6f7509f5384eaf96a27449ae7ce5acb038f40806bb9921d685a2f007dbac48`.

#### Tentacles (A0E0)

- **Rank 1.** Summons 3 tentacles for 12 seconds. After 0.5 seconds all of your tentacles of this type have 1000/1000 HP, 7 armor, 50–58 attack damage. Mass Entangling Roots uses rank 1. Attack range 750, interval 1.2s. Also has Hardened Skin, Slow Poison and Spell Immunity.<br>Mana 200  •  Cooldown (s) 260  •  Cast range 500
- **Rank 2.** Summons 3 tentacles for 14 seconds. After 0.5 seconds all of your tentacles of this type have 1500/1500 HP, 12 armor, 75–80 attack damage. Mass Entangling Roots uses rank 2. Attack range 750, interval 1.2s. Also has Hardened Skin, Slow Poison and Spell Immunity.<br>Mana 225  •  Cooldown (s) 260  •  Cast range 500
- **Rank 3.** Summons 3 tentacles for 16 seconds. After 0.5 seconds all of your tentacles of this type have 2000/2000 HP, 15 armor, 81–91 attack damage. Mass Entangling Roots uses rank 3. Attack range 750, interval 1.2s. Also has Hardened Skin, Slow Poison and Spell Immunity.<br>Mana 250  •  Cooldown (s) 260  •  Cast range 500

#### Soul Link (A078)

- **Rank 1.** Summons a spirit for 90 seconds. After 0.5 seconds the caster is set to 10% life. All of your Soul Link spirits are set to 2250/2500 HP, 20 armor, 52–68 attack damage and 500 mana. Their granted combat abilities use rank 1. Mana 300  •  Cooldown (s) 220  •  Cast range 800
- **Rank 2.** Summons a spirit for 90 seconds. After 0.5 seconds the caster is set to 10% life. All of your Soul Link spirits are set to 3000/3500 HP, 25 armor, 68–95 attack damage and 600 mana. Their granted combat abilities use rank 2. Mana 350  •  Cooldown (s) 210  •  Cast range 800
- **Rank 3.** Summons a spirit for 90 seconds. After 0.5 seconds the caster is set to 10% life. All of your Soul Link spirits are set to 4000/4000 HP, 30 armor, 102–141 attack damage and 750 mana. Their granted combat abilities use rank 3. Mana 400  •  Cooldown (s) 200  •  Cast range 800

#### Raise Morale (A0HB)

- **Rank 1.** Plants a stationary standard for 60 seconds with 750 HP and 5 armor. Morale Aura gives +3 armor within 900. Its other auras grant +10% movement speed, +15% attack speed, +15% attack damage and +2 HP regeneration per second within 900.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 350
- **Rank 2.** Plants a stationary standard for 60 seconds with 1000 HP and 10 armor. Morale Aura gives +5 armor within 1000. Its other auras grant +15% movement speed, +25% attack speed, +25% attack damage and +3 HP regeneration per second within 1000.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 350
- **Rank 3.** Plants a stationary standard for 60 seconds with 1500 HP and 15 armor. Morale Aura gives +7 armor within 1200. Its other auras grant +20% movement speed, +35% attack speed, +35% attack damage and +4 HP regeneration per second within 1100.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 350

#### Recruit (A0AF)

- **Rank 1.** Recruits 2 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 70  •  Cooldown (s) 10  •  Cast range 800
- **Rank 2.** Recruits 3 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 60  •  Cooldown (s) 10  •  Cast range 800
- **Rank 3.** Recruits 3 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 50  •  Cooldown (s) 9  •  Cast range 800
- **Rank 4.** Recruits 3 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 40  •  Cooldown (s) 8  •  Cast range 800
- **Rank 5.** Recruits 4 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 30  •  Cooldown (s) 8  •  Cast range 800
- **Rank 6.** Recruits 4 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 20  •  Cooldown (s) 7  •  Cast range 800

#### Summon Skeleton Guards (A0C4)

- **Rank 1.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 700 HP, 1 armor<br>Attack 21–23 normal every 1.4s, range 140<br>Lifetime 60s<br>Movement 330<br>Abilities: Death Pact, Cleaving Attack, Bash<br>Mana 110  •  Cooldown (s) 31<br>After 0.5 seconds, Death Pact is set to rank 1 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 2.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 850 HP, 1 armor<br>Attack 26–28 normal every 1.5s, range 140<br>Lifetime 60s<br>Movement 340<br>Abilities: Death Pact, Cleaving Attack, Bash<br>Mana 110  •  Cooldown (s) 31<br>After 0.5 seconds, Death Pact is set to rank 2 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 3.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 1350 HP, 5 armor<br>Attack 36–38 normal every 1.4s, range 140<br>Lifetime 60s<br>Movement 370<br>Abilities: Plate Armor, Death Pact, Cleaving Attack, Bash<br>Mana 120  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 3 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 4.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 1650 HP, 6 armor<br>Attack 47–57 normal every 1.4s, range 140<br>Lifetime 60s<br>Movement 370<br>Abilities: Plate Armor, Death Pact, Cleaving Attack, Bash<br>Mana 130  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 4 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 5.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 2150 HP, 6 armor<br>Attack 54–64 normal every 1.3s, range 140<br>Lifetime 60s<br>Movement 370<br>Abilities: Plate Armor, Death Pact, Frost Attack, Lion Skin, Cleaving Attack, Bash<br>Mana 140  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 5 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 6.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 3250 HP, 12 armor<br>Attack 92–102 chaos every 1.2s, range 150<br>Lifetime 60s<br>Movement 375<br>Abilities: Plate Armor, Death Pact, Lion Skin, Spell Immunity, Cleaving Attack, Resistant Skin, Bash<br>Mana 150  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 6 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.

#### Summon Skeleton Archers (A0C5)

- **Rank 1.** Summons reinforcements.<br>Skeleton Archer<br>Each: 425 HP, 0 armor<br>Attack 15–17 magic every 1.4s, range 600<br>Lifetime 65s<br>Movement 300<br>Abilities: Death Pact, Feedback<br>Mana 100  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 1 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 2.** Summons reinforcements.<br>Skeleton Archer  ×2<br>Each: 500 HP, 0 armor<br>Attack 22–26 pierce every 1.5s, range 600<br>Lifetime 40s<br>Movement 300<br>Abilities: Orb of Annihilation, Death Pact<br>Mana 100  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 2 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 3.** Summons reinforcements.<br>Skeleton Archer  ×2<br>Each: 650 HP, 2 armor<br>Attack 36–42 pierce every 1.4s, range 700<br>Lifetime 45s<br>Movement 310<br>Abilities: Devour Magic (skeletons), Death Pact, Orb of Annihilation<br>Mana 100  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 3 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 4.** Summons reinforcements.<br>Skeleton Archer  ×2<br>Each: 700 HP, 2 armor<br>Attack 45–51 pierce every 1.4s, range 750<br>Lifetime 45s<br>Movement 320<br>Abilities: Devour Magic (skeletons), Death Pact, Orb of Annihilation<br>Mana 100  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 4 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 5.** Summons reinforcements.<br>Skeleton Archer  ×2<br>Each: 850 HP, 3 armor<br>Attack 54–62 pierce every 1.4s, range 775<br>Lifetime 45s<br>Movement 340<br>Abilities: Devour Magic (skeletons), Death Pact, Orb of Annihilation<br>Mana 125  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 5 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 6.** Summons reinforcements.<br>Skeleton Archer  ×2<br>Each: 900 HP, 4 armor<br>Attack 70–78 pierce every 1.4s, range 800<br>Lifetime 45s<br>Movement 350<br>Abilities: Devour Magic (skeletons), Death Pact, Orb of Annihilation, Spell Immunity<br>Mana 155  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 6 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.

#### Duplicate (A0AM)

- **Rank 1.** Creates a duplicate for 20 seconds with 75% of the caster&#x27;s maximum HP (rounded down), the same maximum mana and armor, and full starting HP and mana. Its attack deals the caster&#x27;s base weapon damage plus 6–12 (6d2). Energy Ball and Charge use rank 1.<br>Mana 200  •  Cooldown (s) 240  •  Cast range 800<br>The trigger copies the caster&#x27;s second weapon cooldown to the duplicate&#x27;s second weapon slot.
- **Rank 2.** Creates a duplicate for 25 seconds with 75% of the caster&#x27;s maximum HP (rounded down), the same maximum mana and armor, and full starting HP and mana. Its attack deals the caster&#x27;s base weapon damage plus 6–12 (6d2). Energy Ball and Charge use rank 2.<br>Mana 200  •  Cooldown (s) 220  •  Cast range 800<br>The trigger copies the caster&#x27;s second weapon cooldown to the duplicate&#x27;s second weapon slot.
- **Rank 3.** Creates a duplicate for 25 seconds with 75% of the caster&#x27;s maximum HP (rounded down), the same maximum mana and armor, and full starting HP and mana. Its attack deals the caster&#x27;s base weapon damage plus 6–12 (6d2). Energy Ball and Charge use rank 3.<br>Mana 200  •  Cooldown (s) 200  •  Cast range 800<br>The trigger copies the caster&#x27;s second weapon cooldown to the duplicate&#x27;s second weapon slot.

#### Summon Brewers (A0F2)

- **Rank 1.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 800 HP, 3 armor and 16–19 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 20.<br>Abilities: Cleaving Attack.<br>Mana 75  •  Cooldown (s) 30
- **Rank 2.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 1100 HP, 5 armor and 29–32 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 25.<br>Abilities: Cleaving Attack.<br>Mana 75  •  Cooldown (s) 30
- **Rank 3.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 1700 HP, 6 armor and 45–48 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 30.<br>Abilities: Cleaving Attack, Permanent Immolation, Plate Armor.<br>Mana 75  •  Cooldown (s) 30
- **Rank 4.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 2250 HP, 9 armor and 56–59 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 40.<br>Abilities: Cleaving Attack, Permanent Immolation, Taunt, Plate Armor.<br>Mana 75  •  Cooldown (s) 30
- **Rank 5.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 2850 HP, 10 armor and 73–76 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 50.<br>Abilities: Cleaving Attack, Permanent Immolation, Taunt, Plate Armor.<br>Mana 90  •  Cooldown (s) 30
- **Rank 6.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 3250 HP, 13 armor and 106–109 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 60.<br>Abilities: Cleaving Attack, Permanent Immolation, Taunt, Spell Immunity, Plate Armor.<br>Mana 100  •  Cooldown (s) 30

#### Death Ward (A0FD)

- **Rank 1.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 50 HP. Base gold bounty 5.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 550<br>On placement, Thunder Clap deals 5 damage within 450. The ward&#x27;s slow aura reduces movement by 5% and attack speed by 5% within 450.
- **Rank 2.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 100 HP. Base gold bounty 8.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 550<br>On placement, Thunder Clap deals 10 damage within 475. The ward&#x27;s slow aura reduces movement by 10% and attack speed by 10% within 475.
- **Rank 3.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 125 HP. Base gold bounty 12.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 600<br>On placement, Thunder Clap deals 30 damage within 500. The ward&#x27;s slow aura reduces movement by 15% and attack speed by 15% within 500.
- **Rank 4.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 175 HP. Base gold bounty 15.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 650<br>On placement, Thunder Clap deals 40 damage within 525. The ward&#x27;s slow aura reduces movement by 20% and attack speed by 17% within 525.
- **Rank 5.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 200 HP. Base gold bounty 17.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 675<br>On placement, Thunder Clap deals 60 damage within 550. The ward&#x27;s slow aura reduces movement by 25% and attack speed by 20% within 550.
- **Rank 6.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 250 HP. Base gold bounty 20.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 700<br>On placement, Thunder Clap deals 75 damage within 600. The ward&#x27;s slow aura reduces movement by 30% and attack speed by 30% within 600.

#### Reinforcements (A08K)

- **Rank 1.** Summons reinforcements.<br>Marine  ×2<br>Each: 500 HP, 1 armor<br>Attack 23–31 pierce every 1.3s, range 600<br>Lifetime 35s<br>Movement 320<br>Mana 90  •  Cooldown (s) 25<br>These marines have no Throw Grenade ability. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 1.
- **Rank 2.** Summons reinforcements.<br>Marine  ×2<br>Each: 550 HP, 1 armor<br>Attack 39–47 pierce every 1.2s, range 650<br>Lifetime 45s<br>Movement 320<br>Mana 90  •  Cooldown (s) 25<br>These marines have no Throw Grenade ability. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 2.
- **Rank 3.** Summons reinforcements.<br>Marine  ×2<br>Each: 800 HP, 2 armor<br>Attack 50–58 pierce every 1.2s, range 700<br>Lifetime 50s<br>Movement 320<br>Abilities: Throw Grenade, Berserk<br>Mana 95  •  Cooldown (s) 25<br>These marines have rank 3 Throw Grenade. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 3.
- **Rank 4.** Summons reinforcements.<br>Marine  ×2<br>Each: 950 HP, 3 armor<br>Attack 41–49 chaos every 1.3s, range 750<br>Lifetime 50s<br>Movement 320<br>Abilities: Throw Grenade, Berserk<br>Mana 100  •  Cooldown (s) 25<br>These marines have rank 4 Throw Grenade. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 4.
- **Rank 5.** Summons reinforcements.<br>Marine  ×2<br>Each: 1100 HP, 4 armor<br>Attack 49–57 chaos every 1.3s, range 800<br>Lifetime 50s<br>Movement 330<br>Abilities: Throw Grenade, Berserk<br>Mana 110  •  Cooldown (s) 25<br>These marines have rank 5 Throw Grenade. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 5.
- **Rank 6.** Summons reinforcements.<br>Marine  ×2<br>Each: 1300 HP, 5 armor<br>Attack 62–70 chaos every 1.2s, range 850<br>Lifetime 50s<br>Movement 330<br>Abilities: Throw Grenade, Berserk<br>Mana 125  •  Cooldown (s) 25<br>These marines have rank 6 Throw Grenade. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 6.

#### Healing Ward (A0B6)

- **Rank 1.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 500
- **Rank 2.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 500
- **Rank 3.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 550
- **Rank 4.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 600
- **Rank 5.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 650
- **Rank 6.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 700

#### Healing Ward (A0M2)

- **Rank 1.** Places a stationary ward with 50 HP and 0 armor for 15 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 11  •  Cast range 500
- **Rank 2.** Places a stationary ward with 50 HP and 0 armor for 17 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 10  •  Cast range 500
- **Rank 3.** Places a stationary ward with 50 HP and 0 armor for 20 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 9  •  Cast range 550
- **Rank 4.** Places a stationary ward with 50 HP and 0 armor for 25 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 8  •  Cast range 600
- **Rank 5.** Places a stationary ward with 50 HP and 0 armor for 30 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 7  •  Cast range 650
- **Rank 6.** Places a stationary ward with 50 HP and 0 armor for 35 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 7  •  Cast range 700

#### Summon Deathwing (A0AY)

- **Rank 1.** Summons Deathwing. After 0.5 seconds its Breath of Fire is set to rank 1 (125 initial damage).<br>Deathwing<br>Each: 1250 HP, 4 armor<br>Attack 57–69 normal every 1.5s, range 600<br>Lifetime 100s<br>Movement 300<br>Abilities: Burning Oil, Breath of Fire, Spell Immunity, Change State<br>Mana 200  •  Cooldown (s) 180<br>After changing form, the owner&#x27;s converted Deathwings have Breath of Fire and Permanent Immolation set to the owner&#x27;s current Deathwing summon rank after 3 seconds.
- **Rank 2.** Summons Deathwing. After 0.5 seconds its Breath of Fire is set to rank 2 (150 initial damage).<br>Greater Deathwing<br>Each: 2250 HP, 8 armor<br>Attack 82–96 normal every 1.4s, range 700<br>Lifetime 100s<br>Movement 340<br>Abilities: Burning Oil, Breath of Fire, Spell Immunity, Change State<br>Mana 225  •  Cooldown (s) 165<br>After changing form, the owner&#x27;s converted Deathwings have Breath of Fire and Permanent Immolation set to the owner&#x27;s current Deathwing summon rank after 3 seconds.
- **Rank 3.** Summons Deathwing. After 0.5 seconds its Breath of Fire is set to rank 3 (200 initial damage).<br>Elder Deathwing<br>Each: 3250 HP, 10 armor<br>Attack 106–112 normal every 1.4s, range 800<br>Lifetime 100s<br>Movement 350<br>Abilities: Burning Oil, Breath of Fire, Spell Immunity, Change State<br>Mana 250  •  Cooldown (s) 155<br>After changing form, the owner&#x27;s converted Deathwings have Breath of Fire and Permanent Immolation set to the owner&#x27;s current Deathwing summon rank after 3 seconds.

#### "Storm, Earth, And Fire" (ANef)

- **Rank 1.** Splits into 3 Storm warriors for 50 seconds. The hero returns if a form survives. Each form has 1250 HP, 8 armor and 52–58 normal attack damage. Attack range 600, interval 1.1s. Abilities: Spell Immunity, Resistant Skin, Feedback, Sphere. Devour Magic range 1000.<br>Mana 200  •  Cooldown (s) 260
- **Rank 2.** Splits into 3 Earth warriors for 50 seconds. The hero returns if a form survives. Each form has 2500 HP, 13 armor and 67–73 hero attack damage. Attack range 250, interval 1.2s. Abilities: Devour Magic, Taunt, Spell Immunity, Permanent Immolation, Pulverize,Pulverize, Resistant Skin. Devour Magic range 900.<br>Mana 200  •  Cooldown (s) 260
- **Rank 3.** Splits into 3 Fire warriors for 50 seconds. The hero returns if a form survives. Each form has 3000 HP, 18 armor and 98–110 hero attack damage. Attack range 300, interval 1.1s. Abilities: Taunt, Devour Magic, Pulverize,Pulverize, Cleaving Attack, Resistant Skin, Permanent Immolation, Spell Immunity. Devour Magic range 900.<br>Mana 200  •  Cooldown (s) 260

#### Terror Wolf (A03F)

- **Rank 1.** Takes wolf form for 60 seconds. The hero returns if a form survives. Each form has 3000 HP, 15 armor and 98–113 chaos attack damage. Attack range 150, interval 1s. Abilities: Blink, Critical Strike, Feedback, Permanent Immolation, Spell Immunity.<br>Cooldown (s) 220
- **Rank 2.** Takes wolf form for 60 seconds. The hero returns if a form survives. Each form has 4000 HP, 20 armor and 131–132 chaos attack damage. Attack range 150, interval 0.9s. Abilities: Blink, Critical Strike, Spell Immunity, Permanent Invisibility.<br>Cooldown (s) 250
- **Rank 3.** Takes wolf form for 60 seconds. The hero returns if a form survives. Each form has 5000 HP, 25 armor and 177–183 chaos attack damage. Attack range 150, interval 0.8s. Abilities: Blink, Spell Immunity, Critical Strike, Cleaving Attack, Permanent Invisibility.<br>Cooldown (s) 280

#### Ancestral Spirit (A0W2)

- **Rank 1.** Takes wolf form for 45 seconds. The hero returns if a form survives. Each form has 2750 HP, 14 armor and 62–70 chaos attack damage. Attack range 150, interval 1s. Abilities: Evasion, Vampiric Aura, Pounce (75 damage, 225 radius), Critical Strike, Spell Immunity, Permanent Immolation.<br>Mana 200  •  Cooldown (s) 290<br><strong>Wolf form · Pounce</strong><br>Leap to the target area. On landing, deal 75 damage to enemies within 225 range and knock them into the air for 1 second.<br>Mana 110  •  Cooldown (s) 10  •  Cast range 450
- **Rank 2.** Takes wolf form for 50 seconds. The hero returns if a form survives. Each form has 3750 HP, 16 armor and 87–95 chaos attack damage. Attack range 150, interval 1s. Abilities: Evasion, Vampiric Aura, Pounce (100 damage, 225 radius), Critical Strike, Spell Immunity, Permanent Immolation.<br>Mana 225  •  Cooldown (s) 290<br><strong>Wolf form · Pounce</strong><br>Leap to the target area. On landing, deal 100 damage to enemies within 225 range and knock them into the air for 1 second.<br>Mana 150  •  Cooldown (s) 9  •  Cast range 650
- **Rank 3.** Takes wolf form for 60 seconds. The hero returns if a form survives. Each form has 4750 HP, 18 armor and 138–159 chaos attack damage. Attack range 175, interval 0.9s. Abilities: Evasion, Vampiric Aura, Pounce (175 damage, 225 radius), Critical Strike, Spell Immunity, Permanent Immolation.<br>Mana 250  •  Cooldown (s) 290<br><strong>Wolf form · Pounce</strong><br>Leap to the target area. On landing, deal 175 damage to enemies within 225 range and knock them into the air for 1 second.<br>Mana 175  •  Cooldown (s) 8  •  Cast range 800

#### Healing Ward (Aw7h)

- **Rank 1.** Places a ward that heals nearby friendly and neutral organic units for 1% of their maximum HP per second within 500 range.<br>Lasts 15 seconds.<br>Mana 75   Cooldown 11s   Cast range 500<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 15s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 11  •  Cast range 500
- **Rank 2.** Places a ward that heals nearby friendly and neutral organic units for 1.5% of their maximum HP per second within 500 range.<br>Lasts 17 seconds.<br>Mana 75   Cooldown 10s   Cast range 500<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 17s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 10  •  Cast range 500
- **Rank 3.** Places a ward that heals nearby friendly and neutral organic units for 3% of their maximum HP per second within 500 range.<br>Lasts 20 seconds.<br>Mana 75   Cooldown 9s   Cast range 550<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 20s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 9  •  Cast range 550
- **Rank 4.** Places a ward that heals nearby friendly and neutral organic units for 3.8% of their maximum HP per second within 500 range.<br>Lasts 25 seconds.<br>Mana 75   Cooldown 8s   Cast range 600<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 25s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 8  •  Cast range 600
- **Rank 5.** Places a ward that heals nearby friendly and neutral organic units for 4.5% of their maximum HP per second within 500 range.<br>Lasts 30 seconds.<br>Mana 75   Cooldown 7s   Cast range 650<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 30s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 7  •  Cast range 650
- **Rank 6.** Places a ward that heals nearby friendly and neutral organic units for 5% of their maximum HP per second within 500 range.<br>Lasts 35 seconds.<br>Mana 75   Cooldown 7s   Cast range 700<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 35s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 7  •  Cast range 700

#### Serpent Ward (Aw7z)

- **Rank 1.** Summons 2 stationary, spell-immune Serpent Wards. Each deals 26-28 piercing damage per attack.<br>Lasts 20 seconds.<br>Mana 75   Cooldown 11s   Cast range 500<br>Serpent Ward  ×2<br>Each: 75 HP, 0 armor<br>Attack 26–28 pierce every 1.5s, range 600<br>Lifetime 20s<br>Abilities: Spell Immunity<br>Mana 75  •  Cooldown (s) 11  •  Cast range 500
- **Rank 2.** Summons 3 stationary, spell-immune Serpent Wards. Each deals 26-28 piercing damage per attack.<br>Lasts 22.5 seconds.<br>Mana 75   Cooldown 10s   Cast range 525<br>Serpent Ward  ×3<br>Each: 75 HP, 0 armor<br>Attack 26–28 pierce every 1.5s, range 600<br>Lifetime 22.5s<br>Abilities: Spell Immunity<br>Mana 75  •  Cooldown (s) 10  •  Cast range 525
- **Rank 3.** Summons 2 stationary, spell-immune Serpent Wards. Each deals 51-56 piercing damage per attack. Attacks apply Slow Poison.<br>Lasts 25 seconds.<br>Mana 75   Cooldown 9s   Cast range 550<br>Serpent Ward  ×2<br>Each: 150 HP, 1 armor<br>Attack 51–56 pierce every 1.3s, range 725<br>Lifetime 25s<br>Abilities: Slow Poison, Spell Immunity<br>Mana 75  •  Cooldown (s) 9  •  Cast range 550
- **Rank 4.** Summons 3 stationary, spell-immune Serpent Wards. Each deals 61-65 piercing damage per attack. Attacks apply Slow Poison.<br>Lasts 25 seconds.<br>Mana 75   Cooldown 8s   Cast range 575<br>Serpent Ward  ×3<br>Each: 175 HP, 2 armor<br>Attack 61–65 pierce every 1.3s, range 750<br>Lifetime 25s<br>Abilities: Slow Poison, Spell Immunity<br>Mana 75  •  Cooldown (s) 8  •  Cast range 575
- **Rank 5.** Summons 3 stationary, spell-immune Serpent Wards. Each deals 71-76 piercing damage per attack. Attacks apply Slow Poison.<br>Lasts 25 seconds.<br>Mana 75   Cooldown 7s   Cast range 600<br>Serpent Ward  ×3<br>Each: 225 HP, 2 armor<br>Attack 71–76 pierce every 1.3s, range 800<br>Lifetime 25s<br>Abilities: Slow Poison, Spell Immunity<br>Mana 75  •  Cooldown (s) 7  •  Cast range 600
- **Rank 6.** Summons 4 stationary, spell-immune Serpent Wards. Each deals 71-76 piercing damage per attack. Attacks apply Slow Poison.<br>Lasts 30 seconds.<br>Mana 75   Cooldown 6s   Cast range 650<br>Serpent Ward  ×4<br>Each: 225 HP, 2 armor<br>Attack 71–76 pierce every 1.3s, range 800<br>Lifetime 30s<br>Abilities: Slow Poison, Spell Immunity<br>Mana 75  •  Cooldown (s) 6  •  Cast range 650

#### Sentry Ward (Aw7x)

- **Rank 1.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 10 seconds.<br>Mana 75   Cooldown 30s   Cast range 400<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 10s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 75  •  Cooldown (s) 30  •  Cast range 400
- **Rank 2.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 12 seconds.<br>Mana 75   Cooldown 25s   Cast range 400<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 12s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 75  •  Cooldown (s) 25  •  Cast range 400
- **Rank 3.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 15 seconds.<br>Mana 60   Cooldown 20s   Cast range 500<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 15s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 60  •  Cooldown (s) 20  •  Cast range 500
- **Rank 4.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 20 seconds.<br>Mana 60   Cooldown 18s   Cast range 600<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 20s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 60  •  Cooldown (s) 18  •  Cast range 600
- **Rank 5.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 25 seconds.<br>Mana 50   Cooldown 15s   Cast range 650<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 25s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 50  •  Cooldown (s) 15  •  Cast range 650
- **Rank 6.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 30 seconds.<br>Mana 45   Cooldown 10s   Cast range 700<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 30s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 45  •  Cooldown (s) 10  •  Cast range 700

#### Prison Cell (A0GL)

- **Rank 1.** Creates four prison walls with 400 HP each for 6 seconds. Terrain and buildings can leave gaps. Trapped units in Death and Decay lose 4% of maximum life per second.<br>Mana 150  •  Cooldown (s) 300  •  Cast range 700
- **Rank 2.** Creates four prison walls with 500 HP each for 6.5 seconds. Terrain and buildings can leave gaps. Trapped units in Death and Decay lose 5% of maximum life per second.<br>Mana 150  •  Cooldown (s) 300  •  Cast range 700
- **Rank 3.** Creates four prison walls with 700 HP each for 7 seconds. Terrain and buildings can leave gaps. Trapped units in Death and Decay lose 6% of maximum life per second.<br>Mana 150  •  Cooldown (s) 300  •  Cast range 700

#### Mystical Bomb (A04C)

- **Rank 1.** Create an invisible bomb that can be detonated at a later point dealing damage and stunning enemy units around it.<br>Level 1 - AoE: 350 | DMG: 250 | Stun: 1s (0.5s)<br>Maximum of 2 bombs placed at once.<br>Mana 150  •  Cooldown (s) 160<br>The planted bomb has 500 HP and 1 armor.
- **Rank 2.** Create an invisible bomb that can be detonated at a later point dealing damage and stunning enemy units around it.<br>Level 2 - AoE: 375 | DMG: 300 | Stun: 1.5 (1s)<br>Maximum of 2 bombs placed at once.<br>Mana 175  •  Cooldown (s) 150<br>The planted bomb has 750 HP and 2 armor.
- **Rank 3.** Create an invisible bomb that can be detonated at a later point dealing damage and stunning enemy units around it.<br>Level 3 - AoE: 400 | DMG: 500 | Stun: 2 (1.5s)<br>Maximum of 2 bombs placed at once.<br>Mana 200  •  Cooldown (s) 140<br>The planted bomb has 1000 HP and 3 armor.

#### Scout (AEst)

- **Rank 1.** Summons 2 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×2<br>Each: 500 HP, 0 armor<br>Lifetime 33s<br>Movement 400<br>Abilities: Mana Burn, True Sight<br>Mana 100  •  Cooldown (s) 20<br>After 0.5 seconds the owl gains rank 1 Purge.
- **Rank 2.** Summons 2 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×2<br>Each: 300 HP, 0 armor<br>Attack 28–37 pierce every 1.2s, range 450<br>Lifetime 33s<br>Movement 340<br>Abilities: Mana Burn, True Sight<br>Mana 100  •  Cooldown (s) 20<br>After 0.5 seconds the owl gains rank 2 Purge.
- **Rank 3.** Summons 3 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×3<br>Each: 575 HP, 0 armor<br>Attack 42–51 pierce every 1.2s, range 550<br>Lifetime 33s<br>Movement 500<br>Abilities: Mana Burn, True Sight<br>Mana 125  •  Cooldown (s) 20<br>After 0.5 seconds the owl gains rank 3 Purge.
- **Rank 4.** Summons 3 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×3<br>Each: 600 HP, 0 armor<br>Attack 45–54 pierce every 1.2s, range 600<br>Lifetime 33s<br>Movement 500<br>Abilities: Mana Burn, True Sight<br>Mana 125  •  Cooldown (s) 20<br>After 0.5 seconds the owl gains rank 4 Purge.
- **Rank 5.** Summons 3 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×3<br>Each: 675 HP, 0 armor<br>Attack 58–67 pierce every 1.2s, range 650<br>Lifetime 33s<br>Movement 500<br>Abilities: Mana Burn, True Sight<br>Mana 125  •  Cooldown (s) 18<br>After 0.5 seconds the owl gains rank 5 Purge.
- **Rank 6.** Summons 3 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×3<br>Each: 775 HP, 1 armor<br>Attack 68–77 pierce every 1.2s, range 700<br>Lifetime 33s<br>Movement 500<br>Abilities: Mana Burn, True Sight<br>Mana 125  •  Cooldown (s) 18<br>After 0.5 seconds the owl gains rank 6 Purge.

#### Summon Elemental Dragons (A09D)

- **Rank 1.** Summon one fire dragon and one frost dragon for 40s.<br>Red Dragon Whelp  •  340 HP, 1 armor, no basic attack. Inner Fire.<br>Blue Dragon Whelp  •  340 HP, 1 armor, no basic attack. Frost Armor.<br>Mana 100  •  Cooldown (s) 35
- **Rank 2.** Summon one fire dragon and one frost dragon for 40s.<br>Red Dragon Whelp  •  500 HP, 1 armor, 26–27 pierce damage every 1.2s at range 400. Incinerate, Inner Fire.<br>Blue Dragon Whelp  •  500 HP, 1 armor, 23–24 pierce damage every 1.1s at range 400. Frost Armor, Frost Breath.<br>Mana 100  •  Cooldown (s) 35
- **Rank 3.** Summon one fire dragon and one frost dragon for 40s.<br>Red Drake  •  750 HP, 2 armor, 37–43 normal damage every 1.1s at range 600. Incinerate, Spell Resistance, Inner Fire.<br>Blue Drake  •  750 HP, 2 armor, 43–51 normal damage every 1.1s at range 600. Spell Resistance, Frost Armor, Frost Breath.<br>Mana 100  •  Cooldown (s) 35
- **Rank 4.** Summon one fire dragon and one frost dragon for 40s.<br>Red Drake  •  900 HP, 3 armor, 44–50 normal damage every 1.1s at range 650. Spell Resistance, Inner Fire, Incinerate.<br>Blue Drake  •  950 HP, 3 armor, 38–44 normal damage every 1.1s at range 650. Frost Breath, Spell Resistance, Frost Armor.<br>Mana 125  •  Cooldown (s) 35
- **Rank 5.** Summon one fire dragon and one frost dragon for 40s.<br>Red Dragon  •  1200 HP, 3 armor, 49–55 chaos damage every 1.2s at range 700. Incinerate, Spell Resistance, Inner Fire.<br>Blue Dragon  •  1200 HP, 5 armor, 52–58 chaos damage every 1.1s at range 700. Frost Breath, Spell Resistance, Frost Armor.<br>Mana 125  •  Cooldown (s) 35
- **Rank 6.** Summon one fire dragon and one frost dragon for 40s.<br>Red Dragon  •  1300 HP, 4 armor, 78–90 chaos damage every 1.1s at range 750. Spell Immunity, Inner Fire, Incinerate.<br>Blue Dragon  •  1300 HP, 6 armor, 73–85 chaos damage every 1.1s at range 750. Spell Immunity, Frost Armor, Frost Breath.<br>Mana 150  •  Cooldown (s) 35

#### Spiderling Swarm (A0NF)

- **Rank 1.** Web enemies within 200 for 4s (2.5s on heroes). Summon 5 spiderlings for 9s.<br>Spiderling  •  800 HP, 5 armor, 35–41 normal damage every 1s at range 150. Cleaving Attack, Spell Immunity, Evasion, Slow Poison.<br>Mana 150  •  Cooldown (s) 220  •  Cast range 750
- **Rank 2.** Web enemies within 225 for 5s (3s on heroes). Summon 6 spiderlings for 11s.<br>Spiderling  •  900 HP, 7 armor, 42–54 normal damage every 1s at range 150. Cleaving Attack, Spell Immunity, Evasion, Slow Poison.<br>Mana 175  •  Cooldown (s) 210  •  Cast range 800
- **Rank 3.** Web enemies within 250 for 6s (4s on heroes). Summon 7 spiderlings for 14s.<br>Spiderling  •  1000 HP, 15 armor, 44–56 normal damage every 1.1s at range 150. Cleaving Attack, Spell Immunity, Evasion, Slow Poison.<br>Mana 200  •  Cooldown (s) 200  •  Cast range 850

#### Doom (ANdo)

- **Rank 1.** Doom an eligible non-hero enemy. It cannot cast spells and takes 75 damage per second. Doom cannot be dispelled. Its death summons 2 demons for 65s.<br>Doom Guard  •  2750 HP, 11 armor, 47–61 chaos damage every 1.2s at range 400. Spiked Carapace, Death Coil, War Stomp, Resistant Skin, Cleaving Attack.<br>Mana 150  •  Cooldown (s) 220  •  Cast range 700
- **Rank 2.** Doom an eligible non-hero enemy. It cannot cast spells and takes 75 damage per second. Doom cannot be dispelled. Its death summons 2 demons for 65s.<br>Doom King  •  3700 HP, 17 armor, 76–83 chaos damage every 1.15s at range 500. War Stomp, Resistant Skin, Cleaving Attack, Death Coil, Spiked Carapace.<br>Mana 150  •  Cooldown (s) 220  •  Cast range 750
- **Rank 3.** Doom an eligible non-hero enemy. It cannot cast spells and takes 75 damage per second. Doom cannot be dispelled. Its death summons 2 demons for 65s.<br>Doom Lord  •  4200 HP, 20 armor, 121–128 chaos damage every 1.15s at range 600. War Stomp, Resistant Skin, Death Coil, Spiked Carapace, Cleaving Attack.<br>Mana 150  •  Cooldown (s) 220  •  Cast range 800

#### Summon Lava Spawn (ANlm)

- **Rank 1.** Summon 1 Lava Spawn for 60s. A spawn can split after 17 attacks. Generation limit 2.<br>Lava Spawn  •  700 HP, 2 armor, 13–34 magic damage every 1.4s at range 300.<br>Mana 100  •  Cooldown (s) 25
- **Rank 2.** Summon 2 Lava Spawn for 60s. A spawn can split after 17 attacks. Generation limit 3.<br>Lava Spawn  •  750 HP, 2 armor, 20–43 pierce damage every 1.4s at range 500.<br>Mana 100  •  Cooldown (s) 25
- **Rank 3.** Summon 2 Lava Spawn for 60s. A spawn can split after 17 attacks. Generation limit 3.<br>Lava Spawn  •  900 HP, 3 armor, 46–52 pierce damage every 1.2s at range 675.<br>Mana 100  •  Cooldown (s) 25
- **Rank 4.** Summon 2 Lava Spawn for 60s. A spawn can split after 18 attacks. Generation limit 3.<br>Lava Spawn  •  1200 HP, 3 armor, 63–69 pierce damage every 1.2s at range 725. Incinerate.<br>Mana 100  •  Cooldown (s) 35
- **Rank 5.** Summon 3 Lava Spawn for 55s. A spawn can split after 18 attacks. Generation limit 3.<br>Lava Spawn  •  1200 HP, 3 armor, 63–69 pierce damage every 1.2s at range 725. Incinerate.<br>Mana 100  •  Cooldown (s) 35
- **Rank 6.** Summon 2 Lava Spawn for 55s. A spawn can split after 18 attacks. Generation limit 3.<br>Lava Spawn  •  1250 HP, 4 armor, 68–77 normal damage every 1.2s at range 750. Spell Immunity, Incinerate.<br>Mana 150  •  Cooldown (s) 35

#### Inferno (AUin)

- **Rank 1.** Summon a fiery Infernal for 160s. The impact deals 75 damage within 275. Stuns units for 2s and heroes for 1.5s.<br>Infernal  •  2500 HP, 15 armor, 49–60 chaos damage every 1.2s at range 100. Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 175  •  Cooldown (s) 180  •  Cast range 900
- **Rank 2.** Summon a fiery Infernal for 160s. The impact deals 150 damage within 325. Stuns units for 2.5s and heroes for 2s.<br>Infernal  •  3250 HP, 7 armor, 76–87 chaos damage every 1.2s at range 130. Cleaving Attack, Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 185  •  Cooldown (s) 180  •  Cast range 900
- **Rank 3.** Summon a fiery Infernal for 160s. The impact deals 175 damage within 375. Stuns units for 3s and heroes for 2.5s.<br>Infernal  •  4000 HP, 12 armor, 101–112 chaos damage every 1.2s at range 130. Cleaving Attack, Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 200  •  Cooldown (s) 180  •  Cast range 900

#### Inferno (A0HT)

- **Rank 1.** Summon a fiery Infernal for 180s. The impact deals 50 damage within 250. Stuns units for 2s and heroes for 1.5s.<br>Infernal  •  2500 HP, 15 armor, 49–60 chaos damage every 1.2s at range 100. Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 175  •  Cooldown (s) 200  •  Cast range 900
- **Rank 2.** Summon a fiery Infernal for 160s. The impact deals 100 damage within 300. Stuns units for 2s and heroes for 1.75s.<br>Infernal  •  3250 HP, 7 armor, 76–87 chaos damage every 1.2s at range 130. Cleaving Attack, Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 200  •  Cooldown (s) 200  •  Cast range 900
- **Rank 3.** Summon a fiery Infernal for 160s. The impact deals 150 damage within 350. Stuns units for 2s and heroes for 2s.<br>Infernal  •  4000 HP, 12 armor, 101–112 chaos damage every 1.2s at range 130. Cleaving Attack, Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 250  •  Cooldown (s) 200  •  Cast range 900

#### Summon Mauroder (A0DK)

- **Rank 1.** Summon a Marauder for 60s. The impact deals 75 damage within 225. Stuns units for 1.5s and heroes for 1.5s.<br>Mauroder  •  1100 HP, 0 armor, 47–53 normal damage every 1.1s at range 650. Spell Immunity.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 900
- **Rank 2.** Summon a Marauder for 80s. The impact deals 150 damage within 275. Stuns units for 2s and heroes for 2s.<br>Mauroder  •  1500 HP, 5 armor, 56–57 normal damage every 1.1s at range 750. Spell Immunity.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 900
- **Rank 3.** Summon a Marauder for 90s. The impact deals 200 damage within 300. Stuns units for 2.5s and heroes for 2.5s.<br>Mauroder  •  2500 HP, 10 armor, 77–81 normal damage every 1.1s at range 800. Spell Immunity.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 900

#### Pocket Factory (ANs1)

- **Rank 1.** Create a factory for 40s. It produces a Clockwerk Goblin every 3.5s. Each lasts 15s and explodes for 75 damage on death.<br>Pocket Factory  •  300 HP, 0 armor, no basic attack.<br>Clockwerk Goblin  •  50 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 125  •  Cooldown (s) 35  •  Cast range 500
- **Rank 2.** Create a factory for 41s. It produces a Clockwerk Goblin every 3.5s. Each lasts 15s and explodes for 75 damage on death.<br>Pocket Factory  •  400 HP, 2 armor, no basic attack.<br>Clockwerk Goblin  •  50 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 125  •  Cooldown (s) 35  •  Cast range 515
- **Rank 3.** Create a factory for 42s. It produces a Clockwerk Goblin every 3.2s. Each lasts 15s and explodes for 130 damage on death.<br>Pocket Factory  •  450 HP, 0 armor, no basic attack.<br>Clockwerk Goblin  •  75 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 125  •  Cooldown (s) 35  •  Cast range 530
- **Rank 4.** Create a factory for 43s. It produces a Clockwerk Goblin every 3s. Each lasts 15s and explodes for 130 damage on death.<br>Pocket Factory  •  750 HP, 0 armor, no basic attack.<br>Clockwerk Goblin  •  75 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 135  •  Cooldown (s) 35  •  Cast range 545
- **Rank 5.** Create a factory for 44s. It produces a Clockwerk Goblin every 2.75s. Each lasts 16s and explodes for 170 damage on death.<br>Pocket Factory  •  900 HP, 0 armor, no basic attack.<br>Clockwerk Goblin  •  75 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 145  •  Cooldown (s) 35  •  Cast range 560
- **Rank 6.** Create a factory for 50s. It produces a Clockwerk Goblin every 2.5s. Each lasts 17s and explodes for 170 damage on death.<br>Pocket Factory  •  900 HP, 0 armor, no basic attack.<br>Clockwerk Goblin  •  75 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 30  •  Cast range 575

#### Student Debt (ANs2)

- **Rank 1.** Create a treasury for 40s. It produces a Moneybag every 3.5s. Each lasts 13s and explodes for 75 damage on death.<br>Pocket Factory  •  300 HP, 0 armor, no basic attack. Holy Light.<br>Moneybag  •  125 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 25  •  Cast range 500
- **Rank 2.** Create a treasury for 40s. It produces a Moneybag every 3.5s. Each lasts 14s and explodes for 75 damage on death.<br>Pocket Factory  •  400 HP, 2 armor, no basic attack. Holy Light, Abolish Magic.<br>Moneybag  •  125 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 35  •  Cast range 515
- **Rank 3.** Create a treasury for 42s. It produces a Moneybag every 3.2s. Each lasts 15s and explodes for 100 damage on death.<br>Pocket Factory  •  450 HP, 0 armor, no basic attack. Brilliance Aura, Holy Light, Abolish Magic.<br>Moneybag  •  125 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 35  •  Cast range 530
- **Rank 4.** Create a treasury for 45s. It produces a Moneybag every 3s. Each lasts 16s and explodes for 100 damage on death.<br>Pocket Factory  •  750 HP, 0 armor, no basic attack. Brilliance Aura, Holy Light, Abolish Magic.<br>Moneybag  •  125 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 30  •  Cast range 545
- **Rank 5.** Create a treasury for 47s. It produces a Moneybag every 2.75s. Each lasts 16s and explodes for 150 damage on death.<br>Pocket Factory  •  900 HP, 0 armor, no basic attack. Flaming Lasso, Holy Light, Abolish Magic, Brilliance Aura.<br>Moneybag  •  200 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 30  •  Cast range 560
- **Rank 6.** Create a treasury for 50s. It produces a Moneybag every 2.25s. Each lasts 17s and explodes for 150 damage on death.<br>Pocket Factory  •  900 HP, 0 armor, no basic attack. Flaming Lasso, Holy Light, Abolish Magic, Brilliance Aura.<br>Moneybag  •  200 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 200  •  Cooldown (s) 30  •  Cast range 575

#### Portal (A0OH)

- **Rank 1.** Open a portal for 25s. It produces a troll every 3s. Each troll lasts 20s.<br>Portal  •  1200 HP, 3 armor, no basic attack. Unholy Aura.<br>Dark Troll  •  500 HP, 0 armor, 32–40 normal damage every 1s at range 500. Spell Immunity, Berserk.<br>Mana 175  •  Cooldown (s) 200  •  Cast range 300
- **Rank 2.** Open a portal for 30s. It produces a troll every 2.75s. Each troll lasts 23s.<br>Portal  •  2000 HP, 4 armor, no basic attack. Unholy Aura.<br>Dark Troll  •  650 HP, 1 armor, 43–64 normal damage every 0.9s at range 550. Berserk, Spell Immunity.<br>Mana 175  •  Cooldown (s) 190  •  Cast range 300
- **Rank 3.** Open a portal for 35s. It produces a troll every 2.75s. Each troll lasts 25s.<br>Portal  •  2500 HP, 5 armor, no basic attack. Unholy Aura.<br>Dark Troll  •  800 HP, 3 armor, 53–77 normal damage every 0.9s at range 600. Spell Immunity, Berserk.<br>Mana 175  •  Cooldown (s) 180  •  Cast range 300

#### Black Arrow (ANba)

- **Rank 1.** Add 5 attack damage. If an eligible target dies within 4s, raise 1 minions for 15s.<br>Skeleton Warrior  •  500 HP, 0 armor, 17–20 normal damage every 1.2s at range 125. Plate Armor.<br>Mana 7  •  Cast range 1300
- **Rank 2.** Add 10 attack damage. If an eligible target dies within 4s, raise 1 minions for 20s.<br>Skeleton Warrior  •  650 HP, 0 armor, 26–29 normal damage every 1.2s at range 140. Plate Armor.<br>Mana 7  •  Cast range 1300
- **Rank 3.** Add 20 attack damage. If an eligible target dies within 5s, raise 2 minions for 20s.<br>Skeleton Warrior  •  750 HP, 1 armor, 35–38 normal damage every 1.2s at range 150. Evasion, Plate Armor, Spell Damage Reduction, Spell Resistance.<br>Mana 6  •  Cast range 1300
- **Rank 4.** Add 25 attack damage. If an eligible target dies within 5s, raise 2 minions for 20s.<br>Skeleton Warrior  •  800 HP, 2 armor, 41–44 normal damage every 1.2s at range 175. Evasion, Plate Armor, Spell Damage Reduction, Spell Resistance.<br>Mana 5  •  Cast range 1300
- **Rank 5.** Add 30 attack damage. If an eligible target dies within 5s, raise 2 minions for 25s.<br>Skeleton Warrior  •  950 HP, 3 armor, 48–51 normal damage every 1.2s at range 200. Evasion, Unholy Frenzy, Plate Armor, Spell Damage Reduction, Spell Resistance.<br>Mana 5  •  Cast range 1300
- **Rank 6.** Add 50 attack damage. If an eligible target dies within 5s, raise 2 minions for 30s.<br>Skeleton Warrior  •  1100 HP, 5 armor, 56–59 normal damage every 1.1s at range 225. Evasion, Unholy Frenzy, Plate Armor, Spell Damage Reduction, Spell Resistance.<br>Mana 5  •  Cast range 1300

#### Locust Swarm (AUls)

- **Rank 1.** Release 32 locusts for 25s. Up to 22 may attack a single target. Each returns health equal to 400% of the damage it deals. Radius 800.<br>Locust  •  65 HP, 0 armor, 26–27 spell damage every 0.7s at range 10.<br>Mana 150  •  Cooldown (s) 180
- **Rank 2.** Release 35 locusts for 25s. Up to 25 may attack a single target. Each returns health equal to 400% of the damage it deals. Radius 825.<br>Locust  •  65 HP, 0 armor, 33–34 spell damage every 1s at range 10.<br>Mana 200  •  Cooldown (s) 180
- **Rank 3.** Release 40 locusts for 25s. Up to 35 may attack a single target. Each returns health equal to 400% of the damage it deals. Radius 850.<br>Locust  •  65 HP, 0 armor, 39–40 spell damage every 1s at range 10.<br>Mana 225  •  Cooldown (s) 180

#### Murder (A0KT)

- **Rank 1.** Release 25 crows for 15s. Up to 14 may attack a single target. Each returns health equal to 200% of the damage it deals. Radius 850.<br>Crow  •  65 HP, 0 armor, 36–37 spell damage every 0.7s at range 50.<br>Mana 150  •  Cooldown (s) 260
- **Rank 2.** Release 32 crows for 17s. Up to 16 may attack a single target. Each returns health equal to 220% of the damage it deals. Radius 875.<br>Crow  •  65 HP, 0 armor, 46–47 spell damage every 0.7s at range 50.<br>Mana 175  •  Cooldown (s) 260
- **Rank 3.** Release 38 crows for 20s. Up to 20 may attack a single target. Each returns health equal to 275% of the damage it deals. Radius 900.<br>Crow  •  65 HP, 0 armor, 63–64 spell damage every 0.7s at range 50.<br>Mana 200  •  Cooldown (s) 260

### FFA

Installed map SHA256 `7bfa52f15f9e45e30b09ffd1ff0450e26ee5f0a6622e5fa2788391a376350ff1`.

#### Tentacles (A0E0)

- **Rank 1.** Summons 3 tentacles for 12 seconds. After 0.5 seconds all of your tentacles of this type have 1000/1000 HP, 7 armor, 50–58 attack damage. Mass Entangling Roots uses rank 1. Attack range 750, interval 1.2s. Also has Hardened Skin, Slow Poison and Spell Immunity.<br>Mana 200  •  Cooldown (s) 260  •  Cast range 500
- **Rank 2.** Summons 3 tentacles for 14 seconds. After 0.5 seconds all of your tentacles of this type have 1500/1500 HP, 12 armor, 75–80 attack damage. Mass Entangling Roots uses rank 2. Attack range 750, interval 1.2s. Also has Hardened Skin, Slow Poison and Spell Immunity.<br>Mana 225  •  Cooldown (s) 260  •  Cast range 500
- **Rank 3.** Summons 3 tentacles for 16 seconds. After 0.5 seconds all of your tentacles of this type have 2000/2000 HP, 15 armor, 81–91 attack damage. Mass Entangling Roots uses rank 3. Attack range 750, interval 1.2s. Also has Hardened Skin, Slow Poison and Spell Immunity.<br>Mana 250  •  Cooldown (s) 260  •  Cast range 500

#### Soul Link (A078)

- **Rank 1.** Summons a spirit for 90 seconds. After 0.5 seconds the caster is set to 10% life. All of your Soul Link spirits are set to 2250/2500 HP, 20 armor, 52–68 attack damage and 500 mana. Their granted combat abilities use rank 1. Mana 300  •  Cooldown (s) 220  •  Cast range 800
- **Rank 2.** Summons a spirit for 90 seconds. After 0.5 seconds the caster is set to 10% life. All of your Soul Link spirits are set to 3000/3500 HP, 25 armor, 68–95 attack damage and 600 mana. Their granted combat abilities use rank 2. Mana 350  •  Cooldown (s) 210  •  Cast range 800
- **Rank 3.** Summons a spirit for 90 seconds. After 0.5 seconds the caster is set to 10% life. All of your Soul Link spirits are set to 4000/4000 HP, 30 armor, 102–141 attack damage and 750 mana. Their granted combat abilities use rank 3. Mana 400  •  Cooldown (s) 200  •  Cast range 800

#### Raise Morale (A0HB)

- **Rank 1.** Plants a stationary standard for 60 seconds with 750 HP and 5 armor. Morale Aura gives +3 armor within 900. Its other auras grant +10% movement speed, +15% attack speed, +15% attack damage and +2 HP regeneration per second within 900.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 350
- **Rank 2.** Plants a stationary standard for 60 seconds with 1000 HP and 10 armor. Morale Aura gives +5 armor within 1000. Its other auras grant +15% movement speed, +25% attack speed, +25% attack damage and +3 HP regeneration per second within 1000.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 350
- **Rank 3.** Plants a stationary standard for 60 seconds with 1500 HP and 15 armor. Morale Aura gives +7 armor within 1200. Its other auras grant +20% movement speed, +35% attack speed, +35% attack damage and +4 HP regeneration per second within 1100.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 350

#### Recruit (A0AF)

- **Rank 1.** Recruits 2 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 70  •  Cooldown (s) 10  •  Cast range 800
- **Rank 2.** Recruits 3 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 60  •  Cooldown (s) 10  •  Cast range 800
- **Rank 3.** Recruits 3 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 50  •  Cooldown (s) 9  •  Cast range 800
- **Rank 4.** Recruits 3 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 40  •  Cooldown (s) 8  •  Cast range 800
- **Rank 5.** Recruits 4 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 30  •  Cooldown (s) 8  •  Cast range 800
- **Rank 6.** Recruits 4 copies of a living army troop for 60 seconds. They start at full HP. HP, armor and weapon damage use the troop table and the caster&#x27;s applicable upgrades. Attack dice, attack cooldown and gold bounty use the troop&#x27;s army settings.<br>Mana 20  •  Cooldown (s) 7  •  Cast range 800

#### Summon Skeleton Guards (A0C4)

- **Rank 1.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 700 HP, 1 armor<br>Attack 21–23 normal every 1.4s, range 140<br>Lifetime 60s<br>Movement 330<br>Abilities: Death Pact, Cleaving Attack, Bash<br>Mana 110  •  Cooldown (s) 31<br>After 0.5 seconds, Death Pact is set to rank 1 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 2.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 850 HP, 1 armor<br>Attack 26–28 normal every 1.5s, range 140<br>Lifetime 60s<br>Movement 340<br>Abilities: Death Pact, Cleaving Attack, Bash<br>Mana 110  •  Cooldown (s) 31<br>After 0.5 seconds, Death Pact is set to rank 2 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 3.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 1350 HP, 5 armor<br>Attack 36–38 normal every 1.4s, range 140<br>Lifetime 60s<br>Movement 370<br>Abilities: Plate Armor, Death Pact, Cleaving Attack, Bash<br>Mana 120  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 3 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 4.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 1650 HP, 6 armor<br>Attack 47–57 normal every 1.4s, range 140<br>Lifetime 60s<br>Movement 370<br>Abilities: Plate Armor, Death Pact, Cleaving Attack, Bash<br>Mana 130  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 4 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 5.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 2150 HP, 6 armor<br>Attack 54–64 normal every 1.3s, range 140<br>Lifetime 60s<br>Movement 370<br>Abilities: Plate Armor, Death Pact, Frost Attack, Lion Skin, Cleaving Attack, Bash<br>Mana 140  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 5 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 6.** Summons reinforcements.<br>Skeleton Guard  ×2<br>Each: 3250 HP, 12 armor<br>Attack 92–102 chaos every 1.2s, range 150<br>Lifetime 60s<br>Movement 375<br>Abilities: Plate Armor, Death Pact, Lion Skin, Spell Immunity, Cleaving Attack, Resistant Skin, Bash<br>Mana 150  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 6 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.

#### Summon Skeleton Archers (A0C5)

- **Rank 1.** Summons reinforcements.<br>Skeleton Archer<br>Each: 425 HP, 0 armor<br>Attack 15–17 magic every 1.4s, range 600<br>Lifetime 65s<br>Movement 300<br>Abilities: Death Pact, Feedback<br>Mana 100  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 1 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 2.** Summons reinforcements.<br>Skeleton Archer  ×2<br>Each: 500 HP, 0 armor<br>Attack 22–26 pierce every 1.5s, range 600<br>Lifetime 40s<br>Movement 300<br>Abilities: Orb of Annihilation, Death Pact<br>Mana 100  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 2 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 3.** Summons reinforcements.<br>Skeleton Archer  ×2<br>Each: 650 HP, 2 armor<br>Attack 36–42 pierce every 1.4s, range 700<br>Lifetime 45s<br>Movement 310<br>Abilities: Devour Magic (skeletons), Death Pact, Orb of Annihilation<br>Mana 100  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 3 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 4.** Summons reinforcements.<br>Skeleton Archer  ×2<br>Each: 700 HP, 2 armor<br>Attack 45–51 pierce every 1.4s, range 750<br>Lifetime 45s<br>Movement 320<br>Abilities: Devour Magic (skeletons), Death Pact, Orb of Annihilation<br>Mana 100  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 4 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 5.** Summons reinforcements.<br>Skeleton Archer  ×2<br>Each: 850 HP, 3 armor<br>Attack 54–62 pierce every 1.4s, range 775<br>Lifetime 45s<br>Movement 340<br>Abilities: Devour Magic (skeletons), Death Pact, Orb of Annihilation<br>Mana 125  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 5 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.
- **Rank 6.** Summons reinforcements.<br>Skeleton Archer  ×2<br>Each: 900 HP, 4 armor<br>Attack 70–78 pierce every 1.4s, range 800<br>Lifetime 45s<br>Movement 350<br>Abilities: Devour Magic (skeletons), Death Pact, Orb of Annihilation, Spell Immunity<br>Mana 155  •  Cooldown (s) 30<br>After 0.5 seconds, Death Pact is set to rank 6 on this skeleton. The cast also refreshes Death Pact on units that have it within 800 of the caster, using each unit&#x27;s own stored rank.

#### Duplicate (A0AM)

- **Rank 1.** Creates a duplicate for 20 seconds with 75% of the caster&#x27;s maximum HP (rounded down), the same maximum mana and armor, and full starting HP and mana. Its attack deals the caster&#x27;s base weapon damage plus 6–12 (6d2). Energy Ball and Charge use rank 1.<br>Mana 200  •  Cooldown (s) 240  •  Cast range 800<br>The trigger copies the caster&#x27;s second weapon cooldown to the duplicate&#x27;s second weapon slot.
- **Rank 2.** Creates a duplicate for 25 seconds with 75% of the caster&#x27;s maximum HP (rounded down), the same maximum mana and armor, and full starting HP and mana. Its attack deals the caster&#x27;s base weapon damage plus 6–12 (6d2). Energy Ball and Charge use rank 2.<br>Mana 200  •  Cooldown (s) 220  •  Cast range 800<br>The trigger copies the caster&#x27;s second weapon cooldown to the duplicate&#x27;s second weapon slot.
- **Rank 3.** Creates a duplicate for 25 seconds with 75% of the caster&#x27;s maximum HP (rounded down), the same maximum mana and armor, and full starting HP and mana. Its attack deals the caster&#x27;s base weapon damage plus 6–12 (6d2). Energy Ball and Charge use rank 3.<br>Mana 200  •  Cooldown (s) 200  •  Cast range 800<br>The trigger copies the caster&#x27;s second weapon cooldown to the duplicate&#x27;s second weapon slot.

#### Summon Brewers (A0F2)

- **Rank 1.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 800 HP, 3 armor and 16–19 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 20.<br>Abilities: Cleaving Attack.<br>Mana 75  •  Cooldown (s) 30
- **Rank 2.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 1100 HP, 5 armor and 29–32 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 25.<br>Abilities: Cleaving Attack.<br>Mana 75  •  Cooldown (s) 30
- **Rank 3.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 1700 HP, 6 armor and 45–48 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 30.<br>Abilities: Cleaving Attack, Permanent Immolation, Plate Armor.<br>Mana 75  •  Cooldown (s) 30
- **Rank 4.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 2250 HP, 9 armor and 56–59 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 40.<br>Abilities: Cleaving Attack, Permanent Immolation, Taunt, Plate Armor.<br>Mana 75  •  Cooldown (s) 30
- **Rank 5.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 2850 HP, 10 armor and 73–76 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 50.<br>Abilities: Cleaving Attack, Permanent Immolation, Taunt, Plate Armor.<br>Mana 90  •  Cooldown (s) 30
- **Rank 6.** Summons 2 brewers for 50 seconds. After 0.5 seconds each has 3250 HP, 13 armor and 106–109 attack damage. Primary attack interval 1.3s. Attack range 140. Movement 330. Base gold bounty 60.<br>Abilities: Cleaving Attack, Permanent Immolation, Taunt, Spell Immunity, Plate Armor.<br>Mana 100  •  Cooldown (s) 30

#### Death Ward (A0FD)

- **Rank 1.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 50 HP. Base gold bounty 5.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 550<br>On placement, Thunder Clap deals 5 damage within 450. The ward&#x27;s slow aura reduces movement by 5% and attack speed by 5% within 450.
- **Rank 2.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 100 HP. Base gold bounty 8.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 550<br>On placement, Thunder Clap deals 10 damage within 475. The ward&#x27;s slow aura reduces movement by 10% and attack speed by 10% within 475.
- **Rank 3.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 125 HP. Base gold bounty 12.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 600<br>On placement, Thunder Clap deals 30 damage within 500. The ward&#x27;s slow aura reduces movement by 15% and attack speed by 15% within 500.
- **Rank 4.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 175 HP. Base gold bounty 15.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 650<br>On placement, Thunder Clap deals 40 damage within 525. The ward&#x27;s slow aura reduces movement by 20% and attack speed by 17% within 525.
- **Rank 5.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 200 HP. Base gold bounty 17.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 675<br>On placement, Thunder Clap deals 60 damage within 550. The ward&#x27;s slow aura reduces movement by 25% and attack speed by 20% within 550.
- **Rank 6.** Places an immovable ward that drains nearby enemy non-mechanical units. It lasts 8.5 seconds and has 250 HP. Base gold bounty 20.<br>Mana 75  •  Cooldown (s) 11  •  Cast range 700<br>On placement, Thunder Clap deals 75 damage within 600. The ward&#x27;s slow aura reduces movement by 30% and attack speed by 30% within 600.

#### Reinforcements (A08K)

- **Rank 1.** Summons reinforcements.<br>Marine  ×2<br>Each: 500 HP, 1 armor<br>Attack 23–31 pierce every 1.3s, range 600<br>Lifetime 35s<br>Movement 320<br>Mana 90  •  Cooldown (s) 25<br>These marines have no Throw Grenade ability. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 1.
- **Rank 2.** Summons reinforcements.<br>Marine  ×2<br>Each: 550 HP, 1 armor<br>Attack 39–47 pierce every 1.2s, range 650<br>Lifetime 45s<br>Movement 320<br>Mana 90  •  Cooldown (s) 25<br>These marines have no Throw Grenade ability. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 2.
- **Rank 3.** Summons reinforcements.<br>Marine  ×2<br>Each: 800 HP, 2 armor<br>Attack 50–58 pierce every 1.2s, range 700<br>Lifetime 50s<br>Movement 320<br>Abilities: Throw Grenade, Berserk<br>Mana 95  •  Cooldown (s) 25<br>These marines have rank 3 Throw Grenade. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 3.
- **Rank 4.** Summons reinforcements.<br>Marine  ×2<br>Each: 950 HP, 3 armor<br>Attack 41–49 chaos every 1.3s, range 750<br>Lifetime 50s<br>Movement 320<br>Abilities: Throw Grenade, Berserk<br>Mana 100  •  Cooldown (s) 25<br>These marines have rank 4 Throw Grenade. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 4.
- **Rank 5.** Summons reinforcements.<br>Marine  ×2<br>Each: 1100 HP, 4 armor<br>Attack 49–57 chaos every 1.3s, range 800<br>Lifetime 50s<br>Movement 330<br>Abilities: Throw Grenade, Berserk<br>Mana 110  •  Cooldown (s) 25<br>These marines have rank 5 Throw Grenade. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 5.
- **Rank 6.** Summons reinforcements.<br>Marine  ×2<br>Each: 1300 HP, 5 armor<br>Attack 62–70 chaos every 1.2s, range 850<br>Lifetime 50s<br>Movement 330<br>Abilities: Throw Grenade, Berserk<br>Mana 125  •  Cooldown (s) 25<br>These marines have rank 6 Throw Grenade. After 0.5 seconds, your other summons that already have Throw Grenade are also set to rank 6.

#### Healing Ward (A0B6)

- **Rank 1.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 500
- **Rank 2.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 500
- **Rank 3.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 550
- **Rank 4.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 600
- **Rank 5.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 650
- **Rank 6.** Place a stationary healing ward for 15s. It has 50 HP and heals nearby organic allies for 1.5% of maximum HP per second within 500.<br>Mana 75  •  Cooldown (s) 12  •  Cast range 700

#### Healing Ward (A0M2)

- **Rank 1.** Places a stationary ward with 50 HP and 0 armor for 15 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 11  •  Cast range 500
- **Rank 2.** Places a stationary ward with 50 HP and 0 armor for 17 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 10  •  Cast range 500
- **Rank 3.** Places a stationary ward with 50 HP and 0 armor for 20 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 9  •  Cast range 550
- **Rank 4.** Places a stationary ward with 50 HP and 0 armor for 25 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 8  •  Cast range 600
- **Rank 5.** Places a stationary ward with 50 HP and 0 armor for 30 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 7  •  Cast range 650
- **Rank 6.** Places a stationary ward with 50 HP and 0 armor for 35 seconds. Its aura heals friendly and neutral organic units within 500 for 1.5% of maximum HP per second. Mana 75  •  Cooldown (s) 7  •  Cast range 700

#### Summon Deathwing (A0AY)

- **Rank 1.** Summons Deathwing. After 0.5 seconds its Breath of Fire is set to rank 1 (125 initial damage).<br>Deathwing<br>Each: 1250 HP, 4 armor<br>Attack 57–69 normal every 1.5s, range 600<br>Lifetime 100s<br>Movement 300<br>Abilities: Burning Oil, Breath of Fire, Spell Immunity, Change State<br>Mana 200  •  Cooldown (s) 180<br>After changing form, the owner&#x27;s converted Deathwings have Breath of Fire and Permanent Immolation set to the owner&#x27;s current Deathwing summon rank after 3 seconds.
- **Rank 2.** Summons Deathwing. After 0.5 seconds its Breath of Fire is set to rank 2 (150 initial damage).<br>Greater Deathwing<br>Each: 2250 HP, 8 armor<br>Attack 82–96 normal every 1.4s, range 700<br>Lifetime 100s<br>Movement 340<br>Abilities: Burning Oil, Breath of Fire, Spell Immunity, Change State<br>Mana 225  •  Cooldown (s) 165<br>After changing form, the owner&#x27;s converted Deathwings have Breath of Fire and Permanent Immolation set to the owner&#x27;s current Deathwing summon rank after 3 seconds.
- **Rank 3.** Summons Deathwing. After 0.5 seconds its Breath of Fire is set to rank 3 (200 initial damage).<br>Elder Deathwing<br>Each: 3250 HP, 10 armor<br>Attack 106–112 normal every 1.4s, range 800<br>Lifetime 100s<br>Movement 350<br>Abilities: Burning Oil, Breath of Fire, Spell Immunity, Change State<br>Mana 250  •  Cooldown (s) 155<br>After changing form, the owner&#x27;s converted Deathwings have Breath of Fire and Permanent Immolation set to the owner&#x27;s current Deathwing summon rank after 3 seconds.

#### "Storm, Earth, And Fire" (ANef)

- **Rank 1.** Splits into 3 Storm warriors for 50 seconds. The hero returns if a form survives. Each form has 1250 HP, 8 armor and 52–58 normal attack damage. Attack range 600, interval 1.1s. Abilities: Spell Immunity, Resistant Skin, Feedback, Sphere. Devour Magic range 1000.<br>Mana 200  •  Cooldown (s) 260
- **Rank 2.** Splits into 3 Earth warriors for 50 seconds. The hero returns if a form survives. Each form has 2500 HP, 13 armor and 67–73 hero attack damage. Attack range 250, interval 1.2s. Abilities: Devour Magic, Taunt, Spell Immunity, Permanent Immolation, Pulverize,Pulverize, Resistant Skin. Devour Magic range 900.<br>Mana 200  •  Cooldown (s) 260
- **Rank 3.** Splits into 3 Fire warriors for 50 seconds. The hero returns if a form survives. Each form has 3000 HP, 18 armor and 98–110 hero attack damage. Attack range 300, interval 1.1s. Abilities: Taunt, Devour Magic, Pulverize,Pulverize, Cleaving Attack, Resistant Skin, Permanent Immolation, Spell Immunity. Devour Magic range 900.<br>Mana 200  •  Cooldown (s) 260

#### Terror Wolf (A03F)

- **Rank 1.** Takes wolf form for 60 seconds. The hero returns if a form survives. Each form has 3000 HP, 15 armor and 98–113 chaos attack damage. Attack range 150, interval 1s. Abilities: Blink, Critical Strike, Feedback, Permanent Immolation, Spell Immunity.<br>Cooldown (s) 220
- **Rank 2.** Takes wolf form for 60 seconds. The hero returns if a form survives. Each form has 4000 HP, 20 armor and 131–132 chaos attack damage. Attack range 150, interval 0.9s. Abilities: Blink, Critical Strike, Spell Immunity, Permanent Invisibility.<br>Cooldown (s) 250
- **Rank 3.** Takes wolf form for 60 seconds. The hero returns if a form survives. Each form has 5000 HP, 25 armor and 177–183 chaos attack damage. Attack range 150, interval 0.8s. Abilities: Blink, Spell Immunity, Critical Strike, Cleaving Attack, Permanent Invisibility.<br>Cooldown (s) 280

#### Ancestral Spirit (A0W2)

- **Rank 1.** Takes wolf form for 45 seconds. The hero returns if a form survives. Each form has 2750 HP, 14 armor and 62–70 chaos attack damage. Attack range 150, interval 1s. Abilities: Evasion, Vampiric Aura, Pounce (75 damage, 225 radius), Critical Strike, Spell Immunity, Permanent Immolation.<br>Mana 200  •  Cooldown (s) 290<br><strong>Wolf form · Pounce</strong><br>Leap to the target area. On landing, deal 75 damage to enemies within 225 range and knock them into the air for 1 second.<br>Mana 110  •  Cooldown (s) 10  •  Cast range 450
- **Rank 2.** Takes wolf form for 50 seconds. The hero returns if a form survives. Each form has 3750 HP, 16 armor and 87–95 chaos attack damage. Attack range 150, interval 1s. Abilities: Evasion, Vampiric Aura, Pounce (100 damage, 225 radius), Critical Strike, Spell Immunity, Permanent Immolation.<br>Mana 225  •  Cooldown (s) 290<br><strong>Wolf form · Pounce</strong><br>Leap to the target area. On landing, deal 100 damage to enemies within 225 range and knock them into the air for 1 second.<br>Mana 150  •  Cooldown (s) 9  •  Cast range 650
- **Rank 3.** Takes wolf form for 60 seconds. The hero returns if a form survives. Each form has 4750 HP, 18 armor and 138–159 chaos attack damage. Attack range 175, interval 0.9s. Abilities: Evasion, Vampiric Aura, Pounce (175 damage, 225 radius), Critical Strike, Spell Immunity, Permanent Immolation.<br>Mana 250  •  Cooldown (s) 290<br><strong>Wolf form · Pounce</strong><br>Leap to the target area. On landing, deal 175 damage to enemies within 225 range and knock them into the air for 1 second.<br>Mana 175  •  Cooldown (s) 8  •  Cast range 800

#### Healing Ward (Aw7h)

- **Rank 1.** Places a ward that heals nearby friendly and neutral organic units for 1% of their maximum HP per second within 500 range.<br>Lasts 15 seconds.<br>Mana 75   Cooldown 11s   Cast range 500<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 15s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 11  •  Cast range 500
- **Rank 2.** Places a ward that heals nearby friendly and neutral organic units for 1.5% of their maximum HP per second within 500 range.<br>Lasts 17 seconds.<br>Mana 75   Cooldown 10s   Cast range 500<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 17s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 10  •  Cast range 500
- **Rank 3.** Places a ward that heals nearby friendly and neutral organic units for 3% of their maximum HP per second within 500 range.<br>Lasts 20 seconds.<br>Mana 75   Cooldown 9s   Cast range 550<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 20s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 9  •  Cast range 550
- **Rank 4.** Places a ward that heals nearby friendly and neutral organic units for 3.8% of their maximum HP per second within 500 range.<br>Lasts 25 seconds.<br>Mana 75   Cooldown 8s   Cast range 600<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 25s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 8  •  Cast range 600
- **Rank 5.** Places a ward that heals nearby friendly and neutral organic units for 4.5% of their maximum HP per second within 500 range.<br>Lasts 30 seconds.<br>Mana 75   Cooldown 7s   Cast range 650<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 30s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 7  •  Cast range 650
- **Rank 6.** Places a ward that heals nearby friendly and neutral organic units for 5% of their maximum HP per second within 500 range.<br>Lasts 35 seconds.<br>Mana 75   Cooldown 7s   Cast range 700<br>Healing Ward<br>Each: 50 HP, 0 armor<br>Lifetime 35s<br>Abilities: Healing Ward Aura<br>Mana 75  •  Cooldown (s) 7  •  Cast range 700

#### Serpent Ward (Aw7z)

- **Rank 1.** Summons 2 stationary, spell-immune Serpent Wards. Each deals 26-28 piercing damage per attack.<br>Lasts 20 seconds.<br>Mana 75   Cooldown 11s   Cast range 500<br>Serpent Ward  ×2<br>Each: 75 HP, 0 armor<br>Attack 26–28 pierce every 1.5s, range 600<br>Lifetime 20s<br>Abilities: Spell Immunity<br>Mana 75  •  Cooldown (s) 11  •  Cast range 500
- **Rank 2.** Summons 3 stationary, spell-immune Serpent Wards. Each deals 26-28 piercing damage per attack.<br>Lasts 22.5 seconds.<br>Mana 75   Cooldown 10s   Cast range 525<br>Serpent Ward  ×3<br>Each: 75 HP, 0 armor<br>Attack 26–28 pierce every 1.5s, range 600<br>Lifetime 22.5s<br>Abilities: Spell Immunity<br>Mana 75  •  Cooldown (s) 10  •  Cast range 525
- **Rank 3.** Summons 2 stationary, spell-immune Serpent Wards. Each deals 51-56 piercing damage per attack. Attacks apply Slow Poison.<br>Lasts 25 seconds.<br>Mana 75   Cooldown 9s   Cast range 550<br>Serpent Ward  ×2<br>Each: 150 HP, 1 armor<br>Attack 51–56 pierce every 1.3s, range 725<br>Lifetime 25s<br>Abilities: Slow Poison, Spell Immunity<br>Mana 75  •  Cooldown (s) 9  •  Cast range 550
- **Rank 4.** Summons 3 stationary, spell-immune Serpent Wards. Each deals 61-65 piercing damage per attack. Attacks apply Slow Poison.<br>Lasts 25 seconds.<br>Mana 75   Cooldown 8s   Cast range 575<br>Serpent Ward  ×3<br>Each: 175 HP, 2 armor<br>Attack 61–65 pierce every 1.3s, range 750<br>Lifetime 25s<br>Abilities: Slow Poison, Spell Immunity<br>Mana 75  •  Cooldown (s) 8  •  Cast range 575
- **Rank 5.** Summons 3 stationary, spell-immune Serpent Wards. Each deals 71-76 piercing damage per attack. Attacks apply Slow Poison.<br>Lasts 25 seconds.<br>Mana 75   Cooldown 7s   Cast range 600<br>Serpent Ward  ×3<br>Each: 225 HP, 2 armor<br>Attack 71–76 pierce every 1.3s, range 800<br>Lifetime 25s<br>Abilities: Slow Poison, Spell Immunity<br>Mana 75  •  Cooldown (s) 7  •  Cast range 600
- **Rank 6.** Summons 4 stationary, spell-immune Serpent Wards. Each deals 71-76 piercing damage per attack. Attacks apply Slow Poison.<br>Lasts 30 seconds.<br>Mana 75   Cooldown 6s   Cast range 650<br>Serpent Ward  ×4<br>Each: 225 HP, 2 armor<br>Attack 71–76 pierce every 1.3s, range 800<br>Lifetime 30s<br>Abilities: Slow Poison, Spell Immunity<br>Mana 75  •  Cooldown (s) 6  •  Cast range 650

#### Sentry Ward (Aw7x)

- **Rank 1.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 10 seconds.<br>Mana 75   Cooldown 30s   Cast range 400<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 10s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 75  •  Cooldown (s) 30  •  Cast range 400
- **Rank 2.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 12 seconds.<br>Mana 75   Cooldown 25s   Cast range 400<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 12s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 75  •  Cooldown (s) 25  •  Cast range 400
- **Rank 3.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 15 seconds.<br>Mana 60   Cooldown 20s   Cast range 500<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 15s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 60  •  Cooldown (s) 20  •  Cast range 500
- **Rank 4.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 20 seconds.<br>Mana 60   Cooldown 18s   Cast range 600<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 20s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 60  •  Cooldown (s) 18  •  Cast range 600
- **Rank 5.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 25 seconds.<br>Mana 50   Cooldown 15s   Cast range 650<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 25s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 50  •  Cooldown (s) 15  •  Cast range 650
- **Rank 6.** Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.<br>Lasts 30 seconds.<br>Mana 45   Cooldown 10s   Cast range 700<br>Sentry Ward<br>Each: 60 HP, 0 armor<br>Lifetime 30s<br>Abilities: Detector, Ghost, Toss Immune<br>Mana 45  •  Cooldown (s) 10  •  Cast range 700

#### Prison Cell (A0GL)

- **Rank 1.** Creates four prison walls with 400 HP each for 6 seconds. Terrain and buildings can leave gaps. Trapped units in Death and Decay lose 4% of maximum life per second.<br>Mana 150  •  Cooldown (s) 300  •  Cast range 700
- **Rank 2.** Creates four prison walls with 500 HP each for 6.5 seconds. Terrain and buildings can leave gaps. Trapped units in Death and Decay lose 5% of maximum life per second.<br>Mana 150  •  Cooldown (s) 300  •  Cast range 700
- **Rank 3.** Creates four prison walls with 700 HP each for 7 seconds. Terrain and buildings can leave gaps. Trapped units in Death and Decay lose 6% of maximum life per second.<br>Mana 150  •  Cooldown (s) 300  •  Cast range 700

#### Mystical Bomb (A04C)

- **Rank 1.** Create an invisible bomb that can be detonated at a later point dealing damage and stunning enemy units around it.<br>Level 1 - AoE: 350 | DMG: 250 | Stun: 1s (0.5s)<br>Maximum of 2 bombs placed at once.<br>Mana 150  •  Cooldown (s) 160<br>The planted bomb has 500 HP and 1 armor.
- **Rank 2.** Create an invisible bomb that can be detonated at a later point dealing damage and stunning enemy units around it.<br>Level 2 - AoE: 375 | DMG: 300 | Stun: 1.5 (1s)<br>Maximum of 2 bombs placed at once.<br>Mana 175  •  Cooldown (s) 150<br>The planted bomb has 750 HP and 2 armor.
- **Rank 3.** Create an invisible bomb that can be detonated at a later point dealing damage and stunning enemy units around it.<br>Level 3 - AoE: 400 | DMG: 500 | Stun: 2 (1.5s)<br>Maximum of 2 bombs placed at once.<br>Mana 200  •  Cooldown (s) 140<br>The planted bomb has 1000 HP and 3 armor.

#### Scout (AEst)

- **Rank 1.** Summons 2 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×2<br>Each: 500 HP, 0 armor<br>Lifetime 33s<br>Movement 400<br>Abilities: Mana Burn, True Sight<br>Mana 100  •  Cooldown (s) 20<br>After 0.5 seconds the owl gains rank 1 Purge.
- **Rank 2.** Summons 2 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×2<br>Each: 300 HP, 0 armor<br>Attack 28–37 pierce every 1.2s, range 450<br>Lifetime 33s<br>Movement 340<br>Abilities: Mana Burn, True Sight<br>Mana 100  •  Cooldown (s) 20<br>After 0.5 seconds the owl gains rank 2 Purge.
- **Rank 3.** Summons 3 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×3<br>Each: 575 HP, 0 armor<br>Attack 42–51 pierce every 1.2s, range 550<br>Lifetime 33s<br>Movement 500<br>Abilities: Mana Burn, True Sight<br>Mana 125  •  Cooldown (s) 20<br>After 0.5 seconds the owl gains rank 3 Purge.
- **Rank 4.** Summons 3 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×3<br>Each: 600 HP, 0 armor<br>Attack 45–54 pierce every 1.2s, range 600<br>Lifetime 33s<br>Movement 500<br>Abilities: Mana Burn, True Sight<br>Mana 125  •  Cooldown (s) 20<br>After 0.5 seconds the owl gains rank 4 Purge.
- **Rank 5.** Summons 3 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×3<br>Each: 675 HP, 0 armor<br>Attack 58–67 pierce every 1.2s, range 650<br>Lifetime 33s<br>Movement 500<br>Abilities: Mana Burn, True Sight<br>Mana 125  •  Cooldown (s) 18<br>After 0.5 seconds the owl gains rank 5 Purge.
- **Rank 6.** Summons 3 Owl Scouts, which can cast Mana Burn.<br>Owl Scout  ×3<br>Each: 775 HP, 1 armor<br>Attack 68–77 pierce every 1.2s, range 700<br>Lifetime 33s<br>Movement 500<br>Abilities: Mana Burn, True Sight<br>Mana 125  •  Cooldown (s) 18<br>After 0.5 seconds the owl gains rank 6 Purge.

#### Summon Elemental Dragons (A09D)

- **Rank 1.** Summon one fire dragon and one frost dragon for 40s.<br>Red Dragon Whelp  •  340 HP, 1 armor, no basic attack. Inner Fire.<br>Blue Dragon Whelp  •  340 HP, 1 armor, no basic attack. Frost Armor.<br>Mana 100  •  Cooldown (s) 35
- **Rank 2.** Summon one fire dragon and one frost dragon for 40s.<br>Red Dragon Whelp  •  500 HP, 1 armor, 26–27 pierce damage every 1.2s at range 400. Incinerate, Inner Fire.<br>Blue Dragon Whelp  •  500 HP, 1 armor, 23–24 pierce damage every 1.1s at range 400. Frost Armor, Frost Breath.<br>Mana 100  •  Cooldown (s) 35
- **Rank 3.** Summon one fire dragon and one frost dragon for 40s.<br>Red Drake  •  750 HP, 2 armor, 37–43 normal damage every 1.1s at range 600. Incinerate, Spell Resistance, Inner Fire.<br>Blue Drake  •  750 HP, 2 armor, 43–51 normal damage every 1.1s at range 600. Spell Resistance, Frost Armor, Frost Breath.<br>Mana 100  •  Cooldown (s) 35
- **Rank 4.** Summon one fire dragon and one frost dragon for 40s.<br>Red Drake  •  900 HP, 3 armor, 44–50 normal damage every 1.1s at range 650. Spell Resistance, Inner Fire, Incinerate.<br>Blue Drake  •  950 HP, 3 armor, 38–44 normal damage every 1.1s at range 650. Frost Breath, Spell Resistance, Frost Armor.<br>Mana 125  •  Cooldown (s) 35
- **Rank 5.** Summon one fire dragon and one frost dragon for 40s.<br>Red Dragon  •  1200 HP, 3 armor, 49–55 chaos damage every 1.2s at range 700. Incinerate, Spell Resistance, Inner Fire.<br>Blue Dragon  •  1200 HP, 5 armor, 52–58 chaos damage every 1.1s at range 700. Frost Breath, Spell Resistance, Frost Armor.<br>Mana 125  •  Cooldown (s) 35
- **Rank 6.** Summon one fire dragon and one frost dragon for 40s.<br>Red Dragon  •  1300 HP, 4 armor, 78–90 chaos damage every 1.1s at range 750. Spell Immunity, Inner Fire, Incinerate.<br>Blue Dragon  •  1300 HP, 6 armor, 73–85 chaos damage every 1.1s at range 750. Spell Immunity, Frost Armor, Frost Breath.<br>Mana 150  •  Cooldown (s) 35

#### Spiderling Swarm (A0NF)

- **Rank 1.** Web enemies within 200 for 4s (2.5s on heroes). Summon 5 spiderlings for 9s.<br>Spiderling  •  800 HP, 5 armor, 35–41 normal damage every 1s at range 150. Cleaving Attack, Spell Immunity, Evasion, Slow Poison.<br>Mana 150  •  Cooldown (s) 220  •  Cast range 750
- **Rank 2.** Web enemies within 225 for 5s (3s on heroes). Summon 6 spiderlings for 11s.<br>Spiderling  •  900 HP, 7 armor, 42–54 normal damage every 1s at range 150. Cleaving Attack, Spell Immunity, Evasion, Slow Poison.<br>Mana 175  •  Cooldown (s) 210  •  Cast range 800
- **Rank 3.** Web enemies within 250 for 6s (4s on heroes). Summon 7 spiderlings for 14s.<br>Spiderling  •  1000 HP, 15 armor, 44–56 normal damage every 1.1s at range 150. Cleaving Attack, Spell Immunity, Evasion, Slow Poison.<br>Mana 200  •  Cooldown (s) 200  •  Cast range 850

#### Doom (ANdo)

- **Rank 1.** Doom an eligible non-hero enemy. It cannot cast spells and takes 75 damage per second. Doom cannot be dispelled. Its death summons 2 demons for 65s.<br>Doom Guard  •  2750 HP, 11 armor, 47–61 chaos damage every 1.2s at range 400. Spiked Carapace, Death Coil, War Stomp, Resistant Skin, Cleaving Attack.<br>Mana 150  •  Cooldown (s) 220  •  Cast range 700
- **Rank 2.** Doom an eligible non-hero enemy. It cannot cast spells and takes 75 damage per second. Doom cannot be dispelled. Its death summons 2 demons for 65s.<br>Doom King  •  3700 HP, 17 armor, 76–83 chaos damage every 1.15s at range 500. War Stomp, Resistant Skin, Cleaving Attack, Death Coil, Spiked Carapace.<br>Mana 150  •  Cooldown (s) 220  •  Cast range 750
- **Rank 3.** Doom an eligible non-hero enemy. It cannot cast spells and takes 75 damage per second. Doom cannot be dispelled. Its death summons 2 demons for 65s.<br>Doom Lord  •  4200 HP, 20 armor, 121–128 chaos damage every 1.15s at range 600. War Stomp, Resistant Skin, Death Coil, Spiked Carapace, Cleaving Attack.<br>Mana 150  •  Cooldown (s) 220  •  Cast range 800

#### Summon Lava Spawn (ANlm)

- **Rank 1.** Summon 1 Lava Spawn for 60s. A spawn can split after 17 attacks. Generation limit 2.<br>Lava Spawn  •  700 HP, 2 armor, 13–34 magic damage every 1.4s at range 300.<br>Mana 100  •  Cooldown (s) 25
- **Rank 2.** Summon 2 Lava Spawn for 60s. A spawn can split after 17 attacks. Generation limit 3.<br>Lava Spawn  •  750 HP, 2 armor, 20–43 pierce damage every 1.4s at range 500.<br>Mana 100  •  Cooldown (s) 25
- **Rank 3.** Summon 2 Lava Spawn for 60s. A spawn can split after 17 attacks. Generation limit 3.<br>Lava Spawn  •  900 HP, 3 armor, 46–52 pierce damage every 1.2s at range 675.<br>Mana 100  •  Cooldown (s) 25
- **Rank 4.** Summon 2 Lava Spawn for 60s. A spawn can split after 18 attacks. Generation limit 3.<br>Lava Spawn  •  1200 HP, 3 armor, 63–69 pierce damage every 1.2s at range 725. Incinerate.<br>Mana 100  •  Cooldown (s) 35
- **Rank 5.** Summon 3 Lava Spawn for 55s. A spawn can split after 18 attacks. Generation limit 3.<br>Lava Spawn  •  1200 HP, 3 armor, 63–69 pierce damage every 1.2s at range 725. Incinerate.<br>Mana 100  •  Cooldown (s) 35
- **Rank 6.** Summon 2 Lava Spawn for 55s. A spawn can split after 18 attacks. Generation limit 3.<br>Lava Spawn  •  1250 HP, 4 armor, 68–77 normal damage every 1.2s at range 750. Spell Immunity, Incinerate.<br>Mana 150  •  Cooldown (s) 35

#### Inferno (AUin)

- **Rank 1.** Summon a fiery Infernal for 160s. The impact deals 75 damage within 275. Stuns units for 2s and heroes for 1.5s.<br>Infernal  •  2500 HP, 15 armor, 49–60 chaos damage every 1.2s at range 100. Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 175  •  Cooldown (s) 180  •  Cast range 900
- **Rank 2.** Summon a fiery Infernal for 160s. The impact deals 150 damage within 325. Stuns units for 2.5s and heroes for 2s.<br>Infernal  •  3250 HP, 7 armor, 76–87 chaos damage every 1.2s at range 130. Cleaving Attack, Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 185  •  Cooldown (s) 180  •  Cast range 900
- **Rank 3.** Summon a fiery Infernal for 160s. The impact deals 175 damage within 375. Stuns units for 3s and heroes for 2.5s.<br>Infernal  •  4000 HP, 12 armor, 101–112 chaos damage every 1.2s at range 130. Cleaving Attack, Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 200  •  Cooldown (s) 180  •  Cast range 900

#### Inferno (A0HT)

- **Rank 1.** Summon a fiery Infernal for 180s. The impact deals 50 damage within 250. Stuns units for 2s and heroes for 1.5s.<br>Infernal  •  2500 HP, 15 armor, 49–60 chaos damage every 1.2s at range 100. Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 175  •  Cooldown (s) 200  •  Cast range 900
- **Rank 2.** Summon a fiery Infernal for 160s. The impact deals 100 damage within 300. Stuns units for 2s and heroes for 1.75s.<br>Infernal  •  3250 HP, 7 armor, 76–87 chaos damage every 1.2s at range 130. Cleaving Attack, Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 200  •  Cooldown (s) 200  •  Cast range 900
- **Rank 3.** Summon a fiery Infernal for 160s. The impact deals 150 damage within 350. Stuns units for 2s and heroes for 2s.<br>Infernal  •  4000 HP, 12 armor, 101–112 chaos damage every 1.2s at range 130. Cleaving Attack, Spell Immunity, Permanent Immolation, Resistant Skin.<br>Mana 250  •  Cooldown (s) 200  •  Cast range 900

#### Summon Mauroder (A0DK)

- **Rank 1.** Summon a Marauder for 60s. The impact deals 75 damage within 225. Stuns units for 1.5s and heroes for 1.5s.<br>Mauroder  •  1100 HP, 0 armor, 47–53 normal damage every 1.1s at range 650. Spell Immunity.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 900
- **Rank 2.** Summon a Marauder for 80s. The impact deals 150 damage within 275. Stuns units for 2s and heroes for 2s.<br>Mauroder  •  1500 HP, 5 armor, 56–57 normal damage every 1.1s at range 750. Spell Immunity.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 900
- **Rank 3.** Summon a Marauder for 90s. The impact deals 200 damage within 300. Stuns units for 2.5s and heroes for 2.5s.<br>Mauroder  •  2500 HP, 10 armor, 77–81 normal damage every 1.1s at range 800. Spell Immunity.<br>Mana 150  •  Cooldown (s) 180  •  Cast range 900

#### Pocket Factory (ANs1)

- **Rank 1.** Create a factory for 40s. It produces a Clockwerk Goblin every 3.5s. Each lasts 15s and explodes for 75 damage on death.<br>Pocket Factory  •  300 HP, 0 armor, no basic attack.<br>Clockwerk Goblin  •  50 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 125  •  Cooldown (s) 35  •  Cast range 500
- **Rank 2.** Create a factory for 41s. It produces a Clockwerk Goblin every 3.5s. Each lasts 15s and explodes for 75 damage on death.<br>Pocket Factory  •  400 HP, 2 armor, no basic attack.<br>Clockwerk Goblin  •  50 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 125  •  Cooldown (s) 35  •  Cast range 515
- **Rank 3.** Create a factory for 42s. It produces a Clockwerk Goblin every 3.2s. Each lasts 15s and explodes for 130 damage on death.<br>Pocket Factory  •  450 HP, 0 armor, no basic attack.<br>Clockwerk Goblin  •  75 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 125  •  Cooldown (s) 35  •  Cast range 530
- **Rank 4.** Create a factory for 43s. It produces a Clockwerk Goblin every 3s. Each lasts 15s and explodes for 130 damage on death.<br>Pocket Factory  •  750 HP, 0 armor, no basic attack.<br>Clockwerk Goblin  •  75 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 135  •  Cooldown (s) 35  •  Cast range 545
- **Rank 5.** Create a factory for 44s. It produces a Clockwerk Goblin every 2.75s. Each lasts 16s and explodes for 170 damage on death.<br>Pocket Factory  •  900 HP, 0 armor, no basic attack.<br>Clockwerk Goblin  •  75 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 145  •  Cooldown (s) 35  •  Cast range 560
- **Rank 6.** Create a factory for 50s. It produces a Clockwerk Goblin every 2.5s. Each lasts 17s and explodes for 170 damage on death.<br>Pocket Factory  •  900 HP, 0 armor, no basic attack.<br>Clockwerk Goblin  •  75 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 30  •  Cast range 575

#### Student Debt (ANs2)

- **Rank 1.** Create a treasury for 40s. It produces a Moneybag every 3.5s. Each lasts 13s and explodes for 75 damage on death.<br>Pocket Factory  •  300 HP, 0 armor, no basic attack. Holy Light.<br>Moneybag  •  125 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 25  •  Cast range 500
- **Rank 2.** Create a treasury for 40s. It produces a Moneybag every 3.5s. Each lasts 14s and explodes for 75 damage on death.<br>Pocket Factory  •  400 HP, 2 armor, no basic attack. Holy Light, Abolish Magic.<br>Moneybag  •  125 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 35  •  Cast range 515
- **Rank 3.** Create a treasury for 42s. It produces a Moneybag every 3.2s. Each lasts 15s and explodes for 100 damage on death.<br>Pocket Factory  •  450 HP, 0 armor, no basic attack. Brilliance Aura, Holy Light, Abolish Magic.<br>Moneybag  •  125 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 35  •  Cast range 530
- **Rank 4.** Create a treasury for 45s. It produces a Moneybag every 3s. Each lasts 16s and explodes for 100 damage on death.<br>Pocket Factory  •  750 HP, 0 armor, no basic attack. Brilliance Aura, Holy Light, Abolish Magic.<br>Moneybag  •  125 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 30  •  Cast range 545
- **Rank 5.** Create a treasury for 47s. It produces a Moneybag every 2.75s. Each lasts 16s and explodes for 150 damage on death.<br>Pocket Factory  •  900 HP, 0 armor, no basic attack. Flaming Lasso, Holy Light, Abolish Magic, Brilliance Aura.<br>Moneybag  •  200 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 150  •  Cooldown (s) 30  •  Cast range 560
- **Rank 6.** Create a treasury for 50s. It produces a Moneybag every 2.25s. Each lasts 17s and explodes for 150 damage on death.<br>Pocket Factory  •  900 HP, 0 armor, no basic attack. Flaming Lasso, Holy Light, Abolish Magic, Brilliance Aura.<br>Moneybag  •  200 HP, 1 armor, 8–9 normal damage every 1s at range 90. Kaboom.<br>Mana 200  •  Cooldown (s) 30  •  Cast range 575

#### Portal (A0OH)

- **Rank 1.** Open a portal for 25s. It produces a troll every 3s. Each troll lasts 20s.<br>Portal  •  1200 HP, 3 armor, no basic attack. Unholy Aura.<br>Dark Troll  •  500 HP, 0 armor, 32–40 normal damage every 1s at range 500. Spell Immunity, Berserk.<br>Mana 175  •  Cooldown (s) 200  •  Cast range 300
- **Rank 2.** Open a portal for 30s. It produces a troll every 2.75s. Each troll lasts 23s.<br>Portal  •  2000 HP, 4 armor, no basic attack. Unholy Aura.<br>Dark Troll  •  650 HP, 1 armor, 43–64 normal damage every 0.9s at range 550. Berserk, Spell Immunity.<br>Mana 175  •  Cooldown (s) 190  •  Cast range 300
- **Rank 3.** Open a portal for 35s. It produces a troll every 2.75s. Each troll lasts 25s.<br>Portal  •  2500 HP, 5 armor, no basic attack. Unholy Aura.<br>Dark Troll  •  800 HP, 3 armor, 53–77 normal damage every 0.9s at range 600. Spell Immunity, Berserk.<br>Mana 175  •  Cooldown (s) 180  •  Cast range 300

#### Black Arrow (ANba)

- **Rank 1.** Add 5 attack damage. If an eligible target dies within 4s, raise 1 minions for 15s.<br>Skeleton Warrior  •  500 HP, 0 armor, 17–20 normal damage every 1.2s at range 125. Plate Armor.<br>Mana 7  •  Cast range 1300
- **Rank 2.** Add 10 attack damage. If an eligible target dies within 4s, raise 1 minions for 20s.<br>Skeleton Warrior  •  650 HP, 0 armor, 26–29 normal damage every 1.2s at range 140. Plate Armor.<br>Mana 7  •  Cast range 1300
- **Rank 3.** Add 20 attack damage. If an eligible target dies within 5s, raise 2 minions for 20s.<br>Skeleton Warrior  •  750 HP, 1 armor, 35–38 normal damage every 1.2s at range 150. Evasion, Plate Armor, Spell Damage Reduction, Spell Resistance.<br>Mana 6  •  Cast range 1300
- **Rank 4.** Add 25 attack damage. If an eligible target dies within 5s, raise 2 minions for 20s.<br>Skeleton Warrior  •  800 HP, 2 armor, 41–44 normal damage every 1.2s at range 175. Evasion, Plate Armor, Spell Damage Reduction, Spell Resistance.<br>Mana 5  •  Cast range 1300
- **Rank 5.** Add 30 attack damage. If an eligible target dies within 5s, raise 2 minions for 25s.<br>Skeleton Warrior  •  950 HP, 3 armor, 48–51 normal damage every 1.2s at range 200. Evasion, Unholy Frenzy, Plate Armor, Spell Damage Reduction, Spell Resistance.<br>Mana 5  •  Cast range 1300
- **Rank 6.** Add 50 attack damage. If an eligible target dies within 5s, raise 2 minions for 30s.<br>Skeleton Warrior  •  1100 HP, 5 armor, 56–59 normal damage every 1.1s at range 225. Evasion, Unholy Frenzy, Plate Armor, Spell Damage Reduction, Spell Resistance.<br>Mana 5  •  Cast range 1300

#### Locust Swarm (AUls)

- **Rank 1.** Release 32 locusts for 25s. Up to 22 may attack a single target. Each returns health equal to 400% of the damage it deals. Radius 800.<br>Locust  •  65 HP, 0 armor, 26–27 spell damage every 0.7s at range 10.<br>Mana 150  •  Cooldown (s) 180
- **Rank 2.** Release 35 locusts for 25s. Up to 25 may attack a single target. Each returns health equal to 400% of the damage it deals. Radius 825.<br>Locust  •  65 HP, 0 armor, 33–34 spell damage every 1s at range 10.<br>Mana 200  •  Cooldown (s) 180
- **Rank 3.** Release 40 locusts for 25s. Up to 35 may attack a single target. Each returns health equal to 400% of the damage it deals. Radius 850.<br>Locust  •  65 HP, 0 armor, 39–40 spell damage every 1s at range 10.<br>Mana 225  •  Cooldown (s) 180

#### Murder (A0KT)

- **Rank 1.** Release 25 crows for 15s. Up to 14 may attack a single target. Each returns health equal to 200% of the damage it deals. Radius 850.<br>Crow  •  65 HP, 0 armor, 36–37 spell damage every 0.7s at range 50.<br>Mana 150  •  Cooldown (s) 260
- **Rank 2.** Release 32 crows for 17s. Up to 16 may attack a single target. Each returns health equal to 220% of the damage it deals. Radius 875.<br>Crow  •  65 HP, 0 armor, 46–47 spell damage every 0.7s at range 50.<br>Mana 175  •  Cooldown (s) 260
- **Rank 3.** Release 38 crows for 20s. Up to 20 may attack a single target. Each returns health equal to 275% of the damage it deals. Radius 900.<br>Crow  •  65 HP, 0 armor, 63–64 spell damage every 0.7s at range 50.<br>Mana 200  •  Cooldown (s) 260
