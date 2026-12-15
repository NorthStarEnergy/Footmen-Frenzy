# 799X W-RC6 Rewards v2

The Altar of Legends sells the Ring of J33bus for 40,000 gold, down from 50,000 in v1. Its stats and cleave are unchanged.

Run `build_ring.py` with the complete [v1](../799x-w-rewards/README.md) archive as its argument. The script checks the input hash, replaces the price and title, and compares every archive entry. See the [verification results](verification.json) and [installation record](installed.json).

For upstream, apply [patch 15](15-ring-40000.patch) after the [v1 patch](../799x-w-rewards/src/main-to-w-rc6.patch). The patch changes the item source, its tests and the map release check. The local release check accepted the verified v2 map and rejected v1 on price. Warcraft III gameplay was not tested.
