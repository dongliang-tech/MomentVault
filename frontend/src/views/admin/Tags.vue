<template>
  <div class="admin-page">
    <div class="section-header">
      <div class="section-title"><el-icon><PriceTag /></el-icon>标签管理</div>
    </div>

    <!-- Create Tag -->
    <el-card shadow="never" style="margin-bottom:20px;">
      <div style="display:flex;gap:12px;align-items:flex-end;">
        <div style="flex:1;">
          <label style="font-size:13px;font-weight:500;color:var(--text-secondary);display:block;margin-bottom:6px;">新建标签</label>
          <el-input v-model="newTagName" placeholder="输入标签名称..." clearable @keyup.enter="createTag" />
        </div>
        <el-button type="primary" @click="createTag" :disabled="!newTagName.trim()"><el-icon><Plus /></el-icon>创建</el-button>
      </div>
    </el-card>

    <!-- Tags List -->
    <div v-if="!tags.length" class="empty-state" style="padding:60px;">
      <div class="empty-state-icon">🏷️</div>
      <div class="empty-state-title">还没有标签</div>
      <div class="empty-state-desc">创建标签后可以给文件添加标记</div>
    </div>

    <div v-else class="tags-list">
      <div v-for="tag in tags" :key="tag.id" class="tag-item">
        <div class="tag-item-info">
          <el-tag size="large" type="info" effect="plain" style="font-size:14px;padding:6px 14px;">
            <el-icon style="margin-right:4px;"><PriceTag /></el-icon>
            {{ tag.name }}
          </el-tag>
          <span class="tag-item-count">{{ tag.media_count }} 个文件</span>
        </div>
        <el-button circle size="small" type="danger" @click="deleteTag(tag)" title="删除标签">
          <el-icon><Delete /></el-icon>
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useGalleryStore } from '../../stores/gallery'
import { ElMessage, ElMessageBox } from 'element-plus'
import { PriceTag, Plus, Delete } from '@element-plus/icons-vue'

const store = useGalleryStore()
const newTagName = ref('')

const tags = computed(() => store.tags)

async function createTag() {
  const name = newTagName.value.trim()
  if (!name) return
  try {
    await store.createTag(name)
    newTagName.value = ''
    ElMessage.success(`标签「${name}」已创建`)
  } catch (e) {
    ElMessage.error('创建失败，可能已存在')
  }
}

function deleteTag(tag) {
  ElMessageBox.confirm(`删除标签「${tag.name}」？`, '确认', {
    type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消'
  }).then(async () => {
    await store.deleteTag(tag.id)
    ElMessage.success('已删除')
  }).catch(() => {})
}

onMounted(() => { store.fetchTags() })
</script>

<style scoped>
.tags-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.tag-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  background: var(--bg-card);
  border-radius: var(--radius-sm);
  border: 1px solid var(--border-light);
  transition: all 0.2s;
}
.tag-item:hover {
  box-shadow: var(--shadow-md);
}
.tag-item-info {
  display: flex;
  align-items: center;
  gap: 12px;
}
.tag-item-count {
  font-size: 13px;
  color: var(--text-secondary);
}
</style>
