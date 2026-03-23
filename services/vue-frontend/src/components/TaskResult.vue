<script setup lang="ts">
import { computed } from 'vue'
import type { Task } from '../lib/types'

const props = defineProps<{ task: Task | null }>()

const summary = computed(() => props.task?.structured?.summary)
const sections = computed(() => props.task?.structured?.sections ?? [])
</script>

<template>
  <div class="result-wrap">
    <template v-if="task">
      <div class="summary" v-if="summary">
        <div>总章节：{{ summary.section_count }}</div>
        <div>异常章节：{{ summary.failed_section_count }}</div>
        <div>问题总数：{{ summary.issue_count }}</div>
        <div>耗时：{{ task.duration_ms ?? '-' }} ms</div>
      </div>

      <div class="section" v-for="sec in sections" :key="sec.index">
        <h3>
          {{ sec.index }}. {{ sec.name }}
          <span :class="['badge', sec.status === 'passed' ? 'succeeded' : 'failed']">
            {{ sec.status === 'passed' ? '通过' : `问题 ${sec.issue_count}` }}
          </span>
        </h3>
        <ul v-if="sec.issues.length > 0">
          <li v-for="(issue, i) in sec.issues" :key="i">{{ issue }}</li>
        </ul>
      </div>

      <details class="raw-output" v-if="task.std_out">
        <summary>查看原始输出</summary>
        <pre>{{ task.std_out }}</pre>
      </details>
    </template>
    <p v-else>暂无任务</p>
  </div>
</template>
