@CptBeefheart42 Please review **leaver gold, hill income and hero selection before going live**. I compared the packed Reforged Footmen 7.10.0-RC3 script (map SHA-256 beginning `2e4ef322561e`) with the updated League Part 1 candidate. These results come from local script simulations with controlled balances and leave events. A multiplayer client test is still needed.

**The download at the top of this draft is still v10.** The results and changes below describe the newer local v13 candidate. Please leave Guardian and the Akama rework out of Part 1. Witch Doctor stays in.

### Gold and leaver cases to repeat

| Scenario | RC3 result | Part 1 fix |
|---|---|---|
| No-Pool, standing leaver base, 1,001 gold, two human allies | Collect emptied the base and paid 500 each | Collection blocked. The full 1,001 stays on the base. |
| Destroy directly with the same balance | 500 + 500, one gold lost | 500 + 501. Final distribution pays the remainder once, including in No-Pool. |
| Collect before the 230-second lock expires | Emptied a 2,000 balance | Keeps all 2,000 until pooling opens. |
| Split after opening with one human and one computer | 1,000 each, so the human lost access to half | The human receives all 2,000. A subsequent 501 also reaches the human. |

Collection and Split check the pooling rules. Eligible recipients must be active human teammates with living bases. Ordinary collection keeps indivisible remainders at the source. Destroy makes a final distribution. The cleanup path pays once, stops reminders for dead bases and disarms the inactive army scan after its grace period. This explains two ways gold can go missing from a player’s perspective. The cause of a particular live match is still unknown.

### Other RC3 findings

- **Hill income.** During simulated tier 2–4 neutral transitions the previous team kept earning. The transition to stage 2 spent another 18 gold. A separate forced income call with an empty team hit division by zero in the Lua simulator. The candidate stops income while neutral and guards empty recipients. Same-team capture preserves ownership and hold time. Allied attacks on an owned hill are blocked.
- **Hill timing.** The fourth timer was not started in RC3. The candidate schedules the next hills 15, 30 and 45 minutes after the first and announces the active rates. Team payout rounds up intentionally, so 9 shared between two eligible players gives 5 each.
- **Draft and repick.** RC3 could redraw the outgoing hero in All Random, consume a repick without a legal replacement, or allow a stale Single Draft offer for an already claimed hero. The candidate checks availability before committing and preserves team limits.
- **Switched troops.** The Naga Summoner setup wrote armor to the alternate Dryad’s slot in RC3. The candidate writes to the colossal table and uses the original troop’s combat settings on every race switch. This also fixes an alternate Archer missing the range upgrade in our earlier League build. All 25 alternate paths were compared at research levels 0, 1 and 3.

### Part 1 balance and scope

- Keep RC3 per-kill unit bounties, dice, late increases, unit XP and hero kill rewards, including flat Chemical Rage. Faster waves still offer more potential income. Catch-up starts with the first level 4 and ends separately at each trailing hero’s level 4.
- Public caps at 10 colossal waves. Private offers 0/1/2/3/4/5/10. Keep 100 starting gold and the 230-second pooling delay. Normal tier costs stay unchanged. Race switching costs 200/250/300/500/1,000. Ring of J33Bus costs 40,000 and Frosty’s Ice Claws give 50% life steal.
- Archer, Banshee and Crypt Fiend every 6.5s. Rifleman, Huntress and Headhunter every 7.25s. Raider and Warlock every 7.5s. Retain RC3 Archer and Huntress attack timing and projectile speeds. Banshee, Wraith and Militia use medium armor. Banshee and Wraith use one magic attack. Militia has only its normal primary attack. Keep Wraith projectile speed 1,800 and backswing 0.15, Berserker cooldown 1.15s and +0.5 HP/s with regeneration, Burning Archer mana 150/150 and 1/s, Cannibalize on both Abominations, faster Talon projectiles and the Fiend movement and projectile buffs.
- Keep Witch Doctor’s ward kit, Cat’s Drunken Haze, Firelord and Shere-Khan nerfs, Jaina’s shorter range, Zeus and Chain Lightning buffs, separate Ravage roots, the Lawyer summon, Scout and Holy Dog Aura corrections, Sniper ultimate costs and Decoy Bomb impact. Restore rank-six Hop minimum to zero and clear the 127 flagged rank-five/six data values across 41 abilities, including the Decoy stun helper. Decoy’s separate landing damage stays 25/50/75/100/125/150 in radius 250.

The local candidate passed 328 simulation checks, JASS compilation and all 14 object round trips. The per-slot RC3 bounty values are preserved, including its alternate Dark Dryad difference and the late bounty differences. Please test an actual human leaving before and after pooling opens, a 1,001-gold Destroy, a computer teammate, a neutral hill transition, an upgraded race switch, and Decoy Bomb at ranks 4–6. Please keep any newer upstream fixes when integrating.