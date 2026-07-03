<template>
  <div class="admin-category-detail">
    <div v-if="loading" style="text-align:center;padding:80px">
      <el-icon class="is-loading" style="font-size:32px;color:var(--primary)"><Loading /></el-icon>
    </div>
    <div v-else-if="!category" class="empty-state">
      <div class="empty-state-icon">🔍</div>
      <div class="empty-state-title">分类不存在</div>
      <el-button @click="$router.push('/admin')">返回管理</el-button>
    </div>
    <template v-else>
      <!-- Header -->
      <div class="section-header">
        <div class="section-title">
          <el-icon><FolderOpened /></el-icon>
          {{ category.name }}
          <span class="section-title-count">({{ totalItems }})</span>
        </div>
        <div class="section-actions">
          <el-button type="primary" @click="showUploadDialog = true">
            <el-icon><Upload /></el-icon>上传到此处
          </el-button>
          <el-button plain @click="editCategory">
            <el-icon><Edit /></el-icon>编辑分类
          </el-button>
          <el-button plain type="danger" @click="confirmDeleteCategory">
            <el-icon><Delete /></el-icon>删除分类
          </el-button>
        </div>
      </div>

      <!-- Selection Toolbar -->
      <div v-if="selectedIds.length > 0" class="selection-bar">
        <span>已选择 <strong>{{ selectedIds.length }}</strong> 项</span>
        <el-button size="small" type="primary" @click="showMoveDialog = true">
          <el-icon><FolderOpened /></el-icon>移动到...
        </el-button>
        <el-button size="small" @click="showBatchEditDialog = true">
          <el-icon><Edit /></el-icon>批量编辑
        </el-button>
        <el-button size="small" @click="batchDownload">
          <el-icon><Download /></el-icon>下载
        </el-button>
        <el-button size="small" @click="batchFavorite">收藏</el-button>
        <el-button size="small" type="danger" @click="batchDelete">删除</el-button>
        <el-button text size="small" @click="selectedIds = []">取消</el-button>
      </div>

      <!-- Media Grid -->
      <div class="media-grid">
        <div
          v-for="item in items"
          :key="item.id"
          class="media-item"
          :class="{ selected: selectedIds.includes(item.id) }"
          @click="handleItemClick(item)"
          style="position:relative"
        >
          <img v-if="item.thumbnail_path" :src="getFileUrl(item.thumbnail_path)" class="media-item-thumb" loading="lazy" />
          <div v-else class="media-item-thumb" style="background:var(--border-light);display:flex;align-items:center;justify-content:center;">
            <el-icon style="font-size:36px;color:var(--text-light)"><VideoCamera /></el-icon>
          </div>
          <div class="media-item-hover-actions" @click.stop style="position:absolute;top:8px;left:8px;z-index:5;opacity:0;transition:opacity 0.2s">
            <button class="cute-delete-btn" @click="deleteSingle(item)" title="删除">🗑️</button>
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
            <div class="media-item-name">
              <template v-if="editingTitleId === item.id">
                <el-input
                  v-model="editingTitleValue"
                  size="small"
                  @blur="saveTitleEdit(item)"
                  @keyup.enter="saveTitleEdit(item)"
                  autofocus
                  @click.stop
                />
              </template>
              <span v-else @click.stop="startTitleEdit(item)" style="cursor:text;">{{ item.title || item.original_filename }}</span>
            </div>
          </div>
        </div>
      </div>

      <div v-if="totalPages > 1" style="display:flex;justify-content:center;margin-top:24px">
        <el-pagination v-model:current-page="currentPage" :page-size="pageSize" :total="totalItems" layout="prev,pager,next" background @current-change="loadMedia" />
      </div>
    </template>

    <!-- Upload Dialog -->
    <el-dialog v-model="showUploadDialog" title="上传文件" width="500px">
      <el-upload ref="uploadRef" :auto-upload="false" :show-file-list="true" multiple drag :on-change="handleFileChange" :on-remove="handleFileRemove" list-type="picture-card" accept="image/*,.mp4,.mov,.avi,.mkv,.webm">
        <el-icon style="font-size:40px;color:var(--text-light)"><Plus /></el-icon>
        <p style="font-size:14px;color:var(--text-secondary);margin-top:8px;">点击或拖拽文件上传</p>
      </el-upload>
      <template #footer>
        <el-button @click="showUploadDialog = false">取消</el-button>
        <el-button type="primary" @click="doUpload" :loading="uploading">上传 ({{ uploadFiles.length }})</el-button>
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
          <img v-if="coverPreview" :src="coverPreview" style="width:100%;max-height:140px;object-fit:cover;border-radius:8px;margin-top:8px;" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog=false">取消</el-button>
        <el-button type="primary" @click="doEdit">保存</el-button>
      </template>
    </el-dialog>

    <!-- Move Dialog -->
    <el-dialog v-model="showMoveDialog" title="移动到分类" width="400px">
      <p style="margin-bottom:12px;">选中 {{ selectedIds.length }} 项，请选择目标分类：</p>
      <el-radio-group v-model="moveTargetId" style="display:flex;flex-direction:column;gap:8px;">
        <el-radio
          v-for="cat in availableCategories"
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
            <el-option v-for="cat in availableCategories" :key="cat.id" :label="cat.name" :value="cat.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showBatchEditDialog = false">取消</el-button>
        <el-button type="primary" @click="doBatchEdit">应用修改</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useGalleryStore } from '../../stores/gallery'
import { categoryAPI, mediaAPI } from '../../api'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  FolderOpened, Upload, Edit, Delete, Loading,
  VideoCamera, PictureFilled, StarFilled, Star, Plus, Download
} from '@element-plus/icons-vue'

const route = useRoute()
const store = useGalleryStore()

const category = ref(null)
const items = ref([])
const loading = ref(true)
const currentPage = ref(1)
const pageSize = ref(48)
const totalItems = ref(0)
const totalPages = ref(0)
const selectedIds = ref([])
const lightboxItem = ref(null)
const lbIndex = ref(0)

// Upload
const showUploadDialog = ref(false)
const uploadFiles = ref([])
const uploading = ref(false)
const uploadRef = ref(null)

// Edit
const showEditDialog = ref(false)
const editForm = ref({ name: '', description: '', sort_order: 0, is_album: false, password: '' })
const coverFile = ref(null)
const coverPreview = ref('')

// Move
const showMoveDialog = ref(false)
const moveTargetId = ref(null)
const availableCategories = computed(() => store.categories.filter(c => c.id !== category.value?.id))

// Batch Edit
const showBatchEditDialog = ref(false)
const batchEditForm = ref({ title: '', description: '', category_id: null })

// Inline Editing
const editingTitleId = ref(null)
const editingTitleValue = ref('')

function getFileUrl(path) { return path || '' }

function toggleSelect(id) {
  const i = selectedIds.value.indexOf(id)
  i >= 0 ? selectedIds.value.splice(i, 1) : selectedIds.value.push(id)
}

function deleteSingle(item) {
  ElMessageBox.confirm(`确定删除「${item.title || item.original_filename}」？`, '确认删除', {
    type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消'
  }).then(async () => {
    try {
      await store.deleteMedia(item.id)
      items.value = items.value.filter(m => m.id !== item.id)
      totalItems.value--
      ElMessage.success('已删除')
    } catch (e) { ElMessage.error('删除失败') }
  }).catch(() => {})
}

function handleItemClick(item) {
  const idx = items.value.findIndex(m => m.id === item.id)
  if (idx >= 0) { lbIndex.value = idx; lightboxItem.value = item }
}

function toggleFav(item) {
  store.toggleFavorite(item.id).then(r => { item.is_favorite = r.is_favorite })
}

function navigateLightbox(dir) {
  const n = lbIndex.value + dir
  if (n >= 0 && n < items.value.length) { lbIndex.value = n; lightboxItem.value = items.value[n] }
}

// Batch operations
async function batchDelete() {
  if (!selectedIds.value.length) return
  ElMessageBox.confirm(`删除选中的 ${selectedIds.value.length} 个文件？`, '确认', {
    type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消'
  }).then(async () => {
    await store.batchDeleteMedia(selectedIds.value)
    selectedIds.value = []
    loadMedia()
    ElMessage.success('已删除')
  }).catch(() => {})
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
    loadMedia()
    store.fetchCategories()
  } catch (e) { ElMessage.error('批量编辑失败') }
}

// Inline title editing
function startTitleEdit(item) {
  editingTitleId.value = item.id
  editingTitleValue.value = item.title || item.original_filename
}

async function saveTitleEdit(item) {
  if (editingTitleId.value === null) return
  const newTitle = editingTitleValue.value.trim()
  if (newTitle && newTitle !== (item.title || item.original_filename)) {
    try {
      await mediaAPI.update(item.id, { title: newTitle })
      item.title = newTitle
      ElMessage.success('已更新')
    } catch (e) { ElMessage.error('更新失败') }
  }
  editingTitleId.value = null
}

async function batchFavorite() {
  for (const id of selectedIds.value) {
    const item = items.value.find(m => m.id === id)
    if (item && !item.is_favorite) await store.toggleFavorite(id)
  }
  selectedIds.value = []
  ElMessage.success('已收藏')
}

async function doMove() {
  if (!moveTargetId.value) return
  try {
    await Promise.all(selectedIds.value.map(id => mediaAPI.update(id, { category_id: moveTargetId.value })))
    const count = selectedIds.value.length
    items.value = items.value.filter(m => !selectedIds.value.includes(m.id))
    totalItems.value -= count
    selectedIds.value = []
    showMoveDialog.value = false
    moveTargetId.value = null
    ElMessage.success(`已移动 ${count} 个文件`)
    store.fetchCategories()
  } catch (e) { ElMessage.error('移动失败') }
}

// Upload
function handleFileChange(f, fl) { uploadFiles.value = fl }
function handleFileRemove(f, fl) { uploadFiles.value = fl }

async function doUpload() {
  if (!uploadFiles.value.length) { ElMessage.warning('请选择文件'); return }
  uploading.value = true
  try {
    const files = uploadFiles.value.map(f => f.raw)
    await store.uploadMedia(files, category.value.id)
    ElMessage.success(`上传 ${files.length} 个文件成功`)
    showUploadDialog.value = false
    uploadFiles.value = []
    loadMedia()
    store.fetchCategories()
  } catch (e) { ElMessage.error('上传失败') }
  uploading.value = false
}

// Edit
function editCategory() {
  editForm.value = {
    name: category.value.name,
    description: category.value.description || '',
    sort_order: category.value.sort_order || 0,
    is_album: category.value.is_album || false,
    password: '',
  }
  coverPreview.value = category.value.cover_url ? getFileUrl(category.value.cover_url) : ''
  coverFile.value = null
  onEditAlbumChange(editForm.value.is_album)
  showEditDialog.value = true
}

function onEditAlbumChange(val) {
  if (!val) editForm.value.password = ''
}

function onCoverChange(file) {
  coverFile.value = file.raw
  const r = new FileReader()
  r.onload = e => { coverPreview.value = e.target.result }
  r.readAsDataURL(file.raw)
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
  await store.updateCategory(category.value.id, data)
  if (coverFile.value) await categoryAPI.uploadCover(category.value.id, coverFile.value)
  category.value.name = data.name
  category.value.description = data.description
  category.value.is_album = data.is_album
  showEditDialog.value = false
  ElMessage.success('已更新')
}

function confirmDeleteCategory() {
  ElMessageBox.confirm(`删除「${category.value.name}」及其所有文件？`, '确认', {
    type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消'
  }).then(async () => {
    await store.deleteCategory(category.value.id)
    ElMessage.success('已删除')
    window.location.href = '/admin'
  }).catch(() => {})
}

async function loadMedia() {
  loading.value = true
  try {
    const res = await mediaAPI.list({
      category_id: route.params.id,
      page: currentPage.value,
      page_size: pageSize.value,
      sort_by: 'created_at',
      sort_order: 'desc'
    })
    items.value = res.data.items || []
    totalItems.value = res.data.total || 0
    totalPages.value = res.data.total_pages || 0
  } catch (e) { console.error(e) }
  loading.value = false
}

watch(() => route.params.id, () => { currentPage.value = 1; loadCategory() })

async function loadCategory() {
  loading.value = true
  try {
    const res = await categoryAPI.get(route.params.id)
    category.value = res.data
    await loadMedia()
  } catch (e) { category.value = null; loading.value = false }
}

onMounted(() => { loadCategory(); store.fetchCategories() })
</script>

<style scoped>
.selection-bar {
  margin-bottom: 16px; padding: 10px 16px;
  background: var(--primary-lighter); border-radius: var(--radius-sm);
  display: flex; align-items: center; gap: 16px; font-size: 14px; color: var(--primary);
}
</style>