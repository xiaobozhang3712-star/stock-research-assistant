<template>
  <div v-loading="store.loading">
    <!-- 顶部概览 -->
    <el-card shadow="never">
      <div class="head">
        <div>
          <span class="code">{{ store.currentCode }}</span>
          <el-tag :type="ratingType" size="large" style="margin-left: 12px">{{ store.analysis?.rating || '--' }}</el-tag>
          <span class="date" v-if="store.analysis?.trade_date">分析日 {{ store.analysis.trade_date }}</span>
        </div>
        <div class="score">
          综合评分 <b :style="{ color: scoreColor }">{{ store.analysis?.total_score ?? '--' }}</b>
        </div>
      </div>
      <el-button type="primary" :loading="store.loading" @click="store.loadAnalysis(store.currentCode)">重新分析</el-button>
      <el-button :icon="Star" @click="toggleWatch">加入自选</el-button>
    </el-card>

    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="10">
        <el-card shadow="never">
          <template #header>六维评分雷达</template>
          <RadarChart :dimensions="store.analysis?.dimensions || []" />
        </el-card>
      </el-col>
      <el-col :span="14">
        <el-card shadow="never">
          <template #header>日 K 走势（前复权）</template>
          <KlineChart :code="store.currentCode" />
        </el-card>
      </el-col>
    </el-row>

    <!-- 六维明细 -->
    <el-row :gutter="16" style="margin-top: 16px">
      <el-col v-for="d in store.analysis?.dimensions || []" :key="d.name" :span="8" style="margin-bottom: 16px">
        <el-card shadow="hover" class="dim-card">
          <div class="dim-head">
            <span class="dim-name">{{ d.name }}</span>
            <span class="dim-score" :style="{ color: dimColor(d.score) }">{{ d.score }}</span>
          </div>
          <div class="dim-summary">{{ d.summary }}</div>
          <el-tag v-for="s in d.signals.slice(0, 4)" :key="s" size="small" class="signal" effect="plain">{{ s }}</el-tag>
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
          <template #header>风险提示（{{ risks.length }} 项）</template>
          <el-empty v-if="!risks.length" description="暂未发现明显风险" :image-size="60" />
          <el-table v-else :data="risks" size="small">
            <el-table-column label="等级" width="70">
              <template #default="{ row }">
                <el-tag :type="row.level === 'high' ? 'danger' : row.level === 'medium' ? 'warning' : 'info'" size="small">
                  {{ { high: '高', medium: '中', low: '低' }[row.level] }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="title" label="风险项" />
          </el-table>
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
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Star } from '@element-plus/icons-vue'
import { useStockStore } from '../stores/stock'
import { analysisApi } from '../api'
import RadarChart from '../components/RadarChart.vue'
import KlineChart from '../components/KlineChart.vue'
import ReportView from '../components/ReportView.vue'

const route = useRoute()
const router = useRouter()
const store = useStockStore()
const showReport = ref(false)
const risks = ref([])

watch(() => route.params.code, async (code) => {
  if (!code) return
  await store.loadAnalysis(code)
  try { risks.value = await analysisApi.risks(code) } catch { risks.value = [] }
}, { immediate: true })

const ratingType = computed(() => {
  const map = { 强烈看多: 'danger', 看多: 'success', 中性: 'info', 看空: 'warning', 强烈看空: 'danger' }
  return map[store.analysis?.rating] || 'info'
})

const scoreColor = computed(() => {
  const s = store.analysis?.total_score ?? 50
  return s >= 65 ? '#67c23a' : s >= 45 ? '#e6a23c' : '#f56c6c'
})

const dimColor = (s) => (s >= 65 ? '#67c23a' : s >= 45 ? '#e6a23c' : '#f56c6c')

function toggleWatch() {
  const list = JSON.parse(localStorage.getItem('watchlist') || '[]')
  const code = store.currentCode
  const name = store.analysis?.name || code
  if (list.some((i) => i.code === code)) {
    ElMessage.info('已在自选列表中')
    return
  }
  list.push({ code, name, addedAt: Date.now() })
  localStorage.setItem('watchlist', JSON.stringify(list))
  ElMessage.success(`已将 ${name} 加入自选`)
}

watch(store.currentCode, () => {})
</script>

<style scoped>
.head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
.code { font-size: 22px; font-weight: 700; }
.date { color: #909399; font-size: 12px; margin-left: 12px; }
.score { font-size: 16px; }
.score b { font-size: 28px; margin-left: 6px; }
.summary { line-height: 1.8; color: #303133; }
.dim-card { height: 100%; }
.dim-head { display: flex; justify-content: space-between; align-items: center; }
.dim-name { font-size: 16px; font-weight: 600; }
.dim-score { font-size: 22px; font-weight: 700; }
.dim-summary { color: #606266; font-size: 13px; margin: 8px 0; min-height: 20px; }
.signal { margin: 2px 6px 2px 0; }
</style>
