<template>
  <div class="gallery-page">
    <!-- Hero Section -->
    <div class="gallery-hero">
      <div class="hero-bg">
        <div class="hero-particle p1"></div>
        <div class="hero-particle p2"></div>
      </div>
      <div class="hero-content">
        <p class="hero-eyebrow">影像收藏馆</p>
        <h1 class="hero-title">MomentVault</h1>
        <p class="hero-subtitle">记录生活的每一帧美好</p>
        <div class="hero-stats">
          <div class="hero-stat">
            <span class="hero-stat-num">{{ store.stats?.total_images || 0 }}</span>
            <span class="hero-stat-label">照片</span>
          </div>
          <div class="hero-stat-divider"></div>
          <div class="hero-stat">
            <span class="hero-stat-num">{{ store.stats?.total_videos || 0 }}</span>
            <span class="hero-stat-label">视频</span>
          </div>
          <div class="hero-stat-divider"></div>
          <div class="hero-stat">
            <span class="hero-stat-num">{{ store.stats?.total_categories || 0 }}</span>
            <span class="hero-stat-label">相册</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Categories -->
    <div class="gallery-section">
      <div class="gallery-section-header">
        <div>
          <h2 class="gallery-section-title">探索相册</h2>
          <p class="gallery-section-desc">用镜头捕捉的每一个瞬间</p>
        </div>
      </div>

      <div v-if="store.loading" style="text-align:center;padding:60px">
        <div class="loading-spinner"></div>
      </div>

      <div v-else-if="store.categories.length === 0" class="empty-state">
        <div class="empty-state-icon">📸</div>
        <div class="empty-state-title">还没有内容</div>
        <div class="empty-state-desc">管理员正在上传精彩内容，敬请期待</div>
      </div>

      <div v-else class="category-masonry">
        <div
          v-for="(cat, idx) in store.categories"
          :key="cat.id"
          class="masonry-card"
          :style="{ '--delay': `${(idx % 6) * 0.08}s` }"
          @click="goToCategory(cat)"
        >
          <div class="masonry-card-media">
            <img v-if="cat.cover_url" :src="getFileUrl(cat.cover_url)" :alt="cat.name" loading="lazy" />
            <div v-else-if="cat.is_locked" class="masonry-card-lock-cover">
              <svg width="80" height="80" viewBox="0 0 64 64" fill="none">
                <rect x="14" y="28" width="36" height="26" rx="5" fill="#FFD93D" stroke="#E6B800" stroke-width="2"/>
                <circle cx="32" cy="40" r="4" fill="#333"/>
                <path d="M30 44 L32 48 L34 44" fill="#333"/>
                <path d="M22 28 V20 A10 10 0 0 1 42 20 V28" stroke="#FFD93D" stroke-width="5" fill="none" stroke-linecap="round"/>
                <path d="M22 28 V20 A10 10 0 0 1 42 20 V28" stroke="#E6B800" stroke-width="2" fill="none" stroke-linecap="round"/>
                <rect x="18" y="32" width="6" height="3" rx="1.5" fill="rgba(255,255,255,0.4)"/>
              </svg>
            </div>
            <div v-else class="masonry-card-placeholder">
              <svg viewBox="0 0 24 24" width="36" height="36" fill="none" stroke="currentColor" stroke-width="1"><rect x="3" y="3" width="18" height="18" rx="3"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/></svg>
            </div>
          </div>
          <div class="masonry-card-overlay">
            <div class="masonry-card-info">
              <h3 class="masonry-card-title">{{ cat.name }}</h3>
              <span class="masonry-card-count">{{ cat.media_count }} 件作品</span>
            </div>
            <div v-if="cat.is_locked" class="masonry-card-lock">
              <svg width="24" height="24" viewBox="0 0 64 64" fill="none">
                <!-- Lock body -->
                <rect x="14" y="28" width="36" height="26" rx="5" fill="#FFD93D" stroke="#E6B800" stroke-width="2"/>
                <!-- Keyhole -->
                <circle cx="32" cy="40" r="4" fill="#333"/>
                <path d="M30 44 L32 48 L34 44" fill="#333"/>
                <!-- Shackle -->
                <path d="M22 28 V20 A10 10 0 0 1 42 20 V28" stroke="#FFD93D" stroke-width="5" fill="none" stroke-linecap="round"/>
                <path d="M22 28 V20 A10 10 0 0 1 42 20 V28" stroke="#E6B800" stroke-width="2" fill="none" stroke-linecap="round"/>
                <!-- Highlight on lock -->
                <rect x="18" y="32" width="6" height="3" rx="1.5" fill="rgba(255,255,255,0.4)"/>
              </svg>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Recent Media -->
    <div v-if="recentMedia.length > 0" class="gallery-section">
      <div class="gallery-section-header">
        <div>
          <h2 class="gallery-section-title">最近更新</h2>
          <p class="gallery-section-desc">最新加入的影像记忆</p>
        </div>
        <div class="toolbar-right">
          <label v-if="recentMedia.length > 0" class="gallery-select-toggle" @click.stop="toggleSelectMode">
            <span class="select-checkbox" :class="{ active: selecting || recentSelectedIds.length > 0 }">
              <svg v-if="selecting || recentSelectedIds.length > 0" width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><polyline points="20 6 9 17 4 12"/></svg>
            </span>
            {{ selecting ? '取消' : '选择' }}
          </label>
        </div>
      </div>

      <div class="media-masonry">
        <div
          v-for="(item, idx) in recentMedia"
          :key="item.id"
          class="media-card"
          :class="{ 'is-video': item.media_type === 'video' }"
          :style="{ '--delay': `${(idx % 8) * 0.05}s` }"
          @click="selecting ? toggleRecentSelect(item.id) : openLightbox(item)"
        >
          <div class="media-card-image">
            <img v-if="item.thumbnail_path" :src="getFileUrl(item.thumbnail_path)" :alt="item.title" loading="lazy" />
            <div v-else class="media-card-placeholder">
              <svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="3" width="18" height="18" rx="3"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/></svg>
            </div>
          </div>
          <div v-if="item.media_type === 'video'" class="media-card-play">
            <svg viewBox="0 0 24 24" width="16" height="16" fill="white"><polygon points="8,5 19,12 8,19"/></svg>
          </div>
          <div class="media-card-info">
            <span class="media-card-name">{{ item.title || item.original_filename }}</span>
          </div>
          <!-- Selection checkbox -->
          <div v-if="selecting" class="media-card-check" @click.stop="toggleRecentSelect(item.id)">
            <span class="select-checkbox" :class="{ active: recentSelectedIds.includes(item.id) }">
              <svg v-if="recentSelectedIds.includes(item.id)" width="12" height="12" viewBox="0 0 24 24" fill="currentColor"><polyline points="20 6 9 17 4 12"/></svg>
            </span>
          </div>
        </div>
      </div>

      <!-- Selection bar for recent media -->
      <div v-if="recentSelectedIds.length > 0" class="selection-bar">
        <span>已选 <strong>{{ recentSelectedIds.length }}</strong> 项</span>
        <button class="gallery-download-btn" @click="batchDownloadRecent">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
          下载选中 ({{ recentSelectedIds.length }})
        </button>
        <button class="gallery-cancel-btn" @click="recentSelectedIds = []; selecting = false">取消选择</button>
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
        <img v-if="lightboxItem.media_type === 'image'" :src="getFileUrl(lightboxItem.file_path)" :alt="lightboxItem.title" />
        <video v-else :src="getFileUrl(lightboxItem.file_path)" controls autoplay></video>
        <button v-if="lbIndex < recentMedia.length - 1" class="lightbox-nav next" @click="navigateLightbox(1)">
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
        <!-- Info Panel -->
        <div v-if="showInfo && lightboxItem" class="lightbox-info-panel">
          <div class="info-row"><span>文件</span><span>{{ lightboxItem.original_filename }}</span></div>
          <div class="info-row"><span>类型</span><span>{{ lightboxItem.media_type === 'image' ? '图片' : '视频' }}</span></div>
          <div class="info-row" v-if="lightboxItem.width"><span>尺寸</span><span>{{ lightboxItem.width }} × {{ lightboxItem.height }}</span></div>
          <div class="info-row" v-if="lightboxItem.file_size"><span>大小</span><span>{{ formatSize(lightboxItem.file_size) }}</span></div>
          <div class="info-row" v-if="lightboxItem.created_at"><span>日期</span><span>{{ formatDate(lightboxItem.created_at) }}</span></div>
          <div class="info-row" v-if="lightboxItem.duration"><span>时长</span><span>{{ lightboxItem.duration }}秒</span></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useGalleryStore } from '../../stores/gallery'
import { mediaAPI } from '../../api'
import { ElMessage } from 'element-plus'

const router = useRouter()
const store = useGalleryStore()

const recentMedia = ref([])
const lightboxItem = ref(null)
const lbIndex = ref(0)
const showInfo = ref(false)
const selecting = ref(false)
const recentSelectedIds = ref([])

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

function goToCategory(cat) {
  router.push(`/category/${cat.id}`)
}

function openLightbox(item) {
  const idx = recentMedia.value.findIndex(m => m.id === item.id)
  if (idx >= 0) { lbIndex.value = idx; lightboxItem.value = item; showInfo.value = false }
}

function navigateLightbox(dir) {
  const newIdx = lbIndex.value + dir
  if (newIdx >= 0 && newIdx < recentMedia.value.length) {
    lbIndex.value = newIdx
    lightboxItem.value = recentMedia.value[newIdx]
    showInfo.value = false
  }
}

function downloadSingle() {
  if (!lightboxItem.value) return
  const url = getFileUrl(lightboxItem.value.file_path)
  const a = document.createElement('a')
  a.href = url
  a.download = lightboxItem.value.title || lightboxItem.value.original_filename
  a.click()
  ElMessage.success('正在下载...')
}

function toggleSelectMode() {
  selecting.value = !selecting.value
  if (!selecting.value) recentSelectedIds.value = []
}

function toggleRecentSelect(id) {
  const i = recentSelectedIds.value.indexOf(id)
  i >= 0 ? recentSelectedIds.value.splice(i, 1) : recentSelectedIds.value.push(id)
}

function batchDownloadRecent() {
  if (!recentSelectedIds.value.length) return
  mediaAPI.download(recentSelectedIds.value)
  ElMessage.success('正在下载...')
}

onMounted(async () => {
  await Promise.all([
    store.fetchStats(),
    store.fetchCategories(),
  ])
  const res = await mediaAPI.list({ page_size: 12, sort_by: 'created_at', sort_order: 'desc' })
  recentMedia.value = res.data.items || []
})
</script>

<style scoped>
/* ===== Gallery Page ===== */
.gallery-page {
  padding-bottom: 60px;
}

/* Loading */
.loading-spinner {
  width: 32px;
  height: 32px;
  margin: 0 auto;
  border: 3px solid var(--border-light);
  border-top-color: var(--accent);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* ===== Hero ===== */
.gallery-hero {
  position: relative;
  min-height: 360px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: -28px -32px 48px;
  padding: 100px 32px 70px;
  overflow: hidden;
  background: linear-gradient(160deg, #2D2A3D 0%, #3A3550 35%, #4A3F5C 65%, #5C4A5A 100%);
}

.hero-bg {
  position: absolute; inset: 0;
  overflow: hidden;
}

.hero-particle {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.15;
}

.hero-particle.p1 {
  width: 500px; height: 500px;
  background: #D4A5A5;
  top: -150px; right: -100px;
  animation: float1 10s ease-in-out infinite;
}

.hero-particle.p2 {
  width: 400px; height: 400px;
  background: #A39DA8;
  bottom: -120px; left: -80px;
  animation: float2 12s ease-in-out infinite;
}

@keyframes float1 {
  0%, 100% { transform: translate(0, 0); }
  50% { transform: translate(-40px, 30px); }
}
@keyframes float2 {
  0%, 100% { transform: translate(0, 0); }
  50% { transform: translate(40px, -30px); }
}

.hero-content {
  position: relative;
  text-align: center;
  z-index: 1;
}

.hero-eyebrow {
  font-size: 13px;
  letter-spacing: 4px;
  text-transform: uppercase;
  color: rgba(255,255,255,0.4);
  margin-bottom: 12px;
  font-weight: 500;
}

.hero-title {
  font-size: 64px;
  font-weight: 800;
  color: white;
  letter-spacing: -2px;
  margin-bottom: 8px;
  background: linear-gradient(135deg, #fff 0%, #E8E0E0 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.hero-subtitle {
  font-size: 17px;
  color: rgba(255,255,255,0.5);
  font-weight: 400;
  margin-bottom: 36px;
}

.hero-stats {
  display: inline-flex;
  align-items: center;
  gap: 32px;
  padding: 16px 32px;
  background: rgba(255,255,255,0.06);
  backdrop-filter: blur(12px);
  border-radius: 16px;
  border: 1px solid rgba(255,255,255,0.08);
}

.hero-stat { text-align: center; }
.hero-stat-num { display: block; font-size: 24px; font-weight: 700; color: white; }
.hero-stat-label { font-size: 12px; color: rgba(255,255,255,0.45); letter-spacing: 1px; }
.hero-stat-divider { width: 1px; height: 32px; background: rgba(255,255,255,0.1); }

/* ===== Category Masonry ===== */
.category-masonry {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.masonry-card {
  position: relative;
  border-radius: 16px;
  overflow: hidden;
  cursor: pointer;
  aspect-ratio: 4/3;
  background: var(--bg-card);
  box-shadow: var(--shadow-sm);
  transition: all 0.5s cubic-bezier(0.22, 1, 0.36, 1);
  animation: cardIn 0.6s ease-out both;
  animation-delay: var(--delay, 0s);
}

@keyframes cardIn {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}

.masonry-card:hover {
  transform: translateY(-6px) scale(1.01);
  box-shadow: 0 20px 60px rgba(74, 63, 92, 0.15);
}

.masonry-card-media { width: 100%; height: 100%; overflow: hidden; }

.masonry-card-lock-cover {
  width: 100%; height: 100%;
  display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, #2D2A3D 0%, #4A3F5C 50%, #5C4A5A 100%);
}

.masonry-card-media img {
  width: 100%; height: 100%; object-fit: cover;
  transition: transform 0.6s cubic-bezier(0.22, 1, 0.36, 1);
}
.masonry-card:hover .masonry-card-media img { transform: scale(1.08); }

.masonry-card-placeholder {
  width: 100%; height: 100%; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, var(--primary-lighter), var(--accent-light));
  color: var(--primary);
}

.masonry-card-overlay {
  position: absolute; inset: 0;
  background: linear-gradient(to top, rgba(26,24,30,0.7) 0%, rgba(26,24,30,0) 50%);
  display: flex; align-items: flex-end; padding: 24px;
  transition: background 0.3s ease;
}
.masonry-card:hover .masonry-card-overlay {
  background: linear-gradient(to top, rgba(26,24,30,0.8) 0%, rgba(26,24,30,0.15) 60%);
}

.masonry-card-lock {
  position: absolute;
  top: 12px;
  right: 12px;
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: rgba(0,0,0,0.3);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2;
}

.masonry-card-info { color: white; }
.masonry-card-title { font-size: 18px; font-weight: 700; margin-bottom: 4px; }
.masonry-card-count { font-size: 13px; opacity: 0.7; }

/* ===== Media Masonry ===== */
.media-masonry {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 20px;
}

@media (min-width: 1200px) {
  .media-masonry {
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  }
}

@media (min-width: 1600px) {
  .media-masonry {
    grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  }
}

.media-card {
  position: relative;
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  aspect-ratio: 1;
  background: var(--bg-card);
  box-shadow: var(--shadow-sm);
  transition: all 0.4s ease;
  animation: cardIn 0.5s ease-out both;
  animation-delay: var(--delay, 0s);
}

.media-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 28px rgba(74, 63, 92, 0.12);
}

.media-card-image { width: 100%; height: 100%; overflow: hidden; }
.media-card-image img {
  width: 100%; height: 100%; object-fit: cover;
  transition: transform 0.5s ease;
}
.media-card:hover .media-card-image img { transform: scale(1.06); }

.media-card-placeholder {
  width: 100%; height: 100%; display: flex; align-items: center; justify-content: center;
  background: var(--border-light); color: var(--text-light);
}

.media-card-play {
  position: absolute; top: 50%; left: 50%;
  transform: translate(-50%, -50%);
  width: 44px; height: 44px;
  background: rgba(0,0,0,0.5);
  backdrop-filter: blur(4px);
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  transition: all 0.3s ease;
}
.media-card:hover .media-card-play {
  background: rgba(0,0,0,0.7);
  transform: translate(-50%, -50%) scale(1.1);
}

.media-card-info {
  position: absolute; bottom: 0; left: 0; right: 0;
  padding: 40px 12px 10px;
  background: linear-gradient(transparent, rgba(26,24,30,0.7));
  opacity: 0;
  transition: opacity 0.3s ease;
}
.media-card:hover .media-card-info { opacity: 1; }

.media-card-name {
  color: white; font-size: 13px; font-weight: 500;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}

/* ===== Lightbox Info Panel ===== */
.lightbox-info-panel {
  position: absolute;
  bottom: -160px;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(26,24,30,0.9);
  backdrop-filter: blur(12px);
  border-radius: 12px;
  padding: 14px 20px;
  min-width: 280px;
  border: 1px solid rgba(255,255,255,0.08);
  animation: fadeUp 0.25s ease;
}
@keyframes fadeUp {
  from { opacity: 0; transform: translateX(-50%) translateY(8px); }
  to { opacity: 1; transform: translateX(-50%) translateY(0); }
}
.info-row {
  display: flex;
  justify-content: space-between;
  padding: 4px 0;
  font-size: 13px;
}
.info-row span:first-child { color: rgba(255,255,255,0.4); }
.info-row span:last-child { color: rgba(255,255,255,0.85); }

/* ===== Lightbox Override ===== */
:deep(.lightbox-overlay) {
  background: rgba(10, 10, 12, 0.95) !important;
}
:deep(.lightbox-content img),
:deep(.lightbox-content video) {
  border-radius: 8px;
  box-shadow: 0 24px 80px rgba(0,0,0,0.5);
}
:deep(.lightbox-close) {
  top: -44px;
  right: 0;
  color: rgba(255,255,255,0.4);
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
}
:deep(.lightbox-close:hover) { color: white; opacity: 1; }
:deep(.lightbox-nav) { color: rgba(255,255,255,0.4); background: none; border: none; cursor: pointer; padding: 8px; }
:deep(.lightbox-nav:hover) { color: white; }
:deep(.lightbox-nav.prev) { left: -48px; }
:deep(.lightbox-nav.next) { right: -48px; }

/* ===== Responsive ===== */
@media (max-width: 768px) {
  .gallery-hero {
    margin: -16px -16px 32px;
    padding: 60px 16px 50px;
    min-height: 260px;
  }
  .hero-title { font-size: 40px; }
  .hero-stats { gap: 20px; padding: 12px 20px; }
  .hero-eyebrow { font-size: 11px; }
  .category-masonry { grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); }
  .media-masonry { grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); gap: 12px; }
}

/* ===== Selection mode ===== */
.media-card-check {
  position: absolute;
  top: 8px;
  right: 8px;
  z-index: 3;
}

.selection-bar {
  margin-bottom: 20px;
  padding: 10px 16px;
  background: var(--primary-lighter);
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  gap: 14px;
  font-size: 14px;
  color: var(--primary);
  animation: fadeIn 0.2s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(-8px); }
  to { opacity: 1; transform: translateY(0); }
}

.gallery-cancel-btn {
  padding: 5px 12px;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  color: var(--text-secondary);
  background: transparent;
  cursor: pointer;
  transition: all 0.2s;
  margin-left: auto;
}

.gallery-cancel-btn:hover {
  background: rgba(0,0,0,0.06);
  color: var(--text-primary);
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 10px;
}
</style>
