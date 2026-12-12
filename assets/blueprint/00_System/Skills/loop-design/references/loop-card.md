# Loop design card

- Outcome and accountable owner:
- Trigger and work-item key:
- Authoritative input, freshness, and coverage check:
- Allowed read/write actions and approval boundary:
- Output and where its verified state lives:
- Quality gate and independent evidence:
- No-event versus collection-failure behavior:
- Retry key, maximum attempts, runtime/cost bound:
- Failure route and alert recipient:
- Stop condition and rollback:
- Pilot case and pass condition:
- Learning signal and who approves method changes:

## Check one delivery

Use one row in the existing case history per work item and attempt. Record the item key and period, trigger type (manual test or scheduled), actual start, collection coverage, reviewed output, destination readback and remaining action.

- An enabled schedule with no observed start leaves execution unverified. A manual run tests the path. Verify the next regular trigger separately.
- Empty input is conclusive only after a successful, complete collection. Mark partial coverage even if a report arrived.
- Compare the delivered version with the approved output. Recheck the same item key without writing again. If delivery is uncertain, leave it open until the destination can be checked.

A completed card is a proposal. It does not prove deployment, permission, or runtime execution.
