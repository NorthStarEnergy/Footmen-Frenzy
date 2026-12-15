# League simulation results

The compiled map script ran in the project’s Lua simulation. These 41 scenarios cover the requested changes and related modes. The two shared bot and AFK scenarios ran for 799X only. Warcraft III itself was not run.

~~~text
PASS [799x] 799x_spawn_xp :: all 51 final spawn levels match W-RC6
PASS [799x] 799x_same_team_hill :: same-team hill death preserves ownership and the hold counter
PASS [799x] 799x_private_0 :: Public, Private, Tournament menu
PASS [799x] 799x_private_0 :: Private wave count and economy
PASS [799x] 799x_private_1 :: Public, Private, Tournament menu
PASS [799x] 799x_private_1 :: Private wave count and economy
PASS [799x] 799x_private_2 :: Public, Private, Tournament menu
PASS [799x] 799x_private_2 :: Private wave count and economy
PASS [799x] 799x_private_3 :: Public, Private, Tournament menu
PASS [799x] 799x_private_3 :: Private wave count and economy
PASS [799x] 799x_private_4 :: Public, Private, Tournament menu
PASS [799x] 799x_private_4 :: Private wave count and economy
PASS [799x] 799x_private_5 :: Public, Private, Tournament menu
PASS [799x] 799x_private_5 :: Private wave count and economy
PASS [799x] 799x_private_10 :: Public, Private, Tournament menu
PASS [799x] 799x_private_10 :: Private wave count and economy
PASS [799x] 799x_private_11 :: Public, Private, Tournament menu
PASS [799x] 799x_private_11 :: Private wave count and economy
PASS [799x] 799x_private_12 :: Public, Private, Tournament menu
PASS [799x] 799x_private_12 :: Private wave count and economy
PASS [799x] 799x_pro_opening :: Pro, twelve players: the Allies menu's gold trading open
PASS [799x] 799x_pro_opening :: Pro, twelve players: gold trading with allies only
PASS [799x] 799x_pro_opening :: all twelve Pro slots start with 140 gold and no trading timer
PASS [799x] 799x_pro_opening :: F3 sends the original 140 to an ally immediately
PASS [799x] 799x_pro_opening :: Pro, opening -pool: -pool opens the pool dialog
PASS [799x] 799x_pro_opening :: past the former Pro delay: the Allies menu's gold trading open
PASS [799x] 799x_pro_opening :: past the former Pro delay: gold trading with allies only
PASS [799x] 799x_mode_pro :: seven wave choices
PASS [799x] 799x_mode_pro :: Pro vote resolves on timer
PASS [799x] 799x_mode_pro :: the game starts once, with start gold 140
PASS [799x] 799x_mode_pro :: Pro opens immediately for every player
PASS [799x] 799x_mode_pro :: Pro start: the Allies menu's gold trading open
PASS [799x] 799x_mode_pro :: Pro start: gold trading with allies only
PASS [799x] 799x_mode_pro :: Pro start: -pool opens the pool dialog
PASS [799x] 799x_mode_pro :: Pro start: autopool moves the gold to the ally
PASS [799x] 799x_mode_pro :: tied colossal vote defaults to 10 waves
PASS [799x] 799x_mode_pro :: Random Hero is not part of this game
PASS [799x] 799x_mode_pro :: SD taverns stand and sell heroes
PASS [799x] 799x_mode_pro :: Pro: the autopool keeps back the threshold the player set
PASS [799x] 799x_mode_pro :: modes row: colossal=10 inhouse=0 pro=1 pub=1 sel=3
PASS [799x] 799x_mode_pro_5colos :: early-finish: Pro starts immediately once all active humans voted
PASS [799x] 799x_mode_pro_5colos :: the game starts once, with start gold 140
PASS [799x] 799x_mode_pro_5colos :: Pro opens immediately for every player
PASS [799x] 799x_mode_pro_5colos :: Pro start: the Allies menu's gold trading open
PASS [799x] 799x_mode_pro_5colos :: Pro start: gold trading with allies only
PASS [799x] 799x_mode_pro_5colos :: 5 colossal waves selected by vote
PASS [799x] 799x_mode_pro_5colos :: SD taverns stand and sell heroes
PASS [799x] 799x_mode_pro_5colos :: modes row: colossal=5 inhouse=0 pro=1 pub=1 sel=3
PASS [799x] 799x_mode_pub_pool :: early-finish: game starts immediately once all active humans have voted
PASS [799x] 799x_mode_pub_pool :: the game starts once, with start gold 100
PASS [799x] 799x_mode_pub_pool :: ten colossal waves in Pub
PASS [799x] 799x_mode_pub_pool :: SD taverns stand and sell heroes
PASS [799x] 799x_mode_pub_pool :: no-pool: PBI is active
PASS [799x] 799x_mode_pub_pool :: 10 s in: the Allies menu's gold trading locked
PASS [799x] 799x_mode_pub_pool :: 10 s in: -pool is refused
PASS [799x] 799x_mode_pub_pool :: after 245 s: the Allies menu's gold trading locked
PASS [799x] 799x_mode_pub_pool :: after 245 s: -pool is refused
PASS [799x] 799x_mode_pub_pool :: modes row: inhouse=0 pro=0 pub=1 sel=3
PASS [799x] 799x_mode_pub :: all active humans see Vote 1 (Pooling) immediately
PASS [799x] 799x_mode_pub :: fast-track: slot 1 immediately sees Vote 2 (Hero Mode) while others still see Vote 1
PASS [799x] 799x_mode_pub :: game waits for slot 4 until the 10 s timer expires
PASS [799x] 799x_mode_pub :: vote timer starts the game
PASS [799x] 799x_mode_pub :: the game starts once, with start gold 100
PASS [799x] 799x_mode_pub :: ten colossal waves in Pub
PASS [799x] 799x_mode_pub :: SD taverns stand and sell heroes
PASS [799x] 799x_mode_pub :: pooling-enabled: PBI is inactive
PASS [799x] 799x_mode_pub :: 10 s in: the Allies menu's gold trading locked
PASS [799x] 799x_mode_pub :: 10 s in: -pool is refused
PASS [799x] 799x_mode_pub :: after 230 s: the Allies menu's gold trading open
PASS [799x] 799x_mode_pub :: after 230 s: gold trading with allies only
PASS [799x] 799x_mode_pub :: after 230 s: -pool opens the pool dialog
PASS [799x] 799x_mode_pub :: after 230 s: autopool moves the gold to the ally
PASS [799x] 799x_mode_pub :: modes row: colossal=10 inhouse=0 pro=0 pub=1 sel=3
PASS [799x] 799x_mode_priv_sd :: the host is asked about colossals (Off + 1-10)
PASS [799x] 799x_mode_priv_sd :: Private starts immediately in SD after colossals choice (no hero vote)
PASS [799x] 799x_mode_priv_sd :: the game starts once, with start gold 275
PASS [799x] 799x_mode_priv_sd :: Random Hero is not part of this game
PASS [799x] 799x_mode_priv_sd :: SD taverns stand and sell heroes
PASS [799x] 799x_mode_priv_sd :: no towers and no autosend
PASS [799x] 799x_mode_priv_sd :: right after the start: the Allies menu's gold trading open
PASS [799x] 799x_mode_priv_sd :: right after the start: gold trading with allies only
PASS [799x] 799x_mode_priv_sd :: right after the start: -pool opens the pool dialog
PASS [799x] 799x_mode_priv_sd :: right after the start: autopool moves the gold to the ally
PASS [799x] 799x_mode_priv_sd :: modes row: colossal=0 inhouse=1 pub=0 sel=3
PASS [799x] 799x_mode_afk :: no game before the AFK default
PASS [799x] 799x_mode_afk :: the AFK default starts the game
PASS [799x] 799x_mode_afk :: the game starts once, with start gold 100
PASS [799x] 799x_mode_afk :: ten colossal waves in Pub
PASS [799x] 799x_mode_afk :: SD taverns stand and sell heroes
PASS [799x] 799x_mode_afk :: pooling-enabled: PBI is inactive
PASS [799x] 799x_mode_afk :: 10 s in: the Allies menu's gold trading locked
PASS [799x] 799x_mode_afk :: 10 s in: -pool is refused
PASS [799x] 799x_mode_afk :: after 230 s: the Allies menu's gold trading open
PASS [799x] 799x_mode_afk :: after 230 s: gold trading with allies only
PASS [799x] 799x_mode_afk :: after 230 s: -pool opens the pool dialog
PASS [799x] 799x_mode_afk :: after 230 s: autopool moves the gold to the ally
PASS [799x] 799x_mode_afk :: modes row: inhouse=0 pro=0 pub=1 sel=3
PASS [799x] 799x_afk_kick_pro :: the mass begins
PASS [799x] 799x_afk_kick_pro :: 13 s after the mass: nobody is removed
PASS [799x] 799x_afk_kick_pro :: 16 s after the mass: the player who did nothing is removed
PASS [799x] 799x_debug_leaver :: -leaver does nothing without debug mode
PASS [799x] 799x_debug_leaver :: in debug mode -leaver marks the teammate; the bar is available immediately
PASS [799x] 799x_debug_leaver :: in debug mode -leaver brings up the bar for the teammate
PASS [799x] 799x_debug_leaver :: Split moves the marked player's gold to the others
PASS [799x] 799x_debug_leaver :: -leaver 2 unmarks the player and the bar goes away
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
PASS [799x] 799x_f3_pool :: F3 with nobody chosen opens the pooling question
PASS [799x] 799x_f3_pool :: Cancel changes nothing
PASS [799x] 799x_f3_pool :: choosing through F3 only selects the teammate
PASS [799x] 799x_f3_pool :: the autopool stays off for an F3 teammate
PASS [799x] 799x_f3_pool :: the next F3 sends without asking
PASS [799x] 799x_f3_pool :: -pool still switches the autopool on
PASS [799x] 799x_f3_pool :: turning the autopool off keeps the teammate for F3
PASS [799x] 799x_pool_leaver :: Pro after selection: the Allies menu's gold trading open
PASS [799x] 799x_pool_leaver :: gold autopooled to a leaver is inherited, not pool
PASS [799x] 799x_pool_fallen :: a player who is out forwards inherited gold, not pool gold
PASS [799x] 799x_pool_fallen :: a player who has left forwards nothing: the map stops their autopool
PASS [799x] 799x_pool_fallen :: gold between allies stays zero-sum over every route
PASS [799x] 799x_pool_net :: Pro after selection: the Allies menu's gold trading open
PASS [799x] 799x_pool_net :: mutual autopool: the gross grows, the net does not
PASS [799x] 799x_pool_net :: a real gift into the loop is the only net out
PASS [799x] 799x_pool_net :: pooling is zero-sum over the team
PASS [799x] 799x_trade :: Pro after selection: the Allies menu's gold trading open
PASS [799x] 799x_trade :: -pool round trip: every pass counted once per direction
PASS [799x] 799x_trade :: a cancelled pool moves nothing more
PASS [799x] 799x_trade :: Allies-menu gold is given / recv, not pool_*
PASS [799x] 799x_trade :: a fallen ally's gold is inh_out / inh_in, never given / recv
PASS [799x] 799x_trade :: over every route, out - in is the gold a player really gave away
PASS [799x] 799x_team_gold :: a computer is never a third recipient, even with a live base
PASS [799x] 799x_team_gold :: a computer base pays once before its troops are cleared
PASS [799x] 799x_team_gold :: cleanup finishes and a departed player stops sharing
PASS [799x] 799x_w_events :: the first W bounty timer changes exactly the intended 21 bases
PASS [799x] 799x_w_events :: mass and the first Colossal cannot reactivate modern progression
PASS [799x] 799x_w_events :: neutral hill capture pays both living allies and credits the capturer once
PASS [799x] 799x_w_bounty :: all 51 W troop bounties retain their base, dice count and sides
PASS [799x] 799x_w_bounty :: all 26 W mode overrides preserve dice and leave the other slots alone
PASS [799x] 799x_w_bounty :: all 18 hero levels and four W hero-specific multipliers
PASS [799x] 799x_w_bounty :: the delayed hero bounty refresh retains the same multipliers
PASS [799x] 799x_w_xp :: Public uses the W tier and Footman tables
PASS [799x] 799x_w_xp :: Inhouse uses the W tier and Footman tables
PASS [799x] 799x_w_xp :: W includes the radius boundary and truncates each integer share
PASS [799x] 799x_w_xp :: the original divisor includes over-level allied heroes and never deducts XP
PASS [799x] 799x_w_xp :: no scripted supplement for allies, missing killers or unrelated units
PASS [799x] 799x_w_xp :: Footman supplement expires at 480 seconds even in Public
PASS [799x] 799x_legacy_xp :: W rates are 200 at four and 100 at five through 35
PASS [799x] 799x_legacy_xp :: unregistered and illusory heroes do not unlock catch-up
PASS [799x] 799x_legacy_xp :: Public catch-up is per player until that player's own level four
PASS [799x] 799x_legacy_xp :: Inhouse catch-up is per player until that player's own level four
PASS [799x] 799x_pub_kill_gold :: ordinary Public gives native bounties and never starts modern rewards
PASS [799x] 799x_pub_kill_gold :: a real enemy kill increments W statistics without a second scripted payout
PASS [799x] 799x_pub_kill_gold :: neutral, friendly and killerless deaths produce no duplicate bounty
PASS [799x] 799x_pub_kill_gold :: W rank bonuses use the victim's team, truncate and pay only once
PASS [799x] 799x_pub_afk_control :: the mass begins (799X: 90 s countdown, Solo: 50 s)
PASS [799x] 799x_pub_afk_control :: Pub: the pool is still closed when the mass begins
PASS [799x] 799x_pub_afk_control :: no forced random auto-hero at mass: unpicked slots stay without a hero until chosen
PASS [799x] 799x_pub_afk_control :: 16 s after the mass, with the pool closed: nobody is removed
PASS [799x] 799x_pub_afk_control :: nobody is removed while the pool is closed
PASS [799x] 799x_pub_afk_control :: two warnings: 5 s after the mass, and 10 s before the kick
PASS [799x] 799x_pub_afk_control :: the AFK player is removed by the map's own kick
PASS [799x] 799x_pub_afk_control :: the computer and the late player stay
PASS [799x] 799x_pub_afk_control :: the AFK slot doesn't count: an afk record, no roster entry, no stats row
PASS [799x] 799x_pub_afk_control :: a kick later in the game never happens again
PASS [799x] 799x_fort_militia :: Fortification starts with a 330 second lifetime
PASS [799x] 799x_fort_militia :: both unupgraded Militia paths apply 950 HP with existing armor and cooldown
PASS [799x] 799x_fort_militia :: Fortification still available before 5:30
PASS [799x] 799x_fort_militia :: Fortification disabled for all participants at 5:30
PASS [799x] 799x_pub_wave_limit :: Public schedules wave 10 and never schedules 11
PASS [799x] 799x_test_bot_control :: bot-hosted 799X skips the game-type menu and shows the Pooling vote to active humans
PASS [799x] 799x_test_bot_control :: the map picked Pub mode by itself
PASS [799x] 799x_test_bot_control :: the game starts once, and the AFK default does not start it again
PASS [799x] 799x_test_bot_control :: ff_result reports the Pub game
PASS [799x] 799x_host_bot_nopool :: bot-hosted vote has no Hero Mode step: slot 1 dialog closes after clicking
PASS [799x] 799x_host_bot_nopool :: early-finish: bot-hosted game starts immediately once all active humans vote
PASS [799x] 799x_host_bot_nopool :: the game starts once, with start gold 100
PASS [799x] 799x_host_bot_nopool :: SD taverns stand and sell heroes
PASS [799x] 799x_host_bot_nopool :: no-pool: PBI is active
PASS [799x] 799x_host_bot_nopool :: 10 s in: the Allies menu's gold trading locked
PASS [799x] 799x_host_bot_nopool :: 10 s in: -pool is refused
PASS [799x] 799x_host_bot_nopool :: after 245 s: the Allies menu's gold trading locked
PASS [799x] 799x_host_bot_nopool :: after 245 s: -pool is refused
PASS [799x] 799x_host_bot_nopool :: modes row: colossal=10 inhouse=0 pro=0 pub=1 sel=3
PASS [799x] 799x_mode_pub_ap :: the game starts once, with start gold 100
PASS [799x] 799x_mode_pub_ap :: AP taverns stand and sell heroes
PASS [799x] 799x_mode_pub_ap :: modes row: inhouse=0 pro=0 pub=1 sel=2
PASS [799x] 799x_mode_pub_ar :: the game starts once, with start gold 100
PASS [799x] 799x_mode_pub_ar :: every player has a hero
PASS [799x] 799x_mode_pub_ar :: every player's hero is registered at their base, and no two players share a hero
PASS [799x] 799x_mode_pub_ar :: All Random keeps the team limits: at most one Support, Transmute and Carry hero per team
PASS [799x] 799x_mode_pub_ar :: -repick in All Random: a new random hero, registered at the base
PASS [799x] 799x_mode_pub_ar :: modes row: inhouse=0 pro=0 pub=1 sel=1
PASS [799x] 799x_mode_host_fallback :: Teal (slot 3) is chosen as host and sees the 3-button dialog
PASS [799x] 799x_mode_host_fallback :: Teal picks Private colossals (3 waves) and starts SD
simulation: 204 passed, 0 failed, 0 known bugs
~~~
