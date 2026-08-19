<template>
  <div v-loading="store.loading">
    <!-- 顶部概览 -->
    <el-card shadow="never">
      <div class="head">
        <div>
          <span class="code">{{ store.currentCode }}</span>
          <el-tag :type="ratingType" size="large" style="margin-left: 12px">{{ store.analysis?.rating || '--' }}</el-tag>
        </div>
        <div class="score">
          综合评分 <b :style="{ color: scoreColor }">{{ store.analysis?.total_score ?? '--' }}</b>
        </div>
      </div>
      <el-button type="primary" :loading="store.loading" @click="store.loadAnalysis(store.currentCode)">重新分析</el-button>
    </el-card>

    <el-row :gutter="16" style="margin-top: 16px">
      <!-- 雷达图 -->
      <el-col :span="10">
        <el-card shadow="never">
          <template #header>六维评分雷达</template>
          <RadarChart :dimensions="store.analysis?.dimensions || []" />
        </el-card>
      </el-col>
      <!-- K线 -->
      <el-col :span="14">
        <el-card shadow="never">
          <template #header>日 K 走势（TODO: 接入行情）</template>
          <KlineChart :code="store.currentCode" />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="12">
        <el-card shadow="never">
          <template #header>研判摘要</template>
          <p class="summary">{{ store.analysis?.summary || '点击"重新分析"生成研判' }}</p>
          <el-button type="warning" plain @click="showReport = true">生成 AI 研判报告</el-button>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="never">
          <template #header>风险提示（TODO: 风险引擎）</template>
          <el-empty description="暂无风险数据" :image-size="60" />
        </el-card>
      </el-col>
    </el-row>

    <el-drawer v-model="showReport" title="AI 研判报告" size="50%">
      <ReportView :code="store.currentCode" />
    </el-drawer>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useStockStore } from '../stores/stock'
import RadarChart from '../components/RadarChart.vue'
import KlineChart from '../components/KlineChart.vue'
import ReportView from '../components/ReportView.vue'

const route = useRoute()
const store = useStockStore()
const showReport = ref(false)

watch(() => route.params.code, (code) => code && store.loadAnalysis(code), { immediate: true })

const ratingType = computed(() => {
  const map = { 强烈看多: 'danger', 看多: 'success', 中性: 'info', 看空: 'warning', 强烈看空: 'danger' }
  return map[store.analysis?.rating] || 'info'
})

const scoreColor = computed(() => {
  const s = store.analysis?.total_score ?? 50
  return s >= 65 ? '#67c23a' : s >= 45 ? '#e6a23c' : '#f56c6c'
})
</script>

<style scoped>
.head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
.code { font-size: 22px; font-weight: 700; }
.score { font-size: 16px; }
.score b { font-size: 28px; margin-left: 6px; }
.summary { line-height: 1.8; color: #303133; }
</style>
