import axios from 'axios'

export const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use(config => {
  const token = localStorage.getItem('fortiv_access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const message = error.response?.data?.detail
      ?? error.response?.data?.message
      ?? error.message
      ?? 'Unable to contact the server'
    return Promise.reject(new Error(typeof message === 'string' ? message : 'Request failed'))
  },
)
