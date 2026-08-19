<template>
  <el-card shadow="never">
    <template #header>
      <div class="head">
        <span>自选监控</span>
        <el-input v-model="keyword" placeholder="代码/名称，回车添加" style="width: 240px" clearable @keyup.enter="add">
          <template #append><el-button :icon="Plus" @click="add" /></template>
        </el-input>
      </div>
    </template>

    <el-empty v-if="!list.length" description="暂无自选股，搜索添加" />
    <el-table v-else :data="list" @row-click="goDetail">
      <el-table-column prop="code" label="代码" width="120" />
      <el-table-column prop="name" label="名称" width="140" />
      <el-table-column prop="score" label="综合评分" width="120">
        <template #default="{ row }">
          <span v-if="row.score != null" :style="{ color: scoreColor(row.score), fontWeight: 600 }">{{ row.score }}</span>
          <span v-else class="muted">未分析</span>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="100">
        <template #default="{ row }">
          <el-button size="small" type="danger" link @click.stop="remove(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
  </el-card>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { stockApi, analysisApi } from '../api'

const router = useRouter()
const keyword = ref('')
const list = ref([])

const scoreColor = (s) => (s >= 65 ? '#67c23a' : s >= 45 ? '#e6a23c' : '#f56c6c')

function load() {
  list.value = JSON.parse(localStorage.getItem('watchlist') || '[]')
}

async function add() {
  const q = keyword.value.trim()
  if (!q) return
  const res = await stockApi.search(q)
  if (!res.items.length) {
    ElMessage.warning('未找到该股票')
    return
  }
  const item = res.items[0]
  const cur = JSON.parse(localStorage.getItem('watchlist') || '[]')
  if (cur.some((i) => i.code === item.code)) {
    ElMessage.info('已在自选列表中')
    return
  }
  cur.push({ code: item.code, name: item.name, addedAt: Date.now() })
  localStorage.setItem('watchlist', JSON.stringify(cur))
  keyword.value = ''
  load()
  ElMessage.success(`已添加 ${item.name}`)
}

function remove(row) {
  list.value = list.value.filter((i) => i.code !== row.code)
  localStorage.setItem('watchlist', JSON.stringify(list.value))
}

async function refreshScores() {
  for (const item of list.value) {
    try {
      const a = await analysisApi.analyze(item.code)
      item.score = a.total_score
    } catch { /* 忽略单只失败 */ }
  }
  localStorage.setItem('watchlist', JSON.stringify(list.value))
}

function goDetail(row) {
  router.push(`/stock/${row.code}`)
}

onMounted(() => {
  load()
  refreshScores()
})
</script>

<style scoped>
.head { display: flex; justify-content: space-between; align-items: center; }
.muted { color: #c0c4cc; }
:deep(.el-table__row) { cursor: pointer; }
</style>
