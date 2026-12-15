# Focused simulation results

The compiled 799X script was translated to Lua for the simulation harness. Warcraft engine behaviour still needs a live check.

~~~text
PASS [799x] 799x_legacy_xp :: W rates are 200 at four and 100 at five through 35
PASS [799x] 799x_legacy_xp :: unregistered and illusory heroes do not unlock catch-up
PASS [799x] 799x_legacy_xp :: Public catch-up is per player until that player's own level four
PASS [799x] 799x_legacy_xp :: Inhouse catch-up is per player until that player's own level four
PASS [799x] 799x_w_xp :: Public uses the W tier and Footman tables
PASS [799x] 799x_w_xp :: Inhouse uses the W tier and Footman tables
PASS [799x] 799x_w_xp :: W includes the radius boundary and truncates each integer share
PASS [799x] 799x_w_xp :: the original divisor includes over-level allied heroes and never deducts XP
PASS [799x] 799x_w_xp :: no scripted supplement for allies, missing killers or unrelated units
PASS [799x] 799x_w_xp :: Footman supplement expires at 480 seconds even in Public
PASS [799x] 799x_pub_kill_gold :: ordinary Public gives native bounties and never starts modern rewards
PASS [799x] 799x_pub_kill_gold :: a real enemy kill increments W statistics without a second scripted payout
PASS [799x] 799x_pub_kill_gold :: neutral, friendly and killerless deaths produce no duplicate bounty
PASS [799x] 799x_pub_kill_gold :: W rank bonuses use the victim's team, truncate and pay only once
PASS [799x] 799x_w_bounty :: all 51 W troop bounties retain their base, dice count and sides
PASS [799x] 799x_w_bounty :: all 26 W mode overrides preserve dice and leave the other slots alone
PASS [799x] 799x_w_bounty :: all 18 hero levels and four W hero-specific multipliers
PASS [799x] 799x_w_bounty :: the delayed hero bounty refresh retains the same multipliers
PASS [799x] 799x_w_events :: the first W bounty timer changes exactly the intended 21 bases
PASS [799x] 799x_w_events :: mass and the first Colossal cannot reactivate modern progression
PASS [799x] 799x_w_events :: neutral hill capture pays both living allies and credits the capturer once
PASS [799x] 799x_team_gold :: a computer is never a third recipient, even with a live base
PASS [799x] 799x_team_gold :: a computer base pays once before its troops are cleared
PASS [799x] 799x_team_gold :: cleanup finishes and a departed player stops sharing
PASS [799x] 799x_leaver_gold :: no bar without a leaver
PASS [799x] 799x_leaver_gold :: no bar before pooling opens
PASS [799x] 799x_leaver_gold :: the leaver's team sees the bar, with Auto off
PASS [799x] 799x_leaver_gold :: Split moves the leaver's gold to both allies
PASS [799x] 799x_leaver_gold :: Auto on: green, and the gold follows
PASS [799x] 799x_leaver_gold :: Auto keeps moving new gold
PASS [799x] 799x_leaver_gold :: Auto off: gray, the gold stays
PASS [799x] 799x_leaver_gold :: no building changes owner
PASS [799x] 799x_leaver_gold :: destroying the base still splits the gold and hides the bar
PASS [799x] 799x_leaver_gold :: inherited gold and usage counters in the result file
PASS [799x] 799x_leaver_gold_two :: one bar for the team, never for another team's player
PASS [799x] 799x_leaver_gold_two :: another team's click moves nothing
PASS [799x] 799x_leaver_gold_two :: Split gives both leavers' gold to the last player
PASS [799x] 799x_alchemist_bounty :: Chemical Rage adds the bonus dice to the Alchemist's bounty
PASS [799x] 799x_berserker_regen :: index setup starts exactly one regeneration timer
PASS [799x] 799x_berserker_regen :: only eligible Berserkers gain half a hit point per second
PASS [799x] 799x_mass_at_bases :: before the mass: footmen spawn at their bases, none is held for the centre
PASS [799x] 799x_mass_at_bases :: the centre wall is off in Pub
PASS [799x] 799x_gameend :: elimination, winner and placements
PASS [799x] 799x_gameend :: final stats rows at game end
PASS [799x] 799x_gameend :: format,2 first, gameend last (after the telemetry rows)
PASS [799x-pertav] 799x-pertav_ally_hero_pick :: before the mass: slot 1's and the leaver's taverns are closed, slot 2's stand
PASS [799x-pertav] 799x-pertav_ally_hero_pick :: at the mass start: slot 1's taverns open to pick for slot 2; nothing for the leaver
PASS [799x-pertav] 799x-pertav_ally_hero_pick :: selecting slot 2's tavern selects slot 1's own and says whom a purchase is for
PASS [799x-pertav] 799x-pertav_ally_hero_pick :: the hero is slot 2's and every per-player tavern of the team closes
PASS [799x-pertav] 799x-pertav_mode_priv_ap :: AP taverns stand and sell heroes
PASS [799x-pertav] 799x-pertav_mode_priv_ap :: All Pick: per-player taverns do not apply, a bought hero stays on offer
PASS [799x-pertav] 799x-pertav_mode_priv_ap :: modes row: pub=1 sel=2
PASS [799x-pertav] 799x-pertav_mode_pub :: SD: every player has an own draft tavern with heroes
PASS [799x-pertav] 799x-pertav_mode_pub :: a hero bought at the own tavern: the team's other taverns no longer offer it
PASS [799x-pertav] 799x-pertav_mode_pub :: another player's tavern sells nothing to you
PASS [799x-pertav] 799x-pertav_mode_pub :: modes row: pub=1 sel=3
simulation: 56 passed, 0 failed, 0 known bugs
~~~
