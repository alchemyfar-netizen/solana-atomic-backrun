"""Last check before a backrun bundle may be sent. It cannot sign or send anything.

A bundle passes only if it is exactly [the user's transaction, unchanged] + [one transaction of ours], it pays after
its bid in simulation, and this user transaction has not been used before.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Tx:
    raw: bytes
    signers: frozenset[str]


@dataclass(frozen=True)
class Plan:
    trigger: Tx                  # the user's transaction exactly as it was received
    bundle: tuple[Tx, ...]       # what we intend to send, in order
    sim_ok: bool                 # the whole bundle succeeded in simulation
    sim_gain: int                # gain in lamports before the bid
    bid: int                     # tip plus priority fee, in lamports


def tx_id(tx: Tx) -> str:
    return hashlib.sha256(tx.raw).hexdigest()[:16]


@dataclass
class BundleGuard:
    our_signers: frozenset[str]
    max_bid_share: float = 0.9
    used: set[str] = field(default_factory=set)
    log: list[str] = field(default_factory=list)

    def problem(self, p: Plan) -> str | None:
        """Return the first broken rule, or None."""
        if p.trigger.signers & self.our_signers:
            return "trigger is our own transaction"
        if len(p.bundle) != 2:
            return "bundle must be the user's transaction plus one of ours"
        first, second = p.bundle
        if first.raw != p.trigger.raw:
            return "first transaction is not the unchanged user transaction"
        if not second.signers or not second.signers <= self.our_signers:
            return "second transaction is not signed only by us"
        if tx_id(p.trigger) in self.used:
            return "this user transaction was already used"
        if not p.sim_ok:
            return "simulation failed"
        if p.bid <= 0:
            return "bid must be above zero"
        if p.sim_gain <= p.bid:
            return "does not pay after the bid"
        if p.bid > p.sim_gain * self.max_bid_share:
            return "bid is too large a share of the gain"
        return None

    def check(self, p: Plan) -> bool:
        """Decide, write one record, and mark the trigger as used if it passed."""
        why = self.problem(p)
        if why is None:
            self.used.add(tx_id(p.trigger))
        self.log.append(json.dumps({
            "trigger": tx_id(p.trigger),
            "ours": tx_id(p.bundle[-1]) if p.bundle else None,
            "gain": p.sim_gain, "bid": p.bid,
            "passed": why is None, "reason": why,
        }))
        return why is None
