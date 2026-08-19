import { defineStore } from 'pinia'

export const useStockStore = defineStore('stock', {
  state: () => ({
    currentCode: '600519.SH',
    analysis: null,
    loading: false
  }),
  actions: {
    async loadAnalysis(code) {
      this.loading = true
      this.currentCode = code
      try {
        const { analysisApi } = await import('../api')
        this.analysis = await analysisApi.analyze(code)
      } finally {
        this.loading = false
      }
    }
  }
})
