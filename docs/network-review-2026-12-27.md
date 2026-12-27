# Networking review (T7), 27 Dec 2026

Done by one reading session on the branch that holds T0-T5 plus the Mac guide. **Not the
full Opus review the plan asked for**: it covers the changes T1-T5 made to `NetNode.cs` and
the failing seeds, not a line-by-line read of all 1,176 lines. Say so before relying on it.

## What I ran
- `dotnet test`: 485 passed.
- E5 and E7 and C1 over 47-60 seeds (the full 200-seed run, ~27 minutes, was **not** repeated).
  E7: all pass. C1: seed 50 fails. E5: seeds 34 and 46 fail.
- The same E5 run on `main` (before T1-T5): seed 34 fails, seed 46 passes. So **seed 46 is new
  with T1-T5; seed 34 and C1 seed 50 are older.**

## Open finding: E5 (a player opens a different sheet than they sealed)
The test counts how often the modified client really sent a changed opening (21 and 66 times
in the two failing seeds) and waits for the hub's `unopened` counter for that seat to rise.
It stays at 0 for the whole run. Two explanations fit and I did not separate them:
1. The hub did not treat the changed opening as a failure (tamper detection not firing).
2. The counter is reset by `GameFlow.NewTimeline()` (it zeroes `unopened`), e.g. after a
   hub change, so the test looks at it too late.
Explanation 2 would be a test-timing problem; explanation 1 would be a real hole in the
sealed orders. **Do this first next session:** print `unopened`, `timeline` and the hub name
at every phase for seed 46, and check whether the player's phase was in fact resolved with
their sealed sheet or with their empty/hold sheet.

## Read-through of the T1/T2 changes (position instead of archive length)
- Phase naming by position checksum is consistent: `PhaseId()`, saves (`savedSig`),
  `FindRecord` and the follow loop all use it. No remaining use of `history.count` as a phase
  counter that I found in the diff.
- `Compare` returns "extends mine" for any archive wholly *later* than mine in the same run,
  without checking it connects. That is intended (old turns do not matter, owner principle)
  but it means a device that was away accepts a far-ahead hub archive on trust; a lying hub
  could skip it forward. Accepted limit, worth a line in DECISIONS 29/30.
- Saves of players who missed phases are grouped as "the same game, further on" only when seats
  and timers match exactly (`pa[2]`, `pa[3]`). If someone sat down or a timer changed in the
  meantime they form separate groups and the Resume offer lists them separately. Safe, but
  can look confusing to players.
- `unopened` is reset in `NewTimeline()`; see the E5 finding.
- T3/T4/T5 (`WallCode`, `HostLoadCode`, `PositionDiff`, Ready gate) read fine; none of them
  is exercised by the 200-seed run except through their scenario tests.

## Still open from before
C7 (slow former hub lags ~2 min), D6 long-game trimming (now addressed by T1/T2; the D6
seeds pass in this run), C1 seed 50.
