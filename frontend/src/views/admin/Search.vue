<template>
  <div class="admin-page">
    <div class="section-header">
      <div class="section-title"><el-icon><Search /></el-icon>搜索管理</div>
    </div>

    <el-card shadow="never" style="margin-bottom:20px;">
      <div style="display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end;">
        <div style="flex:2;min-width:200px;">
          <label style="font-size:13px;font-weight:500;color:var(--text-secondary);display:block;margin-bottom:6px;">关键词</label>
          <el-input v-model="keyword" placeholder="搜索文件名、标题..." clearable @keyup.enter="doSearch">
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
        </div>
        <div style="flex:1;min-width:130px;">
          <label style="font-size:13px;font-weight:500;color:var(--text-secondary);display:block;margin-bottom:6px;">类型</label>
          <el-select v-model="typeFilter" placeholder="全部" clearable style="width:100%;">
            <el-option label="图片" value="image" />
            <el-option label="视频" value="video" />
          </el-select>
        </div>
        <div style="flex:1;min-width:130px;">
          <label style="font-size:13px;font-weight:500;color:var(--text-secondary);display:block;margin-bottom:6px;">分类</label>
          <el-select v-model="categoryFilter" placeholder="全部" clearable style="width:100%;">
            <el-option v-for="cat in store.categories" :key="cat.id" :label="cat.name" :value="cat.id" />
          </el-select>
        </div>
        <div style="flex:1;min-width:130px;">
          <label style="font-size:13px;font-weight:500;color:var(--text-secondary);display:block;margin-bottom:6px;">标签</label>
          <el-select v-model="tagFilter" placeholder="不限" clearable multiple collapse-tags style="width:100%;">
            <el-option v-for="tag in store.tags" :key="tag.id" :label="tag.name" :value="tag.id" />
          </el-select>
        </div>
        <div><el-button type="primary" @click="doSearch" :loading="loading"><el-icon><Search /></el-icon>搜索</el-button></div>
      </div>
    </el-card>

    <div v-if="!searched" class="empty-state" style="padding:60px;">
      <div class="empty-state-icon">🔍</div>
      <div class="empty-state-title">搜索所有文件</div>
      <div class="empty-state-desc">按关键词、类型或分类筛选后统一管理</div>
    </div>

    <div v-else-if="loading" style="text-align:center;padding:60px">
      <el-icon class="is-loading" style="font-size:32px;color:var(--primary)"><Loading /></el-icon>
    </div>

    <template v-else-if="items.length > 0">
      <div class="section-header">
        <div class="section-title">结果 <span class="section-title-count">({{ total }})</span></div>
      </div>

      <div v-if="selectedIds.length > 0" class="selection-bar">
        <span>已选 <strong>{{ selectedIds.length }}</strong> 项</span>
        <el-button size="small" type="primary" @click="showMoveDialog = true">
          <el-icon><FolderOpened /></el-icon>移动到...
        </el-button>
        <el-button size="small" @click="showBatchEditDialog = true">
          <el-icon><Edit /></el-icon>批量编辑
        </el-button>
        <el-button size="small" @click="batchDownload">
          <el-icon><Download /></el-icon>下载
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
          </div>
          <div class="media-item-type-badge">
            <el-icon :size="12"><VideoCamera v-if="item.media_type==='video'" /><PictureFilled v-else /></el-icon>
            {{ item.media_type === 'video' ? '视频' : '图片' }}
          </div>
          <div class="media-item-check" @click.stop>
            <el-checkbox :model-value="selectedIds.includes(item.id)" @change="toggleSelect(item.id)" />
          </div>
          <div class="media-item-fav" :class="{active:item.is_favorite}" @click.stop="toggleFav(item)">
            <el-icon :size="18"><StarFilled v-if="item.is_favorite" /><Star v-else /></el-icon>
          </div>
          <div class="media-item-info">
            <div class="media-item-name">{{ item.title || item.original_filename }}</div>
            <div class="media-item-detail">{{ getCategoryName(item.category_id) }}</div>
          </div>
        </div>
      </div>

      <div v-if="totalPages > 1" style="display:flex;justify-content:center;margin-top:24px;">
        <el-pagination v-model:current-page="currentPage" :page-size="pageSize" :total="total" layout="prev,pager,next" background @current-change="doSearch" />
      </div>
    </template>

    <div v-else class="empty-state">
      <div class="empty-state-icon">📭</div>
      <div class="empty-state-title">没有匹配结果</div>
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

    <!-- Batch Edit Dialog -->
    <el-dialog v-model="showBatchEditDialog" title="批量编辑" width="420px">
      <p style="margin-bottom:12px;color:var(--text-secondary);">选中 {{ selectedIds.length }} 项，填写要修改的字段（留空则不修改）：</p>
      <el-form label-position="top">
        <el-form-item label="标题">
          <el-input v-model="batchEditForm.title" placeholder="统一修改标题" clearable />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="batchEditForm.description" type="textarea" :rows="2" placeholder="统一修改描述" clearable />
        </el-form-item>
        <el-form-item label="移动到分类">
          <el-select v-model="batchEditForm.category_id" placeholder="不移动" clearable style="width:100%;">
            <el-option v-for="cat in store.categories" :key="cat.id" :label="cat.name" :value="cat.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showBatchEditDialog = false">取消</el-button>
        <el-button type="primary" @click="doBatchEdit">应用修改</el-button>
      </template>
    </el-dialog>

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
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useGalleryStore } from '../../stores/gallery'
import { mediaAPI } from '../../api'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Loading, VideoCamera, PictureFilled, StarFilled, Star, FolderOpened, Delete, Edit, Download } from '@element-plus/icons-vue'

const store = useGalleryStore()

const keyword = ref('')
const typeFilter = ref('')
const categoryFilter = ref(null)
const tagFilter = ref([])
const items = ref([])
const loading = ref(false)
const searched = ref(false)
const currentPage = ref(1)
const pageSize = ref(48)
const total = ref(0)
const totalPages = ref(0)
const selectedIds = ref([])
const lightboxItem = ref(null)
const lbIndex = ref(0)

// Move
const showMoveDialog = ref(false)
const moveTargetId = ref(null)

// Batch Edit
const showBatchEditDialog = ref(false)
const batchEditForm = ref({ title: '', description: '', category_id: null })

function getFileUrl(p) { return p || '' }
function getCategoryName(id) {
  if (!id) return '未分类'
  const c = store.categories.find(c => c.id === id)
  return c ? c.name : '未分类'
}

function toggleSelect(id) {
  const i = selectedIds.value.indexOf(id)
  i >= 0 ? selectedIds.value.splice(i, 1) : selectedIds.value.push(id)
}

function toggleFav(item) {
  store.toggleFavorite(item.id).then(r => { item.is_favorite = r.is_favorite })
}

function deleteSingle(item) {
  ElMessageBox.confirm(`确定删除「${item.title || item.original_filename}」？`, '确认删除', {
    type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消'
  }).then(async () => {
    try {
      await store.deleteMedia(item.id)
      items.value = items.value.filter(m => m.id !== item.id)
      total.value--
      ElMessage.success('已删除')
    } catch (e) { ElMessage.error('删除失败') }
  }).catch(() => {})
}

function openLightbox(item) {
  const idx = items.value.findIndex(m => m.id === item.id)
  if (idx >= 0) { lbIndex.value = idx; lightboxItem.value = item }
}
function navigateLightbox(dir) {
  const n = lbIndex.value + dir
  if (n >= 0 && n < items.value.length) { lbIndex.value = n; lightboxItem.value = items.value[n] }
}

function doSearch() {
  loading.value = true; searched.value = true
  const params = { page: currentPage.value, page_size: pageSize.value }
  if (keyword.value.trim()) params.search = keyword.value.trim()
  if (typeFilter.value) params.media_type = typeFilter.value
  if (categoryFilter.value) params.category_id = categoryFilter.value
  if (tagFilter.value.length > 0) params.tag_ids = tagFilter.value.join(',')
  mediaAPI.list(params).then(res => {
    items.value = res.data.items || []
    total.value = res.data.total || 0
    totalPages.value = res.data.total_pages || 0
  }).catch(console.error).finally(() => { loading.value = false })
}

async function batchDelete() {
  if (!selectedIds.value.length) return
  ElMessageBox.confirm(`删除 ${selectedIds.value.length} 个文件？`, '确认', {
    type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消'
  }).then(async () => {
    await store.batchDeleteMedia(selectedIds.value)
    items.value = items.value.filter(m => !selectedIds.value.includes(m.id))
    total.value -= selectedIds.value.length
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
    total.value -= count
    selectedIds.value = []
    showMoveDialog.value = false
    moveTargetId.value = null
    ElMessage.success(`已移动 ${count} 个文件`)
    store.fetchCategories()
  } catch (e) { ElMessage.error('移动失败') }
}

async function batchDownload() {
  if (!selectedIds.value.length) return
  mediaAPI.download(selectedIds.value)
  ElMessage.success('正在下载...')
}

async function doBatchEdit() {
  const data = {}
  if (batchEditForm.value.title.trim()) data.title = batchEditForm.value.title.trim()
  if (batchEditForm.value.description.trim()) data.description = batchEditForm.value.description.trim()
  if (batchEditForm.value.category_id !== null && batchEditForm.value.category_id !== undefined) data.category_id = batchEditForm.value.category_id
  if (Object.keys(data).length === 0) { ElMessage.warning('请至少填写一个字段'); return }
  try {
    await mediaAPI.batchUpdate(selectedIds.value, data)
    ElMessage.success(`已更新 ${selectedIds.value.length} 个文件`)
    showBatchEditDialog.value = false
    batchEditForm.value = { title: '', description: '', category_id: null }
    selectedIds.value = []
    doSearch()
    store.fetchCategories()
  } catch (e) { ElMessage.error('批量编辑失败') }
}

onMounted(() => { store.fetchCategories(); store.fetchTags() })
</script>

<style scoped>
.selection-bar {
  margin-bottom: 16px; padding: 10px 16px;
  background: var(--primary-lighter); border-radius: var(--radius-sm);
  display: flex; align-items: center; gap: 16px; font-size: 14px; color: var(--primary);
}
.media-item-actions-hover {
  position: absolute; top: 8px; right: 30px; opacity: 0;
  transition: opacity 0.2s; z-index: 2;
}
.media-item:hover .media-item-actions-hover { opacity: 1; }
.media-item-actions-hover .el-button { background: rgba(255,255,255,0.9) !important; border: none !important; }
</style>
