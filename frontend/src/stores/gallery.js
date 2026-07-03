import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { categoryAPI, mediaAPI, statsAPI, tagAPI } from '../api'

export const useGalleryStore = defineStore('gallery', () => {
  // State
  const categories = ref([])
  const mediaItems = ref([])
  const currentCategory = ref(null)
  const stats = ref(null)
  const loading = ref(false)
  const totalMedia = ref(0)
  const tags = ref([])

  // Computed
  const totalCategories = computed(() => categories.value.length)
  const favoriteItems = computed(() => mediaItems.value.filter(m => m.is_favorite))

  // Actions
  async function fetchCategories() {
    try {
      const res = await categoryAPI.list()
      categories.value = res.data.categories || []
    } catch (e) {
      console.error('Failed to fetch categories:', e)
    }
  }

  async function fetchMedia(params = {}) {
    loading.value = true
    try {
      const res = await mediaAPI.list(params)
      mediaItems.value = res.data.items || []
      totalMedia.value = res.data.total || 0
      return res.data
    } catch (e) {
      console.error('Failed to fetch media:', e)
      return null
    } finally {
      loading.value = false
    }
  }

  async function fetchStats() {
    try {
      const res = await statsAPI.get()
      stats.value = res.data
    } catch (e) {
      console.error('Failed to fetch stats:', e)
    }
  }

  async function createCategory(data) {
    const res = await categoryAPI.create(data)
    await fetchCategories()
    return res.data
  }

  async function updateCategory(id, data) {
    const res = await categoryAPI.update(id, data)
    await fetchCategories()
    return res.data
  }

  async function deleteCategory(id) {
    await categoryAPI.delete(id)
    await fetchCategories()
  }

  async function uploadMedia(files, categoryId, title, description) {
    const res = await mediaAPI.upload(files, categoryId, title, description)
    return res.data
  }

  async function toggleFavorite(id) {
    const res = await mediaAPI.toggleFavorite(id)
    return res.data
  }

  async function deleteMedia(id) {
    await mediaAPI.delete(id)
    mediaItems.value = mediaItems.value.filter(m => m.id !== id)
  }

  async function batchDeleteMedia(ids) {
    await mediaAPI.batchDelete(ids)
    mediaItems.value = mediaItems.value.filter(m => !ids.includes(m.id))
  }

  async function fetchTags() {
    try {
      const res = await tagAPI.list()
      tags.value = res.data.tags || []
    } catch (e) {
      console.error('Failed to fetch tags:', e)
    }
  }

  async function createTag(name) {
    const res = await tagAPI.create(name)
    await fetchTags()
    return res.data
  }

  async function deleteTag(id) {
    await tagAPI.delete(id)
    await fetchTags()
  }

  return {
    categories,
    mediaItems,
    currentCategory,
    stats,
    loading,
    totalMedia,
    tags,
    totalCategories,
    favoriteItems,
    fetchCategories,
    fetchMedia,
    fetchStats,
    fetchTags,
    createTag,
    deleteTag,
    createCategory,
    updateCategory,
    deleteCategory,
    uploadMedia,
    toggleFavorite,
    deleteMedia,
    batchDeleteMedia,
  }
})
