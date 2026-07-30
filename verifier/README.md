# AMFV Verifier

Scores each atomic claim from the [decomposer](../decomposer/README.md) on a five-level scale — **strongly supported**, **weakly supported**, **unclear**,**weakly unsubstantiated**, **strongly unsubstantiated** — part of the[Agentic Medical Fact Verifier](../README.md).

Workspace member (`amfv-verifier`). Training experiments live in [`../training`](../training/README.md).

## Structural runtime

The package provides dependency-free validation for:

- evidence-backed five-level verification receipts;
- exact-scope, fail-closed cache admission;
- three-factor evaluation success;
- the shared `amfv.logic.v1` fixture protocol.

These validators enforce structural invariants and correspond to named Lean
theorems under [`../formal`](../formal/README.md). They do not determine medical
truth or judge evidence content.
