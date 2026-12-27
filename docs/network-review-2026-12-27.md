# Networking review (T7), 27 Dec 2026

Full read of `NetNode.cs`, the parts of `GameFlow.cs`, `GameHistory.cs` and `OrderSeal.cs`
it uses, the simulated VRChat and the scenario tests, by one Opus session. It replaces the
partial Sonnet review of the same day. Nothing here has run in VRChat; everything was
tested in the simulated one.

## Result
- PR #4's code: 46 of 8,400 runs failed (42 scenarios, 200 seeds).
- After the fixes: 9,399 of 9,400 passed (47 scenarios, 200 seeds, harder clocks). The one
  failure (D8 seed 146) was a test that did not allow for a replayed phase turning out the
  same; corrected afterwards.

## The open questions, answered
| Failure | Cause |
|---|---|
| E5 seeds 34, 46 (swapped orders never counted) | **No hole.** The test's cheater picked its "other" sheet at random and sometimes picked the sealed one, so the resend carried the true orders, which the hub rightly used. Changed sheets were refused every time. The test now always sends a different one and checks refusal, count, announcement and holding units. |
| C1 seed 50 (a seal lost with the hub) | Test looked 250 ms before the seal arrived. |
| C7 (former hub lags ~2 minutes) | The harness counted the lag from before the device became hub. |
| D1, E7 | Tests too strict about timing (players finished a phase within 10 s; the victim's own late send overwrote the forgery). |
| F3 | 72 KB at 3.6 KB/s takes 20 s; the limit was 20 s. With a fair limit, one seed then showed a real bug (no. 5 below). |

## Real bugs found and fixed
1. **The clock only worked for some server times.** VRChat's server time can be negative or
   above a thousand million; the code could not read the latter back, and used negative
   numbers as "not set". On such a clock other headsets ran out of time at once, the
   sending limit was off, and lost messages were never resent. The simulator had always
   started at 1,000,000, so no test could see it.
2. **Quick host changes could freeze the game for good** (17 of 100 runs of the new
   scenario C9): archive pages owned by the host that lost; a new host whose number was
   lower than one the others had seen; a new host missing the last turn; clocks up to an
   hour ahead on a device that became host right after checking a turn.
3. **An old seat request took the seat of a player whose headset dropped out.**
4. **A host could drop a player's opened orders unnoticed.** Now that player's device alarms.
5. **Whoever arrived while the winning orders were read out** got stuck and accused the host.
6. After 40 different visitors nobody new could sit down.
7. A device that had just arrived could press "host here" and take over with an empty board.
8. A giant order sheet could use up the host's sending limit; wrong openings were re-hashed
   on every tick. Records larger than one burst would never have been sent (bigger maps).

## Not fixed, on purpose
- **There is no way to vote for a draw in VR.** `GameFlow.VoteDraw` exists, but the slot has no
  field for it and the panel no button. Needs a small job.
- A failed save is not tried again until the next phase; the other players' saves cover it.
- A device away for more than three phases accepts the host's archive unchecked.
- To measure on a headset: see the first rows of the table in `docs/vrchat-sync-design.md`
  (same server time on two headsets; cost of one `Step`).
