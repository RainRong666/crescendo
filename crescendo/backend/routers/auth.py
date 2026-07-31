import re

from fastapi import APIRouter, HTTPException, status

from dto import RegisterRequest, RegisterResponse

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")

PASSWORD_MIN_LENGTH = 8


def validate_registration(payload: RegisterRequest) -> list[str]:
    errors: list[str] = []

    if not EMAIL_PATTERN.match(payload.email.strip()):
        errors.append("邮箱格式不正确。")

    password = payload.password
    if len(password) < PASSWORD_MIN_LENGTH:
        errors.append(f"密码至少需要 {PASSWORD_MIN_LENGTH} 位。")
    if not any(c.isalpha() for c in password):
        errors.append("密码必须包含至少一个字母。")
    if not any(c.isdigit() for c in password):
        errors.append("密码必须包含至少一个数字。")

    if not payload.first_name.strip():
        errors.append("名（First name）不能为空。")
    if not payload.last_name.strip():
        errors.append("姓（Last name）不能为空。")

    return errors


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest):
    errors = validate_registration(payload)

    if errors:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=errors,
        )

    return RegisterResponse(
        message="Registration successful",
        email=payload.email.strip(),
    )
