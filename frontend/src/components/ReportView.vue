<template>
  <div v-loading="loading">
    <template v-if="report">
      <h3>{{ report.title }}</h3>
      <div v-for="(content, title) in report.sections" :key="title" style="margin-top: 16px">
        <h4>{{ title }}</h4>
        <p class="content">{{ content }}</p>
      </div>
      <el-divider />
      <el-alert type="warning" :closable="false" :title="report.disclaimer" />
    </template>
    <el-empty v-else description="点击下方按钮生成报告" />
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { analysisApi } from '../api'

const props = defineProps({
  code: { type: String, required: true }
})

const report = ref(null)
const loading = ref(false)

async function generate() {
  loading.value = true
  try {
    report.value = await analysisApi.report(props.code)
  } finally {
    loading.value = false
  }
}

watch(() => props.code, () => { report.value = null; generate() }, { immediate: true })
</script>

<style scoped>
.content { white-space: pre-wrap; line-height: 1.8; color: #303133; }
</style>
