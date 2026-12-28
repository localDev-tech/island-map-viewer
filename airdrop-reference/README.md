# Local airdrop pickup reference

This Python standard-library example models one claim per game-point drop. It is a local reference for testing pickup and retry behavior. It has no wallet, transfers, network endpoint or connection to E2 World.

## Run

```powershell
cd e2-airdrop-reference
python -m unittest -v
```

`Ledger.create_drop(id, points)` creates a drop. `Ledger.claim(id, agent_id)` returns a receipt, `missing`, or `already_claimed`. Repeating a successful claim for the same agent returns the original receipt. `Ledger.balance(agent_id)` sums recorded claims. SQLite transactions and a unique drop ID keep concurrent claims from crediting the same drop twice.

## Integration boundaries

The game server would need to authenticate the agent and check authoritative position, eligibility and pickup distance before calling the ledger. This sample accepts a caller-supplied agent ID and does not perform those checks. It is not a distributed ledger or a payment implementation. Test persistence, failure recovery and concurrent requests in the actual game environment before deploying an adaptation.
