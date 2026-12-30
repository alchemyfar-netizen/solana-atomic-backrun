# Strategies

Both strategies are atomic. The buy, the sell and the repayment are in one transaction, so it either finishes with a
gain or it fails and changes nothing.

## 1. Backrun behind one user swap

This is the strategy for the Harmonic Searcher Network.

1. A user swaps on a pool. Their swap moves that pool's price away from other pools.
2. The bot works out the pool prices as they will be **after** the user's swap.
3. If a gap is left, it finds the trade size that earns the most.
4. It builds one transaction: borrow, buy on the cheaper pool, sell on the dearer pool, repay, bid.
5. It sends one bundle: the user's transaction first and unchanged, ours second.

**Pools planned:** PumpSwap, Meteora DLMM and DAMM v2, Raydium, Orca. Two or three pools per trade.

**Example (made-up numbers).** A user buys a token on pool A for $5,000. Pool A now shows $1.010 and pool B still shows
$1.000. The bot buys on B and sells on A. After pool fees, $12 is left. It bids part of that $12 to the validator and
keeps the rest. The user already got their price before our transaction ran.

## 2. Quote gap between market-maker pools

Some pools are run by professional market makers who change their own prices many times a second. When the market moves,
one pool can update before another. The bot buys on one and sells on the other.

* No user trade starts it, so it needs no forwarded flow.
* It would be sent outside the network, on its own path.
* It may need several tries for one gap, because these gaps close within milliseconds. None of those tries would go
  through your network.
* It is listed here so you know everything the bot does.

## Money and risk

| Question | Answer |
|---|---|
| Whose money | Own funds for fees. The trade itself uses a flash loan that is repaid in the same transaction |
| Positions held | None. No token is kept after a transaction |
| What a failed try does | Nothing to the user. At worst it costs us a small network fee |
| Largest daily loss | A fixed limit, saved to disk. The bot stops when it is reached. Required before the first live trade |
| Customers or deposits | None |

## What we do not do

No sandwiching, no front-running, no copy trading, no token launches or sniping, and no trades that hold a position.
