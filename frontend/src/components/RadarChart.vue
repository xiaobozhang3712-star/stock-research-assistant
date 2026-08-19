<template>
  <div ref="el" style="width: 100%; height: 360px" />
</template>

<script setup>
import * as echarts from 'echarts'
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'

const props = defineProps({
  dimensions: { type: Array, default: () => [] }
})

const el = ref(null)
let chart = null

const DIM_COLORS = ['#f56c6c', '#e6a23c', '#409eff', '#67c23a', '#909399', '#9c27b0']

function render() {
  if (!chart) return
  const dims = props.dimensions
  if (!dims.length) {
    chart.clear()
    return
  }
  chart.setOption({
    tooltip: { trigger: 'item' },
    radar: {
      indicator: dims.map((d) => ({ name: d.name, max: 100 })),
      radius: '65%',
      axisName: { color: '#606266' }
    },
    series: [{
      type: 'radar',
      data: [{
        value: dims.map((d) => d.score),
        name: '综合评分',
        areaStyle: { color: 'rgba(64,158,255,0.25)' },
        lineStyle: { color: '#409eff', width: 2 },
        itemStyle: { color: DIM_COLORS[0] }
      }]
    }]
  })
}

onMounted(() => {
  chart = echarts.init(el.value)
  render()
})

watch(() => props.dimensions, render, { deep: true })

onBeforeUnmount(() => chart && chart.dispose())
</script>
