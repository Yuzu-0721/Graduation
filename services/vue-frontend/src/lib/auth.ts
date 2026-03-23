export type UserRole = 'student' | 'teacher'

const ROLE_KEY = 'paper_detect_role'
const NAME_KEY = 'paper_detect_name'

export function setSession(name: string, role: UserRole) {
  localStorage.setItem(ROLE_KEY, role)
  localStorage.setItem(NAME_KEY, name)
}

export function getRole(): UserRole | null {
  const role = localStorage.getItem(ROLE_KEY)
  if (role === 'student' || role === 'teacher') return role
  return null
}

export function getName(): string {
  return localStorage.getItem(NAME_KEY) || ''
}

export function clearSession() {
  localStorage.removeItem(ROLE_KEY)
  localStorage.removeItem(NAME_KEY)
}
