import { getToken } from './auth'
import type { Task, User } from './types'

function authHeaders(extra?: HeadersInit): HeadersInit {
  const token = getToken()
  const headers = new Headers(extra)
  if (token) headers.set('Authorization', `Bearer ${token}`)
  return headers
}

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const merged: RequestInit = {
    ...init,
    headers: authHeaders(init?.headers),
  }
  const res = await fetch(url, merged)
  const data = await res.json()
  if (!res.ok || data.success === false) {
    throw new Error(data.error || data.message || `Request failed: ${res.status}`)
  }
  return data as T
}

export async function login(username: string, password: string) {
  return request<{ success: boolean; token: string; user: User }>('/api/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  })
}

export async function getMe() {
  return request<{ success: boolean; user: User }>('/api/auth/me')
}

export async function uploadFile(file: File): Promise<string> {
  const form = new FormData()
  form.append('file', file)
  const res = await fetch('/api/upload', {
    method: 'POST',
    body: form,
    headers: authHeaders(),
  })
  const data = await res.json()
  if (!res.ok || data.success === false) {
    throw new Error(data.error || '上传失败')
  }
  return data.file_path as string
}

export async function createTask(filePath: string) {
  return request<{ success: boolean; task: Task }>('/api/tasks', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ file_path: filePath, auto_start: true }),
  })
}

export async function rerunTask(taskId: string) {
  return request<{ success: boolean; task: Task }>(`/api/tasks/${taskId}/run`, { method: 'POST' })
}

export async function getTask(taskId: string) {
  return request<{ success: boolean; task: Task }>(`/api/tasks/${taskId}`)
}

export async function listTasks(limit = 50) {
  return request<{ success: boolean; tasks: Task[] }>(`/api/tasks?limit=${limit}`)
}

export async function checkBackend() {
  return request<{ connected: boolean }>('/health/db', { headers: {} })
}
