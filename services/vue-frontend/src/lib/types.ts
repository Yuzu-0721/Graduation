export type UserRole = 'student' | 'teacher'

export type TaskStatus = 'queued' | 'running' | 'succeeded' | 'failed'

export type User = {
  id: number
  username: string
  real_name: string
  role: UserRole
  created_at: string | null
}

export type SectionItem = {
  index: number
  name: string
  status: 'passed' | 'failed'
  issue_count: number
  issues: string[]
}

export type Task = {
  id: string
  user_id: number | null
  user?: User | null
  file_path: string
  master_type: number
  status: TaskStatus
  created_at: string | null
  started_at: string | null
  finished_at: string | null
  duration_ms: number | null
  exit_code: number | null
  std_err: string | null
  std_out: string | null
  structured?: {
    summary?: {
      section_count: number
      failed_section_count: number
      issue_count: number
      has_issues: boolean
    }
    sections?: SectionItem[]
  } | null
  error_message: string | null
}
