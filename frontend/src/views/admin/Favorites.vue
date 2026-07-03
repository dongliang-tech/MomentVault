<template>
  <div class="admin-page">
    <div class="section-header">
      <div class="section-title"><el-icon><StarFilled style="color:var(--accent)" /></el-icon>收藏管理</div>
    </div>

    <div v-if="loading" style="text-align:center;padding:60px">
      <el-icon class="is-loading" style="font-size:32px;color:var(--primary)"><Loading /></el-icon>
    </div>

    <div v-else-if="items.length === 0" class="empty-state">
      <div class="empty-state-icon">⭐</div>
      <div class="empty-state-title">还没有收藏</div>
    </div>

    <template v-else>
      <div v-if="selectedIds.length > 0" class="selection-bar">
        <span>已选 <strong>{{ selectedIds.length }}</strong> 项</span>
        <el-button size="small" type="primary" @click="showMoveDialog = true">
          <el-icon><FolderOpened /></el-icon>移动到...
        </el-button>
        <el-button size="small" type="danger" @click="batchDelete">删除选中</el-button>
        <el-button text size="small" @click="selectedIds = []">取消</el-button>
      </div>

      <div class="media-grid">
        <div
          v-for="item in items"
          :key="item.id"
          class="media-item"
          :class="{ selected: selectedIds.includes(item.id) }"
          @click="openLightbox(item)"
        >
          <img v-if="item.thumbnail_path" :src="getFileUrl(item.thumbnail_path)" class="media-item-thumb" loading="lazy" />
          <div v-else class="media-item-thumb" style="background:var(--border-light);display:flex;align-items:center;justify-content:center;">
            <el-icon style="font-size:36px;color:var(--text-light)"><VideoCamera /></el-icon>
          </div>
          <div class="media-item-actions-hover" @click.stop>
            <el-button circle size="small" type="danger" @click="deleteSingle(item)" title="删除">
              <el-icon><Delete /></el-icon>
            </el-button>
            <el-button circle size="small" @click="unfavorite(item)" title="取消收藏">
              <el-icon><StarFilled style="color:var(--accent)" /></el-icon>
            </el-button>
          </div>
          <div class="media-item-type-badge">
            <el-icon :size="12"><VideoCamera v-if="item.media_type==='video'" /><PictureFilled v-else /></el-icon>
            {{ item.media_type === 'video' ? '视频' : '图片' }}
          </div>
          <div class="media-item-check" @click.stop>
            <el-checkbox :model-value="selectedIds.includes(item.id)" @change="toggleSelect(item.id)" />
          </div>
          <div class="media-item-info">{{ item.title || item.original_filename }}</div>
        </div>
      </div>
    </template>

    <!-- Lightbox -->
    <div v-if="lightboxItem" class="lightbox-overlay" @click.self="lightboxItem = null">
      <div class="lightbox-content">
        <button class="lightbox-close" @click="lightboxItem = null">✕</button>
        <button v-if="lbIndex > 0" class="lightbox-nav prev" @click="navigateLightbox(-1)">‹</button>
        <img v-if="lightboxItem.media_type==='image'" :src="getFileUrl(lightboxItem.file_path)" />
        <video v-else :src="getFileUrl(lightboxItem.file_path)" controls autoplay></video>
        <button v-if="lbIndex < items.length - 1" class="lightbox-nav next" @click="navigateLightbox(1)">›</button>
        <div class="lightbox-info">{{ lightboxItem.title || lightboxItem.original_filename }}</div>
      </div>
    </div>

    <!-- Move Dialog -->
    <el-dialog v-model="showMoveDialog" title="移动到分类" width="400px">
      <p style="margin-bottom:12px;">选中 {{ selectedIds.length }} 项，选择目标分类：</p>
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
        <el-button @click="showMoveDialog = false">取消</el-button>
        <el-button type="primary" @click="doMove" :disabled="!moveTargetId">确定移动</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useGalleryStore } from '../../stores/gallery'
import { mediaAPI } from '../../api'
import { ElMessage, ElMessageBox } from 'element-plus'
import { StarFilled, Loading, VideoCamera, PictureFilled, FolderOpened, Delete } from '@element-plus/icons-vue'

const store = useGalleryStore()
const items = ref([])
const loading = ref(true)
const lightboxItem = ref(null)
const lbIndex = ref(0)
const selectedIds = ref([])
const showMoveDialog = ref(false)
const moveTargetId = ref(null)

function getFileUrl(p) { return p || '' }

function toggleSelect(id) {
  const i = selectedIds.value.indexOf(id)
  i >= 0 ? selectedIds.value.splice(i, 1) : selectedIds.value.push(id)
}

function openLightbox(item) {
  const idx = items.value.findIndex(m => m.id === item.id)
  if (idx >= 0) { lbIndex.value = idx; lightboxItem.value = item }
}
function navigateLightbox(dir) {
  const n = lbIndex.value + dir
  if (n >= 0 && n < items.value.length) { lbIndex.value = n; lightboxItem.value = items.value[n] }
}

async function unfavorite(item) {
  await mediaAPI.toggleFavorite(item.id)
  items.value = items.value.filter(m => m.id !== item.id)
  ElMessage.success('已取消收藏')
}

function deleteSingle(item) {
  ElMessageBox.confirm(`确定删除「${item.title || item.original_filename}」？`, '确认删除', {
    type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消'
  }).then(async () => {
    await store.deleteMedia(item.id)
    items.value = items.value.filter(m => m.id !== item.id)
    ElMessage.success('已删除')
  }).catch(() => {})
}

async function batchDelete() {
  if (!selectedIds.value.length) return
  ElMessageBox.confirm(`删除 ${selectedIds.value.length} 个文件？`, '确认', {
    type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消'
  }).then(async () => {
    await store.batchDeleteMedia(selectedIds.value)
    items.value = items.value.filter(m => !selectedIds.value.includes(m.id))
    selectedIds.value = []
    ElMessage.success('已批量删除')
  }).catch(() => {})
}

async function doMove() {
  if (!moveTargetId.value) return
  try {
    await Promise.all(selectedIds.value.map(id => mediaAPI.update(id, { category_id: moveTargetId.value })))
    const count = selectedIds.value.length
    items.value = items.value.filter(m => !selectedIds.value.includes(m.id))
    selectedIds.value = []
    showMoveDialog.value = false
    moveTargetId.value = null
    ElMessage.success(`已移动 ${count} 个文件`)
    store.fetchCategories()
  } catch (e) { ElMessage.error('移动失败') }
}

onMounted(async () => {
  const res = await mediaAPI.list({ is_favorite: true, page_size: 200 })
  items.value = res.data.items || []
  loading.value = false
  store.fetchCategories()
})
</script>

<style scoped>
.selection-bar {
  margin-bottom: 16px; padding: 10px 16px;
  background: var(--primary-lighter); border-radius: var(--radius-sm);
  display: flex; align-items: center; gap: 16px; font-size: 14px; color: var(--primary);
}
.media-item-actions-hover {
  position: absolute; top: 8px; right: 30px; opacity: 0;
  transition: opacity 0.2s; z-index: 2; display: flex; gap: 4px;
}
.media-item:hover .media-item-actions-hover { opacity: 1; }
.media-item-actions-hover .el-button { background: rgba(255,255,255,0.9) !important; border: none !important; }
</style>
