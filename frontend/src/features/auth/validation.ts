import type { RegisterRequest } from '../../api/types'

const EMAIL_PATTERN = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/

const PASSWORD_MIN_LENGTH = 8

export function validateRegistration(payload: RegisterRequest): string[] {
  const errors: string[] = []

  if (!EMAIL_PATTERN.test(payload.email.trim())) {
    errors.push('邮箱格式不正确。')
  }

  const password = payload.password
  if (password.length < PASSWORD_MIN_LENGTH) {
    errors.push(`密码至少需要 ${PASSWORD_MIN_LENGTH} 位。`)
  }
  if (!/[a-zA-Z]/.test(password)) {
    errors.push('密码必须包含至少一个字母。')
  }
  if (!/\d/.test(password)) {
    errors.push('密码必须包含至少一个数字。')
  }

  if (!payload.first_name.trim()) {
    errors.push('名（First name）不能为空。')
  }
  if (!payload.last_name.trim()) {
    errors.push('姓（Last name）不能为空。')
  }

  return errors
}
