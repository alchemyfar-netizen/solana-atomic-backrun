# Atomic arbitrage on Solana

I am a solo engineer building an arbitrage bot for Solana. This page says what it does, how it behaves around users,
and how far it is today. It takes about three minutes to read.

**In one line:** when two pools show different prices for the same token, the bot buys on one and sells on the other
inside a single transaction. If the trade does not pay, nothing happens.

![Where our transaction sits](docs/flow.svg)

## The two strategies

| | 1. Backrun | 2. Quote gap |
|---|---|---|
| What starts it | One user swap that moves a pool | A market maker's pool updating later than another |
| What the bot does | Trades the leftover gap, directly behind that swap | Trades between the two pools |
| Uses Harmonic's forwarded flow | **Yes. This is what I am applying for** | **No. It needs no user trade and would not go through the network** |
| Holds tokens afterwards | Never | Never |

The details, with a worked example, are in [docs/STRATEGIES.md](docs/STRATEGIES.md).

## What I will never do on your network

* Place a transaction in front of a user, or around a user.
* Change, delay or drop the user's transaction.
* Use forwarded transactions for anything except backrunning that same transaction.
* Send guesses in bulk and rely on revert protection to clean up.

The full list, rule by rule, is in [docs/CONDUCT.md](docs/CONDUCT.md). The rules are also written as code:
[guard/bundle_guard.py](guard/bundle_guard.py) refuses any bundle that breaks them, and
[guard/test_bundle_guard.py](guard/test_bundle_guard.py) proves it.

## Where the project is today

| Part | State |
|---|---|
| Pricing: runs the real pool programs locally on live chain data | Working for five market-maker pools. Checked against four real arbitrage trades on chain: seven of the eight swaps matched to the last unit, the eighth was off by 0.006% |
| Block replay: steps through a real block change by change and prices every gap | Working. It shows when a gap opened, how long it stayed and who took it |
| Bundle guard and its tests | Working |
| Backrun pricing for the pools in strategy 1 | Next |
| Sending | Not built. Nothing has been sent and there is no live profit to show |

I would use the pilot to prove the backrun side on sandboxed validators before any real flow.

## Why access matters

A backrun only helps if it lands directly behind the swap it follows. That needs the network's auction. In return, I
bid a real share of each trade's value, which goes to the validator and its stakers. The user's price does not change.

## Contact

My name, contact details and signing address are in the application form. The signing address will be a new one, used only
for this network.
