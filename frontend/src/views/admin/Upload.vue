<template>
  <div class="admin-page">
    <div class="sticky-upload-area">
      <div class="section-header">
        <div class="section-title"><el-icon><UploadFilled /></el-icon>上传文件</div>
      </div>

      <el-card shadow="never" class="upload-card">
        <el-upload ref="uploadRef" :auto-upload="false" :show-file-list="false" multiple drag :on-change="handleDrop" accept="image/*,.mp4,.mov,.avi,.mkv,.webm,.gif">
          <div class="upload-dropzone">
            <div class="upload-dropzone-icon"><el-icon :size="48"><UploadFilled /></el-icon></div>
            <div class="upload-dropzone-title">拖拽文件到此处，或点击选择</div>
            <div class="upload-dropzone-desc">支持 JPG/PNG/GIF/WebP 图片和 MP4/MOV/AVI/MKV 视频</div>
          </div>
        </el-upload>
      </el-card>
    </div>

    <div class="upload-body">
      <el-card v-if="fileList.length > 0" shadow="never" style="margin-top:20px;">
        <div style="display:flex;gap:16px;flex-wrap:wrap;margin-bottom:16px;">
          <div style="flex:1;min-width:200px;">
            <label style="font-size:13px;font-weight:500;color:var(--text-secondary);display:block;margin-bottom:6px;">选择分类</label>
            <el-select v-model="selectedCategory" placeholder="不分类" clearable style="width:100%;">
              <el-option v-for="cat in store.categories" :key="cat.id" :label="cat.name" :value="cat.id" />
            </el-select>
          </div>
          <div style="flex:1;min-width:200px;">
            <label style="font-size:13px;font-weight:500;color:var(--text-secondary);display:block;margin-bottom:6px;">标题（可选）</label>
            <el-input v-model="uploadTitle" placeholder="统一标题" />
          </div>
        </div>

        <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px;margin-bottom:16px;">
          <div v-for="(file,idx) in fileList" :key="idx" style="position:relative;border-radius:8px;overflow:hidden;border:1px solid var(--border-light);">
            <img v-if="file.raw.type.startsWith('image/')" :src="file.url" style="width:100%;aspect-ratio:1;object-fit:cover;" />
            <div v-else style="width:100%;aspect-ratio:1;display:flex;align-items:center;justify-content:center;background:var(--border-light);">
              <el-icon style="font-size:36px;color:var(--text-light)"><VideoCamera /></el-icon>
            </div>
            <div style="padding:4px 6px;font-size:11px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{{ file.raw.name }}</div>
            <button style="position:absolute;top:4px;right:4px;width:20px;height:20px;border-radius:50%;border:none;background:rgba(0,0,0,.5);color:white;cursor:pointer;font-size:12px;" @click="removeFile(idx)">✕</button>
          </div>
        </div>

        <div style="display:flex;justify-content:space-between;align-items:center;">
          <span style="color:var(--text-secondary);font-size:14px;">{{ fileList.length }} 个文件</span>
          <div style="display:flex;gap:10px;">
            <el-button @click="clearAll">清空</el-button>
            <el-button type="primary" @click="startUpload" :loading="uploading">开始上传</el-button>
          </div>
        </div>
      </el-card>

      <el-card v-if="uploadResults.length > 0" shadow="never" style="margin-top:20px;">
        <div class="section-title" style="margin-bottom:12px;">
          <el-icon><CircleCheckFilled style="color:var(--success)" /></el-icon> 上传结果
        </div>
        <div v-for="r in uploadResults" :key="r.filename" style="padding:4px 0;display:flex;align-items:center;gap:8px;font-size:14px;">
          <el-icon><CircleCheckFilled style="color:var(--success)" /></el-icon>
          <span>{{ r.original_filename }}</span>
          <el-tag size="small">{{ r.media_type === 'image' ? '图片' : '视频' }}</el-tag>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useGalleryStore } from '../../stores/gallery'
import { ElMessage } from 'element-plus'
import { UploadFilled, VideoCamera, CircleCheckFilled } from '@element-plus/icons-vue'

const route = useRoute()
const store = useGalleryStore()
const uploadRef = ref(null)
const fileList = ref([])
const selectedCategory = ref(null)
const uploadTitle = ref('')
const uploading = ref(false)
const uploadResults = ref([])

function handleDrop(file) {
  const r = new FileReader()
  r.onload = e => { fileList.value.push({ raw: file.raw, url: e.target.result }) }
  r.readAsDataURL(file.raw)
}
function removeFile(idx) { fileList.value.splice(idx, 1) }
function clearAll() { fileList.value = []; uploadResults.value = [] }

async function startUpload() {
  if (!fileList.value.length) { ElMessage.warning('请选择文件'); return }
  uploading.value = true
  uploadResults.value = []
  try {
    const files = fileList.value.map(f => f.raw)
    const res = await store.uploadMedia(files, selectedCategory.value, uploadTitle.value || null)
    uploadResults.value = res.uploaded || []
    ElMessage.success(`上传 ${uploadResults.value.length} 个文件成功`)
    fileList.value = []
    store.fetchCategories()
  } catch (e) { ElMessage.error('上传失败') }
  uploading.value = false
}

onMounted(() => {
  store.fetchCategories()
  if (route.query.category_id) selectedCategory.value = Number(route.query.category_id)
})
</script>

<style scoped>
.sticky-upload-area {
  position: sticky;
  top: 0;
  z-index: 10;
  background: var(--bg);
  padding-bottom: 4px;
}
.upload-body {
  margin-top: 8px;
}
</style>
