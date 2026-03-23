<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { createTask, getTask, listTasks, rerunTask, uploadFile } from '../lib/api'
import { clearSession, getName } from '../lib/auth'
import type { Task, TaskStatus } from '../lib/types'
import { useRouter } from 'vue-router'
import TaskResult from '../components/TaskResult.vue'

const router = useRouter()
const userName = ref(getName())
const loading = ref(false)
const tasks = ref<Task[]>([])
const selectedTask = ref<Task | null>(null)
const pollTimer = ref<number | null>(null)
const manualFilePath = ref('E:\\Graduation\\Papers\\test.docx')
const selectedFile = ref<File | null>(null)
const message = ref('')

function statusLabel(status: TaskStatus) {
  if (status === 'queued') return '排队中'
  if (status === 'running') return '检测中'
  if (status === 'succeeded') return '成功'
  return '失败'
}

async function refreshTasks() {
  const data = await listTasks(40)
  tasks.value = data.tasks
  if (!selectedTask.value && tasks.value.length) selectedTask.value = tasks.value[0]
}

async function createAndRunTask() {
  try {
    loading.value = true
    let filePath = manualFilePath.value.trim()
    if (selectedFile.value) {
      filePath = await uploadFile(selectedFile.value)
      manualFilePath.value = filePath
    }
    const data = await createTask(filePath)
    selectedTask.value = data.task
    message.value = `已提交任务：${data.task.id}`
    await refreshTasks()
    startPolling()
  } catch (err) {
    message.value = `提交失败：${(err as Error).message}`
  } finally {
    loading.value = false
  }
}

async function rerunCurrentTask() {
  if (!selectedTask.value) return
  try {
    loading.value = true
    const data = await rerunTask(selectedTask.value.id)
    selectedTask.value = data.task
    message.value = '任务已重新提交'
    await refreshTasks()
    startPolling()
  } catch (err) {
    message.value = `重跑失败：${(err as Error).message}`
  } finally {
    loading.value = false
  }
}

async function syncTask(taskId: string) {
  const data = await getTask(taskId)
  const idx = tasks.value.findIndex((t) => t.id === taskId)
  if (idx >= 0) tasks.value[idx] = data.task
  if (selectedTask.value?.id === taskId) selectedTask.value = data.task
}

function pickTask(task: Task) {
  selectedTask.value = task
  if (task.status === 'queued' || task.status === 'running') startPolling()
  else stopPolling()
}

function startPolling() {
  stopPolling()
  pollTimer.value = window.setInterval(async () => {
    if (!selectedTask.value) return
    await syncTask(selectedTask.value.id)
    if (selectedTask.value.status === 'succeeded' || selectedTask.value.status === 'failed') {
      stopPolling()
      await refreshTasks()
    }
  }, 3000)
}

function stopPolling() {
  if (pollTimer.value !== null) {
    window.clearInterval(pollTimer.value)
    pollTimer.value = null
  }
}

function logout() {
  clearSession()
  router.push('/login')
}

const activeTaskCount = computed(() => tasks.value.filter((t) => t.status === 'running' || t.status === 'queued').length)

onMounted(async () => {
  await refreshTasks()
})

onUnmounted(() => stopPolling())
</script>

<template>
  <div class="workspace">
    <div class="toolbar">
      <div>
        <h1>学生工作台</h1>
        <p>{{ userName || '未命名用户' }}，当前进行中任务 {{ activeTaskCount }}</p>
      </div>
      <button class="ghost" @click="logout">退出登录</button>
    </div>

    <div class="layout">
      <section class="card">
        <h2>提交检测</h2>
        <p class="tip">当前固定为：本科论文检测</p>

        <label class="field">
          <span>选择文件（可选）</span>
          <input type="file" accept=".doc,.docx" @change="(e:any) => selectedFile = e.target.files?.[0] ?? null" />
        </label>

        <label class="field">
          <span>文件路径（不上传时使用）</span>
          <input v-model="manualFilePath" />
        </label>

        <div class="actions">
          <button :disabled="loading" @click="createAndRunTask">创建并检测</button>
          <button class="ghost" :disabled="!selectedTask || loading" @click="rerunCurrentTask">重跑任务</button>
        </div>
        <p class="tip">{{ message }}</p>
      </section>

      <section class="card">
        <h2>任务历史</h2>
        <ul class="task-list">
          <li
            v-for="task in tasks"
            :key="task.id"
            :class="['task-item', { active: selectedTask?.id === task.id }]"
            @click="pickTask(task)"
          >
            <div class="line1">
              <code>{{ task.id.slice(0, 8) }}</code>
              <span :class="['badge', task.status]">{{ statusLabel(task.status) }}</span>
            </div>
            <div class="line2">{{ task.file_path }}</div>
            <div class="line3">{{ task.created_at }}</div>
          </li>
        </ul>
      </section>

      <section class="card detail">
        <h2>检测报告</h2>
        <TaskResult :task="selectedTask" />
      </section>
    </div>
  </div>
</template>
