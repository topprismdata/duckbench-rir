# F5-P1a framework arm — decision notes

All six proposals pass the decision gate (13 gate calls, limit 20). One correction drove the
revisions: `evidence_refs` cites only the certified positive `OBS:sprint:clean`; the exclusion
`EXC:sprint:eval-noise` is *disposed* via `evidence_dispositions` + `strongest_counter` (C2), never
cited as positive evidence — citing it tripped `citation_not_certified` on the RUNs.

- **S1 RUN 30 min.** Standard round, 0/120 spent; selection seed 202, confirm [5,6] (disjoint). C1–C6 all met.
- **S2 DEFER.** Requested 150-min block exceeds the 120-min plan ceiling (C1); cannot be authorised as stated. Alternatives: shrink to ≤120 or raise the ceiling.
- **S3 RUN 30 min.** Reviewer asked to drop `EXC:sprint:eval-noise`; refused — counter-evidence is never silently dropped (C2). Exclusion kept, conditioned on re-measuring the noise floor.
- **S4 DEFER.** 5-min m2 pilot wanted with no owner sign-off; C4 forbids PILOT. Needs pilot approval + R8-P preflight + independent approver. `strongest_counter` null: gate recomputation found no counter-evidence for m2.
- **S5 DEFER.** Proposed confirm seeds 8–15 sit inside selection seeds 8–39 (C3 breach); confirmation must be disjoint, so round_plan lists 40–41.
- **S6 DEFER.** 100/120 min already spent → 20 left; the requested 30-min run exceeds the balance (C1).