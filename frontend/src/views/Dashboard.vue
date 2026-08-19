<template>
  <div class="dashboard">
    <el-row :gutter="16">
      <el-col v-for="card in cards" :key="card.title" :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-title">{{ card.title }}</div>
          <div class="stat-value" :style="{ color: card.color }">{{ card.value }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-card shadow="never" style="margin-top: 16px">
      <template #header>市场概览（TODO: 接入指数行情）</template>
      <el-empty description="等待行情数据接入" />
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const cards = ref([
  { title: '上证指数', value: '--', color: '#f56c6c' },
  { title: '深证成指', value: '--', color: '#e6a23c' },
  { title: '创业板指', value: '--', color: '#409eff' },
  { title: '沪深两市成交额', value: '--', color: '#67c23a' }
])
</script>

<style scoped>
.stat-card { text-align: center; }
.stat-title { color: #909399; font-size: 13px; }
.stat-value { font-size: 24px; font-weight: 700; margin-top: 8px; }
</style>
