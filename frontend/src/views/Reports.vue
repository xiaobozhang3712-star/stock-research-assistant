<template>
  <el-card shadow="never">
    <template #header>
      <div class="head">
        <span>AI 研判报告</span>
        <div>
          <el-input v-model="code" placeholder="股票代码，如 600519" style="width: 180px" class="mr8" clearable />
          <el-button type="primary" :loading="loading" @click="generate">生成报告</el-button>
        </div>
      </div>
    </template>

    <el-empty v-if="!reports.length" description="暂无历史报告" />

    <el-timeline v-else>
      <el-timeline-item v-for="r in reports" :key="r.id" :timestamp="r.time" placement="top">
        <el-card shadow="hover" @click="view(r)">
          <div class="report-title">{{ r.title }}</div>
          <div class="report-meta">{{ r.code }} · {{ r.rating }} · 评分 {{ r.score }}</div>
        </el-card>
      </el-timeline-item>
    </el-timeline>

    <el-drawer v-model="drawer" :title="current?.title || '研判报告'" size="50%">
      <template v-if="current">
        <div v-for="(content, title) in current.sections" :key="title" style="margin-bottom: 16px">
          <h4>{{ title }}</h4>
          <p class="content">{{ content }}</p>
        </div>
        <el-divider />
        <el-alert type="warning" :closable="false" :title="current.disclaimer || '本报告由 AI 自动生成，仅供研究参考，不构成投资建议。'" />
      </template>
    </el-drawer>
  </el-card>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { analysisApi } from '../api'

const code = ref('600519.SH')
const reports = ref([])
const loading = ref(false)
const drawer = ref(false)
const current = ref(null)

function load() {
  reports.value = JSON.parse(localStorage.getItem('reports') || '[]')
}

async function generate() {
  const c = code.value.trim()
  if (!c) {
    ElMessage.warning('请输入股票代码')
    return
  }
  loading.value = true
  try {
    const r = await analysisApi.report(c)
    const item = {
      id: Date.now(),
      code: c,
      title: r.title,
      rating: r.conclusion?.slice(0, 20) || '',
      score: '',
      sections: r.sections,
      disclaimer: r.disclaimer,
      time: new Date().toLocaleString('zh-CN')
    }
    const cur = JSON.parse(localStorage.getItem('reports') || '[]')
    cur.unshift(item)
    localStorage.setItem('reports', JSON.stringify(cur.slice(0, 20)))
    load()
    ElMessage.success('报告生成成功')
  } finally {
    loading.value = false
  }
}

function view(r) {
  current.value = r
  drawer.value = true
}

onMounted(load)
</script>

<style scoped>
.head { display: flex; justify-content: space-between; align-items: center; }
.mr8 { margin-right: 8px; }
.report-title { font-weight: 600; }
.report-meta { color: #909399; font-size: 12px; margin-top: 4px; }
.content { white-space: pre-wrap; line-height: 1.8; color: #303133; }
:deep(.el-card) { cursor: pointer; }
</style>
