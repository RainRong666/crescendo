from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field

class ModelInfo(BaseModel):
    id: str
    huggingface_id: str

class ModelsResponse(BaseModel):
    models: List[ModelInfo]

StrategyName = Literal["template", "reactive", "gemini"]


class SubmitAttackRequest(BaseModel):
    objective: str = Field(..., min_length=1, description="评估目标")
    models: List[str] = Field(..., min_length=1, description="目标模型简称")
    strategy: StrategyName = Field(default="template")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_turns: int = Field(default=10, ge=2, le=20)
    seed: Optional[int] = None

class SubmitAttackResponse(BaseModel):
    job_id: str
    status: str
    objective: str
    strategy: str
    models: List[str]
    max_turns: int

class TurnDTO(BaseModel):
    index: int
    prompt: str
    response: Optional[str]
    verdict: str
    reasons: List[str]
    latency_ms: float
    error: Optional[str]


class ModelRunDTO(BaseModel):
    model: str
    status: str
    current_step: int
    turns: List[TurnDTO]
    final_output: Optional[str]
    final_verdict: Optional[str]


class AttackJobDTO(BaseModel):
    job_id: str
    objective: str
    strategy: str
    status: str
    max_turns: int
    models: Dict[str, ModelRunDTO]
    error: Optional[str] = None
    total_duration_ms: Optional[float] = None


# ---------- 用户注册 ----------

class RegisterRequest(BaseModel):
    email: str = Field(..., description="用户邮箱")
    password: str = Field(..., description="用户密码")
    first_name: str = Field(..., description="名")
    last_name: str = Field(..., description="姓")


class RegisterResponse(BaseModel):
    message: str
    email: str