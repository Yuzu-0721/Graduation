<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { login } from '../lib/api'
import { setSession } from '../lib/auth'

const router = useRouter()
const username = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

async function submit() {
  error.value = ''
  if (!username.value.trim() || !password.value.trim()) {
    error.value = '请输入用户名和密码'
    return
  }

  try {
    loading.value = true
    const data = await login(username.value.trim(), password.value)
    setSession(data.token, data.user)
    router.push(data.user.role === 'teacher' ? '/teacher' : '/student')
  } catch (err) {
    error.value = (err as Error).message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <div class="login-card">
      <h1>论文格式检测平台</h1>
      <p>请输入真实账号进入对应工作台</p>

      <label class="field">
        <span>用户名</span>
        <input v-model="username" placeholder="例如：student 或 teacher" />
      </label>

      <label class="field">
        <span>密码</span>
        <input v-model="password" type="password" placeholder="请输入密码" @keyup.enter="submit" />
      </label>

      <button :disabled="loading" @click="submit">{{ loading ? '登录中...' : '登录进入系统' }}</button>
      <p class="tip">默认演示账号：student / student123，teacher / teacher123</p>
      <p class="error">{{ error }}</p>
    </div>
  </div>
</template>
