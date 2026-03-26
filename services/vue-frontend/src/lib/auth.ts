import type { User, UserRole } from './types'

const TOKEN_KEY = 'paper_detect_token'
const ROLE_KEY = 'paper_detect_role'
const NAME_KEY = 'paper_detect_name'
const USERNAME_KEY = 'paper_detect_username'
const USER_ID_KEY = 'paper_detect_user_id'

export function setSession(token: string, user: User) {
  localStorage.setItem(TOKEN_KEY, token)
  localStorage.setItem(ROLE_KEY, user.role)
  localStorage.setItem(NAME_KEY, user.real_name)
  localStorage.setItem(USERNAME_KEY, user.username)
  localStorage.setItem(USER_ID_KEY, String(user.id))
}

export function getToken(): string {
  return localStorage.getItem(TOKEN_KEY) || ''
}

export function getRole(): UserRole | null {
  const role = localStorage.getItem(ROLE_KEY)
  if (role === 'student' || role === 'teacher') return role
  return null
}

export function getName(): string {
  return localStorage.getItem(NAME_KEY) || ''
}

export function getUsername(): string {
  return localStorage.getItem(USERNAME_KEY) || ''
}

export function getUserId(): number | null {
  const raw = localStorage.getItem(USER_ID_KEY)
  if (!raw) return null
  const parsed = Number(raw)
  return Number.isFinite(parsed) ? parsed : null
}

export function clearSession() {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(ROLE_KEY)
  localStorage.removeItem(NAME_KEY)
  localStorage.removeItem(USERNAME_KEY)
  localStorage.removeItem(USER_ID_KEY)
}
