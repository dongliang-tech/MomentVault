import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 60000,
  headers: { 'Accept': 'application/json' },
})

// Add auth token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('admin_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle 401 responses - redirect to login
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('admin_token')
      // Avoid redirect loop on login page itself
      if (!window.location.pathname.startsWith('/admin/login')) {
        window.location.href = '/admin/login'
      }
    }
    return Promise.reject(error)
  }
)

export default api

// Category APIs
export const categoryAPI = {
  list: () => api.get('/categories'),
  get: (id, params) => api.get(`/categories/${id}`, params ? { params } : undefined),
  create: (data) => {
    const fd = new FormData()
    fd.append('name', data.name || '')
    if (data.description) fd.append('description', data.description)
    fd.append('sort_order', data.sort_order || 0)
    fd.append('is_album', data.is_album || false)
    if (data.password) fd.append('password', data.password)
    return api.post('/categories', fd)
  },
  update: (id, data) => {
    const fd = new FormData()
    if (data.name !== undefined) fd.append('name', data.name)
    if (data.description !== undefined) fd.append('description', data.description)
    if (data.sort_order !== undefined) fd.append('sort_order', data.sort_order)
    if (data.is_album !== undefined) fd.append('is_album', data.is_album)
    if (data.password !== undefined) fd.append('password', data.password)
    return api.put(`/categories/${id}`, fd)
  },
  delete: (id) => api.delete(`/categories/${id}`),
  uploadCover: (id, file) => {
    const fd = new FormData()
    fd.append('file', file)
    return api.post(`/categories/${id}/cover`, fd)
  },
}

// Media APIs
export const mediaAPI = {
  list: (params) => api.get('/media', { params }),
  get: (id) => api.get(`/media/${id}`),
  upload: (files, categoryId, title, description) => {
    const fd = new FormData()
    files.forEach(f => fd.append('files', f))
    if (categoryId) fd.append('category_id', categoryId)
    if (title) fd.append('title', title)
    if (description) fd.append('description', description)
    return api.post('/media/upload', fd)
  },
  update: (id, data) => {
    const fd = new FormData()
    if (data.category_id !== undefined) fd.append('category_id', data.category_id ?? '')
    if (data.title !== undefined) fd.append('title', data.title)
    if (data.description !== undefined) fd.append('description', data.description)
    if (data.is_favorite !== undefined) fd.append('is_favorite', data.is_favorite)
    if (data.sort_order !== undefined) fd.append('sort_order', data.sort_order)
    return api.put(`/media/${id}`, fd)
  },
  delete: (id) => api.delete(`/media/${id}`),
  batchDelete: (ids) => {
    const fd = new FormData()
    ids.forEach(id => fd.append('ids', id))
    return api.delete('/media/batch', { data: fd, headers: { 'Content-Type': 'multipart/form-data' } })
  },
  batchUpdate: (ids, data) => {
    const fd = new FormData()
    ids.forEach(id => fd.append('ids', id))
    if (data.title !== undefined) fd.append('title', data.title)
    if (data.description !== undefined) fd.append('description', data.description)
    if (data.category_id !== undefined) fd.append('category_id', data.category_id ?? '')
    return api.put('/media/batch', fd)
  },
  download: (ids) => {
    const idStr = ids.join(',')
    window.open(`/api/media/download?ids=${idStr}`, '_blank')
  },
  toggleFavorite: (id) => api.post(`/media/${id}/favorite`),
}

// Stats APIs
export const statsAPI = {
  get: () => api.get('/stats'),
}

// Tag APIs
export const tagAPI = {
  list: () => api.get('/tags'),
  create: (name) => {
    const fd = new FormData()
    fd.append('name', name)
    return api.post('/tags', fd)
  },
  delete: (id) => api.delete(`/tags/${id}`),
  setMediaTags: (mediaId, tagIds) => {
    const fd = new FormData()
    tagIds.forEach(id => fd.append('tag_ids', id))
    return api.post(`/media/${mediaId}/tags`, fd)
  },
}
