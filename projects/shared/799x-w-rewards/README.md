# 799X W-RC6 Rewards v1

This is the source checkpoint for the installed 799X League candidate. [Rebuild metadata](rebuild.json) identifies CptBeefheart42’s upstream commit, the combined source patch, all 29 affected paths and the verified output. Shared Balance was unchanged. See [installed and archived copies](installed.json), [archive and reward verification](verification.json), [simulations](simulations.md) and [release check fixtures](fixture-receipt.json).

The [complete patch](src/main-to-w-rc6.patch) incorporates the original 12 changes, W-RC6 kill rewards in both modes, the [level-four correction](level-four.j) and revised release checks. On the pinned upstream checkout, set PATCH to the absolute path of that patch and use the upstream build dependencies.

~~~sh
git -c core.whitespace=cr-at-eol apply --check "$PATCH"
git -c core.whitespace=cr-at-eol apply "$PATCH"
python3 tools/ff build 799x --name "799X W-RC6 Rewards v1.w3x"
~~~

Back in this workspace, [verify.py](verify.py) takes the candidate map and optional --reference, --control and --script paths. The references are original 799W-RC6 and the December 15 pre-reward integration control. The script must be the assembled war3map.j for the same build. All archive checks use the local StormLib configuration. The control and the original are pinned by hash. This repository’s ordinary 799X baseline is a different build path.

All 269 scripted reward writes match W-RC6. Once any real registered hero reaches four, each player below four gets 200% XP until their own hero reaches four. The usual rate is 100%. The 25% penalty still takes precedence. Opening Footman h060 follows hfoo. Granite Golem and Night Terror use levels 15 and 20. The previous 50,000-gold Ring, live human hill split, inheritance, cleanup queue and balance changes remain.

The upstream pinned PJASS compiled the script with both library sets. A different local PJASS rejects the unmodified upstream FF_LG_Button parameter named button. No live game, native roll or performance verification was performed. Full maintainer CI, bot parser and release approval remain outstanding.
