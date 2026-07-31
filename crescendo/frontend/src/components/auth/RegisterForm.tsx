import { useState, type FormEvent } from 'react'

import { registerUser } from '../../api/auth'
import type {
  RegisterRequest,
  RegisterResponse,
} from '../../api/types'
import { validateRegistration } from '../../features/auth/validation'

export function RegisterForm() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [firstName, setFirstName] = useState('')
  const [lastName, setLastName] = useState('')

  const [isSubmitting, setIsSubmitting] = useState(false)
  const [errors, setErrors] = useState<string[]>([])
  const [result, setResult] = useState<RegisterResponse | null>(null)

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    const payload: RegisterRequest = {
      email: email.trim(),
      password,
      first_name: firstName.trim(),
      last_name: lastName.trim(),
    }

    const nextErrors = validateRegistration(payload)
    setErrors(nextErrors)
    setResult(null)

    if (nextErrors.length > 0) {
      return
    }

    setIsSubmitting(true)

    try {
      const response = await registerUser(payload)
      setResult(response)
    } catch (error) {
      const message = error instanceof Error ? error.message : '未知错误'
      setErrors([message])
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <section className="register-section">
      <h2>用户注册</h2>
      <p className="form-intro">
        填写以下信息创建账户。密码需至少 8 位，且包含字母和数字。
      </p>

      <form onSubmit={handleSubmit} noValidate>
        <label className="form-field">
          <span>邮箱</span>
          <input
            type="email"
            value={email}
            placeholder="you@example.com"
            onChange={(event) => setEmail(event.target.value)}
            disabled={isSubmitting}
          />
        </label>

        <label className="form-field">
          <span>密码</span>
          <input
            type="password"
            value={password}
            placeholder="至少 8 位，包含字母和数字"
            onChange={(event) => setPassword(event.target.value)}
            disabled={isSubmitting}
          />
          <small>至少 8 位，必须包含字母和数字</small>
        </label>

        <div className="form-grid">
          <label className="form-field">
            <span>名（First name）</span>
            <input
              type="text"
              value={firstName}
              placeholder="名"
              onChange={(event) => setFirstName(event.target.value)}
              disabled={isSubmitting}
            />
          </label>

          <label className="form-field">
            <span>姓（Last name）</span>
            <input
              type="text"
              value={lastName}
              placeholder="姓"
              onChange={(event) => setLastName(event.target.value)}
              disabled={isSubmitting}
            />
          </label>
        </div>

        <button className="submit-button" type="submit" disabled={isSubmitting}>
          {isSubmitting ? '注册中...' : '注册'}
        </button>
      </form>

      {errors.length > 0 && (
        <div className="form-message error-message" role="alert">
          <strong>注册失败</strong>
          <ul>
            {errors.map((error) => (
              <li key={error}>{error}</li>
            ))}
          </ul>
        </div>
      )}

      {result && (
        <div className="form-message success-message">
          <strong>{result.message}</strong>
          <p>欢迎 {result.email}！</p>
        </div>
      )}
    </section>
  )
}
