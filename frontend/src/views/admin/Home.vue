<template>
  <div class="admin-page">
    <!-- Stats -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-card-header">
          <div class="stat-card-icon purple"><el-icon><PictureFilled /></el-icon></div>
        </div>
        <div class="stat-card-value">{{ store.stats?.total_images || 0 }}</div>
        <div class="stat-card-label">图片</div>
      </div>
      <div class="stat-card">
        <div class="stat-card-header">
          <div class="stat-card-icon pink"><el-icon><VideoCameraFilled /></el-icon></div>
        </div>
        <div class="stat-card-value">{{ store.stats?.total_videos || 0 }}</div>
        <div class="stat-card-label">视频</div>
      </div>
      <div class="stat-card">
        <div class="stat-card-header">
          <div class="stat-card-icon green"><el-icon><FolderOpened /></el-icon></div>
        </div>
        <div class="stat-card-value">{{ store.stats?.total_categories || 0 }}</div>
        <div class="stat-card-label">分类</div>
      </div>
      <div class="stat-card">
        <div class="stat-card-header">
          <div class="stat-card-icon amber"><el-icon><DataBoard /></el-icon></div>
        </div>
        <div class="stat-card-value">{{ formatSize(store.stats?.total_size || 0) }}</div>
        <div class="stat-card-label">占用空间</div>
      </div>
    </div>

    <!-- Quick Actions -->
    <el-card shadow="never" style="margin-bottom: 24px;">
      <div style="display: flex; gap: 12px; flex-wrap: wrap;">
        <el-button type="primary" @click="showCreateDialog = true">
          <el-icon><Plus /></el-icon>新建分类
        </el-button>
        <el-button plain @click="$router.push('/admin/upload')">
          <el-icon><UploadFilled /></el-icon>上传文件
        </el-button>
        <el-button plain @click="$router.push('/admin/search')">
          <el-icon><Search /></el-icon>搜索管理
        </el-button>
        <el-button plain @click="$router.push('/admin/favorites')">
          <el-icon><StarFilled /></el-icon>收藏管理
        </el-button>
      </div>
    </el-card>

    <!-- Categories -->
    <div class="section-header">
      <div class="section-title">
        <el-icon><FolderOpened /></el-icon>分类管理
        <span class="section-title-count">({{ store.categories.length }})</span>
      </div>
    </div>

    <div v-if="selectedCatIds.length > 0" class="selection-bar">
      <span>已选分类 <strong>{{ selectedCatIds.length }}</strong> 个</span>
      <el-button size="small" type="danger" @click="batchDeleteCategories">删除选中分类</el-button>
      <el-button text size="small" @click="selectedCatIds = []">取消</el-button>
    </div>

    <div class="admin-category-grid">
      <div
        v-for="cat in store.categories"
        :key="cat.id"
        class="admin-cat-card"
        :class="{ selected: selectedCatIds.includes(cat.id) }"
      >
        <div style="cursor:pointer;" @click="$router.push(`/admin/category/${cat.id}`)">
          <img v-if="cat.cover_url" :src="getFileUrl(cat.cover_url)" class="admin-cat-cover" />
          <div v-else-if="cat.is_locked" class="admin-cat-lock-placeholder">
            <svg width="40" height="40" viewBox="0 0 64 64" fill="none">
              <rect x="14" y="28" width="36" height="26" rx="5" fill="#FFD93D" stroke="#E6B800" stroke-width="2"/>
              <circle cx="32" cy="40" r="4" fill="#333"/>
              <path d="M30 44 L32 48 L34 44" fill="#333"/>
              <path d="M22 28 V20 A10 10 0 0 1 42 20 V28" stroke="#FFD93D" stroke-width="5" fill="none" stroke-linecap="round"/>
              <path d="M22 28 V20 A10 10 0 0 1 42 20 V28" stroke="#E6B800" stroke-width="2" fill="none" stroke-linecap="round"/>
              <rect x="18" y="32" width="6" height="3" rx="1.5" fill="rgba(255,255,255,0.4)"/>
            </svg>
          </div>
          <div v-else class="admin-cat-placeholder">
            <el-icon :size="36"><FolderOpened /></el-icon>
          </div>
          <div class="admin-cat-body">
            <div class="admin-cat-name">{{ cat.name }}</div>
            <div class="admin-cat-meta">{{ cat.media_count || 0 }} 个文件</div>
          </div>
        </div>
        <div class="admin-cat-actions" @click.stop>
          <el-checkbox v-if="cat.media_count > 0" :model-value="selectedCatIds.includes(cat.id)" @change="toggleCatSelect(cat.id)" style="margin-right:4px;" />
          <el-button circle size="small" @click="editCategory(cat)">
            <el-icon><Edit /></el-icon>
          </el-button>
          <el-button circle size="small" type="danger" @click="confirmDelete(cat)">
            <el-icon><Delete /></el-icon>
          </el-button>
        </div>
      </div>
    </div>

    <!-- Recent Uploads -->
    <div class="section-header" style="margin-top: 32px;">
      <div class="section-title">
        <el-icon><Clock /></el-icon>最近上传
        <span class="section-title-count">({{ recentMedia.length }})</span>
      </div>
    </div>

    <div v-if="recentSelectedIds.length > 0" class="selection-bar">
      <span>已选 <strong>{{ recentSelectedIds.length }}</strong> 项</span>
      <el-button size="small" type="primary" @click="showMoveRecentDialog = true">
        <el-icon><FolderOpened /></el-icon>移动到...
      </el-button>
      <el-button size="small" type="danger" @click="batchDeleteRecent">删除选中</el-button>
      <el-button size="small" @click="batchDownloadRecent">
        <el-icon><Download /></el-icon>下载
      </el-button>
      <el-button text size="small" @click="recentSelectedIds = []">取消</el-button>
    </div>

    <div class="media-grid">
      <div
        v-for="item in recentMedia"
        :key="item.id"
        class="media-item"
        :class="{ selected: recentSelectedIds.includes(item.id) }"
        @click="openLightbox(item)"
      >
        <img v-if="item.thumbnail_path" :src="getFileUrl(item.thumbnail_path)" class="media-item-thumb" loading="lazy" />
        <div v-else class="media-item-thumb" style="background:var(--border-light);display:flex;align-items:center;justify-content:center;">
          <el-icon style="font-size:36px;color:var(--text-light)"><VideoCamera /></el-icon>
        </div>
        <div class="media-item-actions-hover" style="position:absolute;top:8px;left:8px;z-index:5;opacity:0;transition:opacity 0.2s" @click.stop>
          <button class="cute-delete-btn" @click="deleteSingleRecent(item)" title="删除">🗑️</button>
        </div>
        <div class="media-item-type-badge">
          <el-icon :size="12"><VideoCamera v-if="item.media_type === 'video'" /><PictureFilled v-else /></el-icon>
          {{ item.media_type === 'video' ? '视频' : '图片' }}
        </div>
        <div class="media-item-check" @click.stop>
          <el-checkbox :model-value="recentSelectedIds.includes(item.id)" @change="toggleRecentSelect(item.id)" />
        </div>
        <div class="media-item-fav" :class="{active:item.is_favorite}" @click.stop="toggleFav(item)">
          <el-icon :size="18"><StarFilled v-if="item.is_favorite" /><Star v-else /></el-icon>
        </div>
        <div class="media-item-info">
          <div class="media-item-name">{{ item.title || item.original_filename }}</div>
          <div class="media-item-detail">{{ formatDate(item.created_at) }} · {{ getCategoryName(item.category_id) }}</div>
        </div>
      </div>
    </div>

    <!-- Lightbox -->
    <div v-if="lightboxItem" class="lightbox-overlay" @click.self="lightboxItem = null">
      <div class="lightbox-content">
        <button class="lightbox-close" @click="lightboxItem = null">✕</button>
        <button v-if="lbIndex > 0" class="lightbox-nav prev" @click="navigateLightbox(-1)">‹</button>
        <img v-if="lightboxItem.media_type === 'image'" :src="getFileUrl(lightboxItem.file_path)" />
        <video v-else :src="getFileUrl(lightboxItem.file_path)" controls autoplay></video>
        <button v-if="lbIndex < recentMedia.length - 1" class="lightbox-nav next" @click="navigateLightbox(1)">›</button>
        <div class="lightbox-info">{{ lightboxItem.title || lightboxItem.original_filename }}</div>
      </div>
    </div>

    <!-- Create Dialog -->
    <el-dialog v-model="showCreateDialog" title="新建分类" width="420px" :close-on-click-modal="false">
      <el-form :model="form" label-position="top">
        <el-form-item label="名称" required><el-input v-model="form.name" maxlength="50" show-word-limit /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" :rows="2" maxlength="200" show-word-limit /></el-form-item>
        <el-form-item label="排序"><el-input-number v-model="form.sort_order" :min="0" :max="999" /></el-form-item>
        <el-form-item label="私密相册"><el-switch v-model="form.is_album" /></el-form-item>
        <el-form-item v-if="form.is_album" label="密码"><el-input v-model="form.password" type="password" show-password /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="doCreate">创建</el-button>
      </template>
    </el-dialog>

    <!-- Edit Dialog -->
    <el-dialog v-model="showEditDialog" title="编辑分类" width="420px">
      <el-form :model="editForm" label-position="top">
        <el-form-item label="名称" required><el-input v-model="editForm.name" maxlength="50" show-word-limit /></el-form-item>
        <el-form-item label="描述"><el-input v-model="editForm.description" type="textarea" :rows="2" maxlength="200" show-word-limit /></el-form-item>
        <el-form-item label="排序"><el-input-number v-model="editForm.sort_order" :min="0" :max="999" /></el-form-item>
        <el-form-item label="私密相册"><el-switch v-model="editForm.is_album" @change="onEditAlbumChange" /></el-form-item>
        <el-form-item v-if="editForm.is_album" label="新密码（留空则不修改）"><el-input v-model="editForm.password" type="password" show-password placeholder="留空保持原密码" /></el-form-item>
        <el-form-item label="封面">
          <el-upload :auto-upload="false" :show-file-list="false" accept="image/*" @change="onCoverChange">
            <el-button plain><el-icon><Upload /></el-icon>上传封面</el-button>
          </el-upload>
          <img v-if="editCoverPreview" :src="editCoverPreview" style="width:100%;max-height:140px;object-fit:cover;border-radius:8px;margin-top:8px;" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="doEdit">保存</el-button>
      </template>
    </el-dialog>

    <!-- Move Recent Dialog -->
    <el-dialog v-model="showMoveRecentDialog" title="移动到分类" width="400px">
      <p style="margin-bottom:12px;">选中 {{ recentSelectedIds.length }} 项，选择目标分类：</p>
      <el-radio-group v-model="moveTargetId" style="display:flex;flex-direction:column;gap:8px;">
        <el-radio
          v-for="cat in store.categories"
          :key="cat.id"
          :label="cat.id"
          style="margin-right:0;padding:10px 14px;border:1px solid var(--border-light);border-radius:8px;"
        >
          <span style="font-weight:500;">{{ cat.name }}</span>
          <span style="color:var(--text-light);font-size:12px;margin-left:8px;">{{ cat.media_count || 0 }} 个文件</span>
        </el-radio>
      </el-radio-group>
      <template #footer>
        <el-button @click="showMoveRecentDialog = false">取消</el-button>
        <el-button type="primary" @click="doMoveRecent" :disabled="!moveTargetId">确定移动</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useGalleryStore } from '../../stores/gallery'
import { categoryAPI, mediaAPI } from '../../api'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  PictureFilled, VideoCameraFilled, FolderOpened, DataBoard,
  UploadFilled, Plus, Search, StarFilled,
  Clock, Edit, Delete, VideoCamera, Star, Loading
} from '@element-plus/icons-vue'

const router = useRouter()
const store = useGalleryStore()

const recentMedia = ref([])
const lightboxItem = ref(null)
const lbIndex = ref(0)

// Category selection for batch delete
const selectedCatIds = ref([])

// Recent selection for batch ops
const recentSelectedIds = ref([])

// Dialogs
const showCreateDialog = ref(false)
const showEditDialog = ref(false)
const showMoveRecentDialog = ref(false)
const editTarget = ref(null)
const editCoverFile = ref(null)
const editCoverPreview = ref('')
const moveTargetId = ref(null)

const form = ref({ name: '', description: '', sort_order: 0, is_album: false, password: '' })
const editForm = ref({ name: '', description: '', sort_order: 0, is_album: false, password: '' })

function getFileUrl(path) { return path || '' }
function getCategoryName(id) {
  if (!id) return ''
  const c = store.categories.find(c => c.id === id)
  return c ? c.name : ''
}

function formatSize(bytes) {
  if (!bytes) return '0 B'
  const u = ['B','KB','MB','GB']; let i = 0; let s = bytes
  while (s >= 1024 && i < u.length-1) { s /= 1024; i++ }
  return `${s.toFixed(1)} ${u[i]}`
}

function formatDate(d) {
  if (!d) return ''
  const diff = Date.now() - new Date(d).getTime()
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff/60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff/3600000)}小时前`
  return new Date(d).toLocaleDateString('zh-CN')
}

// === 分类操作 ===

function toggleCatSelect(id) {
  const i = selectedCatIds.value.indexOf(id)
  i >= 0 ? selectedCatIds.value.splice(i, 1) : selectedCatIds.value.push(id)
}

async function batchDeleteCategories() {
  if (!selectedCatIds.value.length) return
  ElMessageBox.confirm(`删除 ${selectedCatIds.value.length} 个分类及其所有文件？`, '确认', {
    type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消'
  }).then(async () => {
    for (const id of selectedCatIds.value) {
      await store.deleteCategory(id)
    }
    selectedCatIds.value = []
    ElMessage.success('已批量删除')
    store.fetchStats()
  }).catch(() => {})
}

function confirmDelete(cat) {
  ElMessageBox.confirm(`确定删除「${cat.name}」？其下文件也会被删除。`, '警告', {
    confirmButtonText: '删除', cancelButtonText: '取消', type: 'warning',
  }).then(async () => {
    await store.deleteCategory(cat.id)
    ElMessage.success('已删除')
    store.fetchStats()
  }).catch(() => {})
}

function editCategory(cat) {
  editTarget.value = cat
  editForm.value = {
    name: cat.name,
    description: cat.description || '',
    sort_order: cat.sort_order || 0,
    is_album: cat.is_album || false,
    password: '',
  }
  editCoverPreview.value = cat.cover_url ? getFileUrl(cat.cover_url) : ''
  editCoverFile.value = null
  showEditDialog.value = true
}

function onEditAlbumChange(val) {
  if (!val) editForm.value.password = ''
}

function onCoverChange(file) {
  editCoverFile.value = file.raw
  const r = new FileReader()
  r.onload = e => { editCoverPreview.value = e.target.result }
  r.readAsDataURL(file.raw)
}

async function doCreate() {
  if (!form.value.name.trim()) { ElMessage.warning('请输入名称'); return }
  await store.createCategory({ ...form.value })
  showCreateDialog.value = false
  form.value = { name: '', description: '', sort_order: 0, is_album: false, password: '' }
  ElMessage.success('创建成功')
  store.fetchStats()
}

async function doEdit() {
  if (!editForm.value.name.trim()) { ElMessage.warning('请输入名称'); return }
  const data = {
    name: editForm.value.name,
    description: editForm.value.description || '',
    sort_order: editForm.value.sort_order,
    is_album: editForm.value.is_album,
  }
  if (editForm.value.is_album && editForm.value.password) {
    data.password = editForm.value.password
  } else if (!editForm.value.is_album) {
    data.password = ''
  }
  await store.updateCategory(editTarget.value.id, data)
  if (editCoverFile.value) await categoryAPI.uploadCover(editTarget.value.id, editCoverFile.value)
  await store.fetchCategories()
  showEditDialog.value = false
  ElMessage.success('已更新')
}

// === 最近上传操作 ===

function toggleRecentSelect(id) {
  const i = recentSelectedIds.value.indexOf(id)
  i >= 0 ? recentSelectedIds.value.splice(i, 1) : recentSelectedIds.value.push(id)
}

function toggleFav(item) {
  store.toggleFavorite(item.id).then(r => { item.is_favorite = r.is_favorite })
}

function batchDownloadRecent() {
  if (!recentSelectedIds.value.length) return
  mediaAPI.download(recentSelectedIds.value)
  ElMessage.success('正在下载...')
}

function deleteSingleRecent(item) {
  ElMessageBox.confirm(`确定删除「${item.title || item.original_filename}」？`, '确认删除', {
    type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消'
  }).then(async () => {
    try {
      await store.deleteMedia(item.id)
      recentMedia.value = recentMedia.value.filter(m => m.id !== item.id)
      ElMessage.success('已删除')
    } catch (e) { ElMessage.error('删除失败') }
  }).catch(() => {})
}

async function batchDeleteRecent() {
  if (!recentSelectedIds.value.length) return
  ElMessageBox.confirm(`删除 ${recentSelectedIds.value.length} 个文件？`, '确认', {
    type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消'
  }).then(async () => {
    await store.batchDeleteMedia(recentSelectedIds.value)
    recentMedia.value = recentMedia.value.filter(m => !recentSelectedIds.value.includes(m.id))
    recentSelectedIds.value = []
    ElMessage.success('已批量删除')
    store.fetchStats()
  }).catch(() => {})
}

async function doMoveRecent() {
  if (!moveTargetId.value) return
  try {
    await Promise.all(recentSelectedIds.value.map(id => mediaAPI.update(id, { category_id: moveTargetId.value })))
    const count = recentSelectedIds.value.length
    recentMedia.value = recentMedia.value.filter(m => !recentSelectedIds.value.includes(m.id))
    recentSelectedIds.value = []
    showMoveRecentDialog.value = false
    moveTargetId.value = null
    ElMessage.success(`已移动 ${count} 个文件`)
    store.fetchCategories()
    store.fetchStats()
  } catch (e) { ElMessage.error('移动失败') }
}

function openLightbox(item) {
  const idx = recentMedia.value.findIndex(m => m.id === item.id)
  if (idx >= 0) { lbIndex.value = idx; lightboxItem.value = item }
}

function navigateLightbox(dir) {
  const n = lbIndex.value + dir
  if (n >= 0 && n < recentMedia.value.length) { lbIndex.value = n; lightboxItem.value = recentMedia.value[n] }
}

onMounted(async () => {
  await Promise.all([store.fetchStats(), store.fetchCategories()])
  const res = await mediaAPI.list({ page_size: 12, sort_by: 'created_at', sort_order: 'desc' })
  recentMedia.value = res.data.items || []
})
</script>

<style scoped>
.admin-category-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 20px;
}
@media (min-width: 1200px) {
  .admin-category-grid { grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); }
}
.admin-cat-card {
  position: relative;
  border-radius: 12px;
  overflow: hidden;
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  transition: all 0.3s ease;
}
.admin-cat-card:hover { box-shadow: var(--shadow-lg); transform: translateY(-2px); }
.admin-cat-card.selected { border-color: var(--primary); box-shadow: 0 0 0 2px var(--primary-lighter); }
.admin-cat-cover { width: 100%; height: 140px; object-fit: cover; }
.admin-cat-placeholder {
  height: 140px; display: flex; align-items: center; justify-content: center;
  background: var(--border-light); color: var(--text-light);
}
.admin-cat-lock-placeholder {
  height: 140px; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, #2D2A3D 0%, #4A3F5C 50%, #5C4A5A 100%);
}
.admin-cat-body { padding: 12px 14px; }
.admin-cat-name { font-size: 15px; font-weight: 600; margin-bottom: 2px; }
.admin-cat-meta { font-size: 12px; color: var(--text-secondary); }
.admin-cat-actions {
  position: absolute; top: 8px; right: 8px; display: flex; gap: 4px; opacity: 0;
  transition: opacity 0.2s; align-items: center;
}
.admin-cat-card:hover .admin-cat-actions { opacity: 1; }

.selection-bar {
  margin-bottom: 16px; padding: 10px 16px;
  background: var(--primary-lighter); border-radius: var(--radius-sm);
  display: flex; align-items: center; gap: 16px; font-size: 14px; color: var(--primary);
}
.media-item-actions-hover {
  position: absolute; top: 8px; right: 38px; opacity: 0;
  transition: opacity 0.2s; z-index: 5;
}
.media-item:hover .media-item-actions-hover { opacity: 1; }
.media-item-actions-hover .el-button { background: rgba(255,255,255,0.9) !important; border: none !important; }
</style>
