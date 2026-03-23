<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { setSession } from '../lib/auth'

const router = useRouter()
const name = ref('')
const role = ref<'student' | 'teacher'>('student')
const error = ref('')

function submit() {
  if (!name.value.trim()) {
    error.value = '请输入用户名'
    return
  }
  setSession(name.value.trim(), role.value)
  router.push(role.value === 'teacher' ? '/teacher' : '/student')
}
</script>

<template>
  <div class="login-page">
    <div class="login-card">
      <h1>论文格式检测平台</h1>
      <p>登录后进入对应工作台</p>

      <label class="field">
        <span>用户名</span>
        <input v-model="name" placeholder="例如：20260001" />
      </label>

      <label class="field">
        <span>身份</span>
        <select v-model="role">
          <option value="student">学生</option>
          <option value="teacher">教师</option>
        </select>
      </label>

      <button @click="submit">进入系统</button>
      <p class="error">{{ error }}</p>
    </div>
  </div>
</template>
