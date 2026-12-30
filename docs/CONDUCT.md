# Conduct

These rules cover everything sent through the Harmonic Searcher Network.

| Rule | What the bot does |
|---|---|
| Trade only behind the user | A network bundle has two transactions: the user's, byte for byte unchanged, then ours. |
| No front-running | Our transaction is never first. Forwarded flow is never used to trade ahead of the user on any other route. |
| No sandwiching | There is one transaction of ours per bundle, so nothing of ours can sit on both sides of a user. |
| One trigger, one bundle | Each user transaction leads to at most one bundle, and it goes only to the network. |
| Protected transactions | If a user marks a transaction "don't front", it stays in first place. That is already the only order we build. |
| No spam | A bundle must show a gain in simulation, after its bid, before it can be sent. |
| Every backrun on record | The guard writes one line per decision: trigger, our transaction, expected gain, bid, and the reason if refused. |
| Forwarded flow stays private | It is not shared, sold, published or used as a signal. It is kept only as long as records require. |
| Bids | Paid inside the block, in the open auction. No side deals. |
| Review | Records are shared when asked for. A warning stops the bot until it is resolved. |

## How it is enforced

`guard/bundle_guard.py` is the last step before sending. Each check is one plain test, and a bundle that fails any of
them is refused and logged. Run the tests with:

```
python -m unittest discover -s guard -v
```

The sender is not built yet. When it is, it will only accept bundles that the guard has passed.

## Onboarding

Ready to complete the identity check, sign the agreement, connect to the compliance records and run the pilot.
Signing keys stay with the owner. They are never in this repository.
