# SecondLook

**Moderation appeals judged by GenLayer validators: overturn, uphold, or escalate.**

Automated moderation removes content at scale — then the same platform judges the appeal, usually with a template rejection. SecondLook sends the appeal to an impartial panel instead: GenLayer validators apply the exact policy rule cited, weigh the creator's context against the platform's response, and record the decision and its reasoning on-chain.

- **Live app:** https://jackbit45.github.io/secondlook/
- **Intelligent Contract:** ModerationAppeal on GenLayer Studio — [`0xc8DdB20f46E9869f73C53e2dF08698cdEB922C80`](https://explorer-studio.genlayer.com/address/0xc8DdB20f46E9869f73C53e2dF08698cdEB922C80)
- **Demo case:** already decided on-chain — **OVERTURN, violation 0 bps, confidence 100**, effect `restore_content_and_clear_strike`, transactions FINALIZED in the explorer.

## How an appeal works

0. **Register** — a platform authenticates by registering from its own address (`register_platform`); only the key holder can bind that address.
1. **File** — the creator submits the content summary, the exact policy rule cited, the removal reason, their context, and the registered platform address the case is bound to (`FILED`).
2. **Respond** — only that bound platform address can defend the removal on the record (`platform_respond` rejects every other sender, including the creator and strangers), or it can stay silent (`RESPONDED`).
3. **Decide** — validators apply the cited rule as written (`DECIDED`):
   - **overturn** → restore the content and clear the strike,
   - **uphold** → the removal stands,
   - **escalate** → the rule genuinely cannot settle it; human review required.

## Why the decision can be trusted

The contract (`moderation_appeal.py`) is a deterministic shell around a non-deterministic core:

- **Deterministic shell:** `FILED → RESPONDED → DECIDED` state machine, party checks (each case is bound to a self-registered platform address and only that sender can respond — a stranger cannot impersonate the platform and block its reply), input bounds, and a fully auditable case ledger — rule, reason, context, response, decision, and effect all stored.
- **Normalized decision:** the LLM must return `{decision, violation_bps, confidence, reasoning}` — validators compare a small stable structure, never free-form wording.
- **Equivalence check:** validators re-run the judgment and accept the leader only if the decision matches **exactly**, `violation_bps` is within **±1000 bps**, and confidence is in the **same band**. No agreement, no decision.
- **Prompt-injection guard:** content, policy text, and statements are fenced as data — an appeal cannot talk its way to restoration.

## The live demo case

| | |
|---|---|
| Content | Comedy sketch “The Mayor Sold the Moon (Satire)” — labelled satire in title, caption, and watermark |
| Cited rule | Misinformation policy: false claims about public officials presented as fact are removed; clearly labelled satire/parody/comedy about public figures is allowed |
| Removal | Automated filter removed it for misinformation and issued a channel strike |
| Decision | **OVERTURN** — violation 0 bps, confidence 100 |
| Reasoning | The video is clearly labelled satire and the policy explicitly allows comedy and parody about public figures; it does not present the claim as fact, so it does not violate the cited rule |
| Effect | `restore_content_and_clear_strike` |

Try the same flow in the [live app](https://jackbit45.github.io/secondlook/): request a decision on the prefilled satire appeal, or load the clear-violation and ambiguous presets. The page is an honest preview of the contract logic; the binding decision happens on-chain.

## Who it serves

- **Creators** — a real second look at automated removals, with reasons on the record.
- **Platforms** — an auditable appeals trail showing users and regulators why each decision was made.
- **Communities** — forums and DAOs can adopt the same panel for member-content disputes without appointing a judge.

## Repository

- `index.html` — the SecondLook frontend (static, no build step).
- `moderation_appeal.py` — the ModerationAppeal Intelligent Contract source.
- `tests/test_logic.py` — pure-logic tests for normalization, equivalence, and effects (`python3 tests/test_logic.py`).
- `logo.png` — project logo.

Built for GenLayer Season 2. Studio testnet demo — no real platform or funds involved.
