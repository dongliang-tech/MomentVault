<template>
  <div class="gallery-category">
    <!-- Loading -->
    <div v-if="loading" style="text-align:center;padding:80px">
      <div class="loading-spinner"></div>
    </div>

    <!-- Error: Not Found -->
    <div v-else-if="!category && !locked" class="empty-state">
      <div class="empty-state-icon">🔍</div>
      <div class="empty-state-title">相册不存在</div>
      <el-button @click="$router.push('/')">返回首页</el-button>
    </div>

    <!-- Password required -->
    <div v-else-if="locked" class="empty-state">
      <div class="empty-state-icon">
        <svg width="64" height="64" viewBox="0 0 64 64" fill="none">
          <!-- Lock body -->
          <rect x="14" y="28" width="36" height="26" rx="5" fill="#FFD93D" stroke="#E6B800" stroke-width="2"/>
          <!-- Keyhole -->
          <circle cx="32" cy="40" r="4" fill="#333"/>
          <path d="M30 44 L32 48 L34 44" fill="#333"/>
          <!-- Shackle -->
          <path d="M22 28 V20 A10 10 0 0 1 42 20 V28" stroke="#FFD93D" stroke-width="5" fill="none" stroke-linecap="round"/>
          <path d="M22 28 V20 A10 10 0 0 1 42 20 V28" stroke="#E6B800" stroke-width="2" fill="none" stroke-linecap="round"/>
          <!-- Highlight -->
          <rect x="18" y="32" width="6" height="3" rx="1.5" fill="rgba(255,255,255,0.4)"/>
        </svg>
      </div>
      <div class="empty-state-title">此相册已加密</div>
      <div class="empty-state-desc">请输入密码后查看</div>
      <div style="margin-top: 16px; display: flex; gap: 8px; align-items: center;">
        <el-input v-model="passwordInput" type="password" placeholder="请输入密码" style="width: 200px;" show-password :disabled="isLockedOut" :class="{ 'locked-input': isLockedOut }" @keyup.enter="unlock" />
        <el-button type="primary" @click="unlock" :disabled="isLockedOut">验证</el-button>
      </div>
      <!-- Lockout countdown -->
      <div v-if="isLockedOut" class="lockout-message">
        <span>密码错误次数过多，请 <strong>{{ lockoutCountdown }}</strong> 秒后再试</span>
      </div>
      <p v-else-if="passwordError" style="color: var(--danger); margin-top: 8px; font-size: 13px;">{{ passwordError }}</p>
    </div>

    <template v-else-if="category">
      <!-- Category Header -->
      <div class="category-hero" v-if="category.cover_url" :style="{ backgroundImage: `url(${getFileUrl(category.cover_url)})` }">
        <div class="category-hero-overlay">
          <div class="category-hero-content">
            <p class="hero-eyebrow">相册</p>
            <h1 class="category-hero-title">{{ category.name }}</h1>
            <p v-if="category.description" class="category-hero-desc">{{ category.description }}</p>
            <span class="category-hero-count">{{ totalItems }} 件作品</span>
          </div>
        </div>
      </div>
      <div v-else class="category-hero-simple">
        <p class="hero-eyebrow">相册</p>
        <h1>{{ category.name }}</h1>
        <p v-if="category.description" class="text-secondary">{{ category.description }}</p>
        <span class="count-badge">{{ totalItems }} 件作品</span>
      </div>

      <!-- Toolbar -->
      <div class="category-toolbar">
        <div class="toolbar-left">
          <span class="toolbar-count">共 <strong>{{ totalItems }}</strong> 件作品</span>
        </div>
        <div class="toolbar-right">
          <select v-model="sortBy" class="gallery-sort-select" @change="loadMedia">
            <option value="created_at,desc">最新优先</option>
            <option value="created_at,asc">最旧优先</option>
            <option value="title,asc">名称 A-Z</option>
            <option value="title,desc">名称 Z-A</option>
          </select>
          <label v-if="items.length > 0" class="gallery-select-toggle" @click.stop="toggleSelectMode">
            <span class="select-checkbox" :class="{ active: selecting || selectedIds.length > 0 }">
              <svg v-if="selecting || selectedIds.length > 0" width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><polyline points="20 6 9 17 4 12"/></svg>
            </span>
            {{ selecting ? '取消' : '选择' }}
          </label>
        </div>
      </div>

      <!-- Media Grid -->
      <div v-if="items.length === 0" class="empty-state" style="padding:60px">
        <div class="empty-state-icon">📸</div>
        <div class="empty-state-title">这个相册还没有内容</div>
      </div>

      <div v-else class="gallery-media-grid">
        <div
          v-for="item in items"
          :key="item.id"
          class="gallery-media-item"
          :class="{ 'has-checkbox': selecting }"
          @click="selecting ? toggleSelect(item.id) : openLightbox(item)"
        >
          <div class="gallery-media-thumb">
            <img v-if="item.thumbnail_path" :src="getFileUrl(item.thumbnail_path)" :alt="item.title" loading="lazy" />
            <div v-else class="gallery-media-placeholder">
              <svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="3" width="18" height="18" rx="3"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/></svg>
            </div>
          </div>
          <div v-if="item.media_type === 'video'" class="gallery-media-badge">视频</div>
          <!-- Selection checkbox -->
          <div v-if="selecting" class="gallery-media-check" @click.stop="toggleSelect(item.id)">
            <span class="select-checkbox" :class="{ active: selectedIds.includes(item.id) }">
              <svg v-if="selectedIds.includes(item.id)" width="12" height="12" viewBox="0 0 24 24" fill="currentColor"><polyline points="20 6 9 17 4 12"/></svg>
            </span>
          </div>
        </div>
      </div>

      <!-- Selection bar -->
      <div v-if="selectedIds.length > 0" class="selection-bar" style="margin-bottom: 16px;">
        <span>已选 <strong>{{ selectedIds.length }}</strong> 项</span>
        <button class="gallery-download-btn" @click="batchDownload">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
          下载选中 ({{ selectedIds.length }})
        </button>
        <button class="gallery-cancel-btn" @click="selectedIds = []; selecting = false">取消选择</button>
      </div>

      <!-- Pagination -->
      <div v-if="totalPages > 1" style="display:flex;justify-content:center;margin-top:32px">
        <el-pagination v-model:current-page="currentPage" :page-size="pageSize" :total="totalItems" layout="prev,pager,next" background @current-change="loadMedia" />
      </div>
    </template>

    <!-- Lightbox -->
    <div v-if="lightboxItem" class="lightbox-overlay" @click.self="lightboxItem = null">
      <div class="lightbox-content">
        <button class="lightbox-close" @click="lightboxItem = null">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
        </button>
        <button v-if="lbIndex > 0" class="lightbox-nav prev" @click="navigateLightbox(-1)">
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="15 18 9 12 15 6"/></svg>
        </button>
        <img v-if="lightboxItem.media_type === 'image'" :src="getFileUrl(lightboxItem.file_path)" :alt="lightboxItem.title" />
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
import { useRoute } from 'vue-router'
import { categoryAPI, mediaAPI } from '../../api'
import { ElMessage } from 'element-plus'

const route = useRoute()

const category = ref(null)
const items = ref([])
const loading = ref(true)
const currentPage = ref(1)
const pageSize = ref(48)
const totalItems = ref(0)
const totalPages = ref(0)
const lightboxItem = ref(null)
const lbIndex = ref(0)
const showInfo = ref(false)
const sortBy = ref('created_at,desc')
const selecting = ref(false)
const selectedIds = ref([])
const locked = ref(false)
const passwordInput = ref('')
const passwordError = ref('')
const isLockedOut = ref(false)
const lockoutCountdown = ref(0)
let lockoutTimer = null

// Store passwords in sessionStorage so user doesn't re-enter within 30 min
const PW_STORAGE_KEY_PREFIX = 'album_pw_'

function getStoredPassword(categoryId) {
  const raw = sessionStorage.getItem(PW_STORAGE_KEY_PREFIX + categoryId)
  if (!raw) return ''
  try {
    const entry = JSON.parse(raw)
    if (Date.now() < entry.expiresAt) return entry.password
    sessionStorage.removeItem(PW_STORAGE_KEY_PREFIX + categoryId)
  } catch {}
  return ''
}

function setStoredPassword(categoryId, password) {
  const expiresAt = Date.now() + 30 * 60 * 1000 // 30 minutes
  sessionStorage.setItem(PW_STORAGE_KEY_PREFIX + categoryId, JSON.stringify({ password, expiresAt }))
}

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

function toggleSelectMode() {
  selecting.value = !selecting.value
  if (!selecting.value) selectedIds.value = []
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

async function loadMedia() {
  loading.value = true
  try {
    const [sortField, sortOrder] = sortBy.value.split(',')
    const params = {
      category_id: route.params.id, page: currentPage.value, page_size: pageSize.value,
      sort_by: sortField, sort_order: sortOrder,
    }
    // Pass password if we have one (unlocked album)
    if (passwordInput.value) {
      params.password = passwordInput.value
    }
    const res = await mediaAPI.list(params)
    items.value = res.data.items || []
    totalItems.value = res.data.total || 0
    totalPages.value = res.data.total_pages || 0
  } catch (e) {
    console.error('loadMedia error:', e)
    // Only show locked state if we haven't unlocked yet
    if (e.response && e.response.status === 403 && !category.value) {
      locked.value = true
    }
  }
  loading.value = false
}

async function loadCategory() {
  loading.value = true
  locked.value = false
  passwordError.value = ''
  // Don't clear lockout state on page reload — it's per-server state
  try {
    const cachedPw = getStoredPassword(route.params.id)
    if (cachedPw) {
      passwordInput.value = cachedPw
    }
    // If we have a cached password, pass it so backend recognizes us
    const params = cachedPw ? { password: cachedPw } : undefined
    const res = await categoryAPI.get(route.params.id, params)
    category.value = res.data
    loading.value = false
    await loadMedia()
  } catch (e) {
    if (e.response && e.response.status === 403) {
      locked.value = true
      loading.value = false
    } else if (e.response && e.response.status === 429) {
      locked.value = true
      loading.value = false
      startLockoutCountdown(e.response.data.detail || '')
    } else {
      category.value = null
      loading.value = false
    }
  }
}

async function unlock() {
  if (!passwordInput.value) return
  passwordError.value = ''
  clearLockout()
  try {
    const res = await categoryAPI.get(route.params.id, { password: passwordInput.value })
    category.value = res.data
    locked.value = false
    // Cache the password in sessionStorage for 30 minutes
    setStoredPassword(route.params.id, passwordInput.value)
    // Small delay to let Vue update the DOM, then load media with password
    await loadMedia()
  } catch (e) {
    if (e.response && e.response.status === 429) {
      startLockoutCountdown(e.response.data.detail || '')
    } else if (e.response && e.response.status === 403) {
      passwordError.value = e.response.data.detail || '密码错误'
    }
  }
}

function startLockoutCountdown(msg) {
  isLockedOut.value = true
  passwordError.value = ''
  // Parse remaining seconds from backend message or default to 300
  const match = msg.match(/(\d+)\s*秒/)
  let remaining = match ? parseInt(match[1]) : 300
  if (isNaN(remaining) || remaining <= 0) remaining = 300
  lockoutCountdown.value = remaining
  if (lockoutTimer) clearInterval(lockoutTimer)
  lockoutTimer = setInterval(() => {
    lockoutCountdown.value--
    if (lockoutCountdown.value <= 0) {
      clearInterval(lockoutTimer)
      lockoutTimer = null
      isLockedOut.value = false
    }
  }, 1000)
}

function clearLockout() {
  if (lockoutTimer) {
    clearInterval(lockoutTimer)
    lockoutTimer = null
  }
  isLockedOut.value = false
  lockoutCountdown.value = 0
}

watch(() => route.params.id, () => {
  currentPage.value = 1
  clearLockout()
  passwordInput.value = getStoredPassword(route.params.id) || ''
  loadCategory()
})
onMounted(() => { loadCategory() })
</script>

<style scoped>
.loading-spinner {
  width: 32px; height: 32px; margin: 0 auto;
  border: 3px solid var(--border-light);
  border-top-color: var(--accent);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.hero-eyebrow {
  font-size: 12px; letter-spacing: 3px; text-transform: uppercase;
  color: var(--text-light); margin-bottom: 8px; font-weight: 500;
}
.text-secondary { color: var(--text-secondary); }

.category-hero {
  position: relative; height: 320px;
  border-radius: 16px; overflow: hidden; margin-bottom: 24px;
  background-size: cover; background-position: center;
}
.category-hero-overlay {
  position: absolute; inset: 0;
  background: linear-gradient(to top, rgba(26,24,30,0.8) 0%, rgba(26,24,30,0.1) 60%);
  display: flex; align-items: flex-end; padding: 40px;
}
.category-hero-content { color: white; }
.category-hero-title { font-size: 32px; font-weight: 800; letter-spacing: -1px; margin-bottom: 6px; }
.category-hero-desc { font-size: 15px; opacity: 0.8; margin-bottom: 6px; }
.category-hero-count { font-size: 13px; opacity: 0.6; }

.category-hero-simple { padding: 32px 0 20px; border-bottom: 1px solid var(--border-light); margin-bottom: 20px; }
.category-hero-simple h1 { font-size: 28px; font-weight: 700; color: var(--text-primary); margin-bottom: 6px; }
.count-badge { font-size: 13px; color: var(--text-light); }

/* Toolbar */
.category-toolbar {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 20px; gap: 12px;
}
.toolbar-count { font-size: 14px; color: var(--text-secondary); }
.toolbar-right { display: flex; align-items: center; gap: 10px; }

/* Sort select */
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

/* Selection toggle */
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

/* Lockout */
.locked-input {
  background: var(--border-light) !important;
  color: var(--text-light) !important;
  cursor: not-allowed !important;
  opacity: 0.6;
}
.lockout-message {
  margin-top: 12px;
  padding: 8px 16px;
  background: rgba(255, 77, 77, 0.1);
  border: 1px solid rgba(255, 77, 77, 0.3);
  border-radius: 8px;
  color: var(--danger);
  font-size: 14px;
  text-align: center;
  animation: fadeIn 0.3s ease;
}

/* Responsive */
@media (max-width: 768px) {
  .category-hero { height: 220px; }
  .category-hero-title { font-size: 24px; }
  .category-toolbar { flex-wrap: wrap; }
}
@media (max-width: 480px) {
  .category-hero { height: 180px; border-radius: 12px; }
}
</style>
