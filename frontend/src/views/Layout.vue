<template>
  <el-container class="layout">
    <el-aside width="220px" class="aside">
      <div class="logo">📊 智能投研助手</div>
      <el-menu :default-active="$route.path" router background-color="#001529" text-color="#a6adb4" active-text-color="#fff">
        <el-menu-item index="/dashboard"><el-icon><Odometer /></el-icon>投研总览</el-menu-item>
        <el-menu-item index="/watchlist"><el-icon><Star /></el-icon>自选监控</el-menu-item>
        <el-menu-item index="/reports"><el-icon><Document /></el-icon>研判报告</el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <el-input v-model="keyword" placeholder="输入股票代码/名称搜索，如 600519" clearable style="width: 320px" @keyup.enter="goSearch">
          <template #append><el-button :icon="Search" @click="goSearch" /></template>
        </el-input>
      </el-header>
      <el-main><router-view /></el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { Search } from '@element-plus/icons-vue'

const router = useRouter()
const keyword = ref('')

function goSearch() {
  if (keyword.value.trim()) {
    router.push(`/stock/${keyword.value.trim()}`)
  }
}
</script>

<style scoped>
.layout { height: 100%; }
.aside { background: #001529; }
.logo { color: #fff; font-size: 16px; font-weight: 600; padding: 18px 16px; }
.header { display: flex; align-items: center; justify-content: flex-end; border-bottom: 1px solid #eee; background: #fff; }
</style>
