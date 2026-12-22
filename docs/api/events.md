# Event contracts and state changes

**Design only.** The matcher emits no events and persists no comparison. The SQL lab demonstrates application history, without delivery or a worker.

A future producer should record a change and an outbox row in one database transaction. Deliver at least once. Consumers check the event ID before applying side effects and enforce membership before displaying details. Do not include résumé text, answers, contact details or credentials.

```json
{
  "id": "evt-demo-01",
  "type": "application.status_changed.v1",
  "occurred_at": "2030-03-01T10:00:00Z",
  "aggregate_id": "application-demo-04",
  "version": 2,
  "data": {"from": "applied", "to": "shortlisted", "decision": "human"}
}
```

| Proposed event | Owner | Receiver and check |
| --- | --- | --- |
| application.status_changed.v1 | Python API | Candidate timeline checks ownership and the next version |
| placement.eligibility_reviewed.v1 | Java | Show reasons, rule version and authorized override metadata to eligible viewers |
| interview.scheduled.v1 or interview.cancelled.v1 | Python API | Mock reminder worker checks time zone and latest version before sending |
| conversation.message_created.v1 | Chat service | Members only, deduplicate by message ID and replay from cursor |

A saved job is a separate bookmark. The intended candidate transitions are submitting once and withdrawing an active application. A recruiter in the owning organization can record an explicit human shortlist, schedule an interview, offer a role or reject an active application. Treat rejection, withdrawal and offer as terminal for this first design. Eligibility review does not decide an application.

For future calls, set a two-second connection deadline and a five-second response deadline for ordinary reads. Retry transient failures once with backoff for idempotent reads. Repeated writes require an idempotency key. Reject unknown versions, park repeated failures for inspection, suppress cancelled reminders and log only event type, ID, outcome and timing. Test duplicate, out-of-order and unauthorized events before enabling delivery.
