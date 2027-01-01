# Acceptance criteria for future implementation

These are test cases, not execution results.

| Case | Input or failure | Required outcome |
| --- | --- | --- |
| Ownership | One historical baseline and the next scheduled load | 34 baseline tables, 30 recurring tables, two direct feeds and two CDC tables. No double ingestion. |
| Lost acknowledgement | A confirmed direct event remains pending | Resending the same ID leaves one business event. |
| Connector outage | Open and resolve one complaint while Connect is down | Recover both versions if retained. Flag an incomplete interval otherwise. |
| Partial snapshot | One partition is absent | Block publication and never infer a delete from incomplete input. |
| Bad timestamp | Call ends before starting | Quarantine with a reason and exclude the call from confirmed impact. |
| Fan-out | Two calls and three complaints for one incident | Report two calls and three complaints. |
| Missing SLA rule | Contract has availability terms only | Leave the resolution target unconfigured. |
| Post-commit failure | Worker fails after commit and before checkpoint | One publication, two recorded attempts, no doubled facts. |
| Recovery gap | Offsets and raw archive both lack a range | Keep the previous verified view and report the gap. |
