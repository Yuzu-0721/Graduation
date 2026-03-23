<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { listTasks } from '../lib/api'
import { clearSession, getName } from '../lib/auth'
import type { Task, TaskStatus } from '../lib/types'
import { useRouter } from 'vue-router'
import TaskResult from '../components/TaskResult.vue'

const router = useRouter()
const userName = ref(getName())
const tasks = ref<Task[]>([])
const selectedTask = ref<Task | null>(null)
const statusFilter = ref<'all' | TaskStatus>('all')
const keyword = ref('')
const message = ref('')

function statusLabel(status: TaskStatus) {
  if (status === 'queued') return '排队中'
  if (status === 'running') return '检测中'
  if (status === 'succeeded') return '成功'
  return '失败'
}

async function refresh() {
  try {
    const data = await listTasks(100)
    tasks.value = data.tasks
    if (!selectedTask.value && tasks.value.length) selectedTask.value = tasks.value[0]
    message.value = `已加载 ${tasks.value.length} 条任务`
  } catch (err) {
    message.value = `加载失败：${(err as Error).message}`
  }
}

const filteredTasks = computed(() => {
  return tasks.value.filter((t) => {
    const statusOk = statusFilter.value === 'all' || t.status === statusFilter.value
    const key = keyword.value.trim().toLowerCase()
    const keyOk = !key || t.id.toLowerCase().includes(key) || t.file_path.toLowerCase().includes(key)
    return statusOk && keyOk
  })
})

const stats = computed(() => ({
  total: tasks.value.length,
  running: tasks.value.filter((t) => t.status === 'running').length,
  succeeded: tasks.value.filter((t) => t.status === 'succeeded').length,
  failed: tasks.value.filter((t) => t.status === 'failed').length,
}))

function logout() {
  clearSession()
  router.push('/login')
}

onMounted(refresh)
</script>

<template>
  <div class="workspace">
    <div class="toolbar">
      <div>
        <h1>教师工作台</h1>
        <p>{{ userName || '未命名教师' }}，用于查看全量检测任务</p>
      </div>
      <div class="actions">
        <button class="ghost" @click="refresh">刷新</button>
        <button class="ghost" @click="logout">退出登录</button>
      </div>
    </div>

    <div class="summary grid4">
      <div>总任务：{{ stats.total }}</div>
      <div>进行中：{{ stats.running }}</div>
      <div>成功：{{ stats.succeeded }}</div>
      <div>失败：{{ stats.failed }}</div>
    </div>

    <div class="layout">
      <section class="card">
        <h2>筛选</h2>
        <label class="field">
          <span>状态</span>
          <select v-model="statusFilter">
            <option value="all">全部</option>
            <option value="queued">排队中</option>
            <option value="running">检测中</option>
            <option value="succeeded">成功</option>
            <option value="failed">失败</option>
          </select>
        </label>

        <label class="field">
          <span>关键词（任务ID/文件路径）</span>
          <input v-model="keyword" placeholder="输入关键字" />
        </label>

        <p class="tip">{{ message }}</p>
      </section>

      <section class="card">
        <h2>任务列表</h2>
        <ul class="task-list">
          <li
            v-for="task in filteredTasks"
            :key="task.id"
            :class="['task-item', { active: selectedTask?.id === task.id }]"
            @click="selectedTask = task"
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
        <h2>任务详情</h2>
        <TaskResult :task="selectedTask" />
      </section>
    </div>
  </div>
</template>
