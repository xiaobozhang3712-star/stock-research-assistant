<template>
  <div class="dashboard">
    <el-row :gutter="16">
      <el-col v-for="idx in indices" :key="idx.name" :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-title">{{ idx.name }}</div>
          <div class="stat-value" :style="{ color: idx.pct_change >= 0 ? '#f56c6c' : '#67c23a' }">
            {{ fmt(idx.close) }}
          </div>
          <div class="stat-pct" :style="{ color: idx.pct_change >= 0 ? '#f56c6c' : '#67c23a' }">
            {{ idx.pct_change >= 0 ? '+' : '' }}{{ idx.pct_change?.toFixed(2) }}%
          </div>
          <div class="stat-amount">成交 {{ (idx.amount / 1e8).toFixed(0) }}亿</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="8">
        <el-card shadow="never">
          <template #header>涨跌分布</template>
          <div class="breadth">
            <div class="breadth-item"><span class="dot up" />上涨 <b>{{ breadth.up }}</b></div>
            <div class="breadth-item"><span class="dot down" />下跌 <b>{{ breadth.down }}</b></div>
            <div class="breadth-item"><span class="dot flat" />平盘 <b>{{ breadth.flat }}</b></div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="16">
        <el-card shadow="never">
          <template #header>涨幅榜 Top10</template>
          <el-table :data="gainers" size="small" :show-header="false" @row-click="goStock">
            <el-table-column prop="name" width="120" />
            <el-table-column prop="code" width="110" />
            <el-table-column prop="close" align="right" />
            <el-table-column align="right">
              <template #default="{ row }">
                <span :style="{ color: '#f56c6c', fontWeight: 600 }">{{ row.pct_change >= 0 ? '+' : '' }}{{ row.pct_change?.toFixed(2) }}%</span>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { marketApi } from '../api'

const router = useRouter()
const indices = ref([])
const breadth = ref({ up: 0, down: 0, flat: 0 })
const gainers = ref([])

const fmt = (v) => (v == null ? '--' : v.toFixed(2))

function goStock(row) {
  router.push(`/stock/${row.code}`)
}

onMounted(async () => {
  const data = await marketApi.overview()
  indices.value = data.indices || []
  breadth.value = data.breadth || { up: 0, down: 0, flat: 0 }
  gainers.value = data.gainers || []
})
</script>

<style scoped>
.stat-card { text-align: center; }
.stat-title { color: #909399; font-size: 13px; }
.stat-value { font-size: 24px; font-weight: 700; margin-top: 8px; }
.stat-pct { font-size: 15px; font-weight: 600; margin-top: 4px; }
.stat-amount { color: #909399; font-size: 12px; margin-top: 4px; }
.breadth { display: flex; justify-content: space-around; padding: 12px 0; }
.breadth-item { font-size: 15px; color: #606266; }
.breadth-item b { font-size: 20px; margin-left: 4px; }
.dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; }
.dot.up { background: #f56c6c; }
.dot.down { background: #67c23a; }
.dot.flat { background: #909399; }
:deep(.el-table__row) { cursor: pointer; }
</style>
