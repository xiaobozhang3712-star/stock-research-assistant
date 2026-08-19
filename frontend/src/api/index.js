import axios from 'axios'
import { ElMessage } from 'element-plus'

const request = axios.create({
  baseURL: '/api/v1',
  timeout: 60000
})

request.interceptors.response.use(
  (resp) => resp.data,
  (err) => {
    ElMessage.error(err.response?.data?.detail || err.message || '请求失败')
    return Promise.reject(err)
  }
)

export const marketApi = {
  overview: () => request.get('/market/overview')
}

export const stockApi = {
  search: (q) => request.get('/stocks/search', { params: { q } }),
  detail: (code) => request.get(`/stocks/${code}`),
  kline: (code, days = 120) => request.get(`/stocks/${code}/kline`, { params: { days } })
}

export const analysisApi = {
  analyze: (code) => request.get(`/stocks/${code}/analysis`),
  risks: (code) => request.get(`/stocks/${code}/risks`),
  report: (code, payload = {}) => request.post(`/stocks/${code}/report`, { code, ...payload })
}

export default request
