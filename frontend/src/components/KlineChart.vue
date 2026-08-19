<template>
  <div ref="el" style="width: 100%; height: 360px" />
</template>

<script setup>
import * as echarts from 'echarts'
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { stockApi } from '../api'

const props = defineProps({
  code: { type: String, required: true }
})

const el = ref(null)
let chart = null

async function load() {
  try {
    const klines = await stockApi.kline(props.code, 120)
    if (!chart || !klines.length) return
    chart.setOption({
      tooltip: { trigger: 'axis' },
      grid: { left: 50, right: 20, top: 20, bottom: 30 },
      xAxis: { type: 'category', data: klines.map((k) => k.trade_date) },
      yAxis: { type: 'value', scale: true },
      dataZoom: [{ type: 'inside' }],
      series: [{
        type: 'candlestick',
        data: klines.map((k) => [k.open, k.close, k.low, k.high])
      }]
    })
  } catch {
    // 行情未接入时静默
  }
}

onMounted(() => {
  chart = echarts.init(el.value)
  load()
})

watch(() => props.code, load)

onBeforeUnmount(() => chart && chart.dispose())
</script>
