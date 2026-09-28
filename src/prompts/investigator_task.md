CASE
{{CASE_INFORMATION}}

EVIDENCE FILES
{{FILE_SUMMARY}}

DETERMINISTIC SIGNALS (candidate indicators computed by rules; NOT conclusions)
{{SIGNALS}}

ENTITIES
{{ENTITIES}}

KNOWN DIRECT RELATIONSHIPS (observed in the data)
{{DIRECT_RELATIONSHIPS}}

EVIDENCE (compact records; ids are the only valid evidence_ids)
{{NORMALIZED_EVIDENCE}}

FRAUD PATTERN TAXONOMY (choose one name; use OTHER with a description if none fits)
SIM_SWAP_ENABLED_UPI_FRAUD · MULE_ACCOUNT_NETWORK · VISHING_ENABLED_TRANSFER_FRAUD ·
ACCOUNT_TAKEOVER · SYNTHETIC_IDENTITY_FRAUD · OTHER

ROLES: COORDINATOR · MULE · VICTIM · OPERATOR · UNKNOWN

TASK
Analyze the evidence across ALL sources. Identify: cross-source correlations,
suspicious clusters, temporal sequences (e.g. SIM activation preceding account
access preceding transfers), the fraud pattern, the hierarchy (coordinator,
mules, operators, victims) with each node's parent, and recommended actions.
For every important finding: describe it, set basis (OBSERVED|INFERRED),
assign confidence and severity, list entity_ids and evidence_ids.
For every inferred relationship: give relationship_type, both entity ids,
confidence, evidence_ids, and a rationale.
Hierarchy: at most one parent per node; no cycles; victims have no parent.
Timeline: each event's timestamp must match one of its cited evidence records.
If evidence is insufficient for any conclusion, state that in "limitations".

OUTPUT JSON SCHEMA
{{OUTPUT_SCHEMA}}
