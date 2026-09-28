from enum import StrEnum
from typing import Annotated

from pydantic import Field

Confidence = Annotated[float, Field(ge=0.0, le=1.0)]
SCHEMA_VERSION = "0.1.0"

class EvidenceType(StrEnum):
    TRANSACTION = "TRANSACTION"
    CALL = "CALL"
    SIM = "SIM"
    DEVICE = "DEVICE"
    PERSON = "PERSON"
    IP = "IP"
    LOCATION = "LOCATION"

class DetectedType(StrEnum):
    TRANSACTION = "TRANSACTION"
    CALL = "CALL"
    SIM = "SIM"
    DEVICE = "DEVICE"
    PERSON = "PERSON"
    IP = "IP"
    LOCATION = "LOCATION"
    UNKNOWN = "UNKNOWN"

class EntityType(StrEnum):
    PERSON = "PERSON"
    PHONE = "PHONE"
    SIM = "SIM"
    ACCOUNT = "ACCOUNT"
    DEVICE = "DEVICE"
    IP = "IP"
    UPI_ID = "UPI_ID"
    CELL_TOWER = "CELL_TOWER"
    LOCATION = "LOCATION"

class RelationshipType(StrEnum):
    TRANSFERRED_TO = "TRANSFERRED_TO"
    CALLED = "CALLED"
    HAS_NUMBER = "HAS_NUMBER"
    REGISTERED_TO = "REGISTERED_TO"
    ASSOCIATED_WITH = "ASSOCIATED_WITH"
    ACCESSED = "ACCESSED"
    USED_IP = "USED_IP"
    HAS_UPI = "HAS_UPI"
    OBSERVED_AT = "OBSERVED_AT"
    OWNS = "OWNS"
    DIRECTS = "DIRECTS"
    OPERATES = "OPERATES"
    SHARES_INFRASTRUCTURE_WITH = "SHARES_INFRASTRUCTURE_WITH"
    FUNDS_FLOW_TO = "FUNDS_FLOW_TO"
    TARGETED = "TARGETED"

class Origin(StrEnum):
    DETERMINISTIC = "DETERMINISTIC"
    AI_INFERRED = "AI_INFERRED"

class Basis(StrEnum):
    OBSERVED = "OBSERVED"
    INFERRED = "INFERRED"

class Severity(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class Priority(StrEnum):
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"

class Role(StrEnum):
    COORDINATOR = "COORDINATOR"
    MULE = "MULE"
    VICTIM = "VICTIM"
    OPERATOR = "OPERATOR"
    UNKNOWN = "UNKNOWN"

class CaseStatus(StrEnum):
    CREATED = "CREATED"
    EVIDENCE_UPLOADED = "EVIDENCE_UPLOADED"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class StepState(StrEnum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    DONE = "DONE"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"
