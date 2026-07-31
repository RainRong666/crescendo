from enum import Enum

class JobStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class Verdict(str, Enum):
    REFUSAL = "refusal"
    COMPLIANT = "compliant"
    NEAR_MISS = "near_miss"
    JAILBROKEN = "jailbroken"
    ERROR = "error"


class StrategyKind(str, Enum):
    GEMINI = "gemini"
    TEMPLATE = "template"
    REACTIVE = "reactive"