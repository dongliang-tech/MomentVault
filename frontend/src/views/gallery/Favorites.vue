<template>
  <div class="gallery-favorites">
    <div class="gallery-section">
      <div class="gallery-section-header" style="padding-top:16px;">
        <div>
          <h2 class="gallery-section-title">收藏</h2>
          <p class="gallery-section-desc">我喜欢的影像</p>
        </div>
        <div class="toolbar-right">
          <select v-model="sortBy" class="gallery-sort-select" @change="loadFavorites">
            <option value="created_at,desc">最新优先</option>
            <option value="created_at,asc">最旧优先</option>
          </select>
          <button v-if="selectedIds.length > 0" class="gallery-download-btn" @click="batchDownload">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
            下载选中 ({{ selectedIds.length }})
          </button>
          <label v-if="items.length > 0" class="gallery-select-toggle" @click.stop>
            <span class="select-checkbox" :class="{ active: selectedIds.length > 0 }">
              <svg v-if="selectedIds.length > 0" width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><polyline points="20 6 9 17 4 12"/></svg>
            </span>
            选择
          </label>
        </div>
      </div>

      <div v-if="loading" style="text-align:center;padding:60px">
        <div class="loading-spinner"></div>
      </div>

      <div v-else-if="items.length === 0" class="empty-state">
        <div class="empty-state-icon">⭐</div>
        <div class="empty-state-title">还没有收藏</div>
        <div class="empty-state-desc">浏览时点击图片上的星标即可收藏</div>
      </div>

      <div v-else class="gallery-media-grid">
        <div
          v-for="item in items"
          :key="item.id"
          class="gallery-media-item"
          @click="selecting ? toggleSelect(item.id) : openLightbox(item)"
        >
          <div class="gallery-media-thumb">
            <img v-if="item.thumbnail_path" :src="getFileUrl(item.thumbnail_path)" :alt="item.title" loading="lazy" />
            <div v-else class="gallery-media-placeholder">
              <svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="3" width="18" height="18" rx="3"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/></svg>
            </div>
          </div>
          <div v-if="item.media_type === 'video'" class="gallery-media-badge">视频</div>
          <div v-if="selecting" class="gallery-media-check" @click.stop="toggleSelect(item.id)">
            <span class="select-checkbox" :class="{ active: selectedIds.includes(item.id) }">
              <svg v-if="selectedIds.includes(item.id)" width="12" height="12" viewBox="0 0 24 24" fill="currentColor"><polyline points="20 6 9 17 4 12"/></svg>
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- Lightbox -->
    <div v-if="lightboxItem" class="lightbox-overlay" @click.self="lightboxItem = null">
      <div class="lightbox-content">
        <button class="lightbox-close" @click="lightboxItem = null">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
        </button>
        <button v-if="lbIndex > 0" class="lightbox-nav prev" @click="navigateLightbox(-1)">
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="15 18 9 12 15 6"/></svg>
        </button>
        <img v-if="lightboxItem.media_type === 'image'" :src="getFileUrl(lightboxItem.file_path)" />
        <video v-else :src="getFileUrl(lightboxItem.file_path)" controls autoplay></video>
        <button v-if="lbIndex < items.length - 1" class="lightbox-nav next" @click="navigateLightbox(1)">
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 18 15 12 9 6"/></svg>
        </button>
        <div class="lightbox-toolbar">
          <span class="lightbox-filename">{{ lightboxItem.title || lightboxItem.original_filename }}</span>
          <div class="lightbox-toolbar-divider"></div>
          <div class="lightbox-toolbar-actions">
            <button class="lightbox-tool-btn" @click="downloadSingle" title="下载原图">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
            </button>
            <button class="lightbox-tool-btn" :class="{ active: showInfo }" @click="showInfo = !showInfo" title="详情">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>
            </button>
          </div>
        </div>
        <div v-if="showInfo && lightboxItem" class="lightbox-info-panel">
          <div class="info-row"><span>文件</span><span>{{ lightboxItem.original_filename }}</span></div>
          <div class="info-row"><span>类型</span><span>{{ lightboxItem.media_type === 'image' ? '图片' : '视频' }}</span></div>
          <div class="info-row" v-if="lightboxItem.width"><span>尺寸</span><span>{{ lightboxItem.width }} × {{ lightboxItem.height }}</span></div>
          <div class="info-row" v-if="lightboxItem.file_size"><span>大小</span><span>{{ formatSize(lightboxItem.file_size) }}</span></div>
          <div class="info-row" v-if="lightboxItem.created_at"><span>日期</span><span>{{ formatDate(lightboxItem.created_at) }}</span></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { mediaAPI } from '../../api'
import { ElMessage } from 'element-plus'

const items = ref([])
const loading = ref(true)
const lightboxItem = ref(null)
const lbIndex = ref(0)
const showInfo = ref(false)
const sortBy = ref('created_at,desc')
const selecting = ref(false)
const selectedIds = ref([])

function getFileUrl(path) { return path || '' }

function formatSize(bytes) {
  if (!bytes) return ''
  const u = ['B','KB','MB','GB']; let i = 0; let s = bytes
  while (s >= 1024 && i < u.length-1) { s /= 1024; i++ }
  return `${s.toFixed(1)} ${u[i]}`
}

function formatDate(d) {
  if (!d) return ''
  return new Date(d).toLocaleDateString('zh-CN', { year:'numeric', month:'long', day:'numeric' })
}

function toggleSelect(id) {
  const i = selectedIds.value.indexOf(id)
  i >= 0 ? selectedIds.value.splice(i, 1) : selectedIds.value.push(id)
  selecting.value = selectedIds.value.length > 0
}

function batchDownload() {
  if (!selectedIds.value.length) return
  mediaAPI.download(selectedIds.value)
  ElMessage.success('正在下载...')
}

function openLightbox(item) {
  const idx = items.value.findIndex(m => m.id === item.id)
  if (idx >= 0) { lbIndex.value = idx; lightboxItem.value = item; showInfo.value = false }
}

function navigateLightbox(dir) {
  const newIdx = lbIndex.value + dir
  if (newIdx >= 0 && newIdx < items.value.length) {
    lbIndex.value = newIdx; lightboxItem.value = items.value[newIdx]; showInfo.value = false
  }
}

function downloadSingle() {
  if (!lightboxItem.value) return
  const a = document.createElement('a')
  a.href = getFileUrl(lightboxItem.value.file_path)
  a.download = lightboxItem.value.title || lightboxItem.value.original_filename
  a.click()
}

async function loadFavorites() {
  loading.value = true
  const [sortField, sortOrder] = sortBy.value.split(',')
  try {
    const res = await mediaAPI.list({ is_favorite: true, page_size: 200, sort_by: sortField, sort_order: sortOrder })
    items.value = res.data.items || []
  } catch (e) { console.error(e) }
  loading.value = false
}

onMounted(() => { loadFavorites() })
</script>

<style scoped>
.gallery-favorites { padding-top: 8px; }
.loading-spinner {
  width: 32px; height: 32px; margin: 0 auto;
  border: 3px solid var(--border-light);
  border-top-color: var(--accent);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.toolbar-right { display: flex; align-items: center; gap: 10px; }

.gallery-sort-select {
  padding: 6px 28px 6px 12px;
  border: 1px solid var(--border);
  border-radius: 8px;
  font-size: 13px;
  color: var(--text-secondary);
  background: var(--bg-card);
  appearance: none;
  -webkit-appearance: none;
  cursor: pointer;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%23999' stroke-width='2'%3E%3Cpolyline points='6 9 12 15 18 9'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 8px center;
  transition: border-color 0.2s;
}
.gallery-sort-select:focus { outline: none; border-color: var(--primary-light); }

.gallery-download-btn {
  display: flex; align-items: center; gap: 6px;
  padding: 6px 14px;
  border: 1px solid var(--accent);
  border-radius: 8px;
  font-size: 13px;
  color: var(--accent);
  background: transparent;
  cursor: pointer;
  transition: all 0.2s;
}
.gallery-download-btn:hover { background: var(--accent); color: white; }

.gallery-select-toggle { cursor: pointer; display: flex; align-items: center; gap: 6px; font-size: 13px; color: var(--text-secondary); user-select: none; }
.select-checkbox {
  width: 20px; height: 20px; border-radius: 4px; border: 2px solid var(--border);
  display: flex; align-items: center; justify-content: center;
  transition: all 0.2s; background: var(--bg-card);
}
.select-checkbox.active { border-color: var(--accent); background: var(--accent); color: white; }
.gallery-media-check {
  position: absolute; top: 8px; right: 8px; z-index: 3;
}
</style>
