<template>
  <div class="app-layout">
    <!-- Sidebar -->
    <aside class="sidebar">
      <div class="sidebar-header">
        <router-link to="/" class="sidebar-logo">
          <div class="sidebar-logo-icon">
            <el-icon><Setting /></el-icon>
          </div>
          <div class="sidebar-logo-text">My<span>Admin</span></div>
        </router-link>
      </div>

      <nav class="sidebar-nav">
        <div class="nav-section-label">管理</div>
        <router-link to="/admin" class="nav-item" :class="{ active: $route.path === '/admin' }">
          <el-icon class="nav-icon"><DataBoard /></el-icon>
          <span>管理首页</span>
        </router-link>
        <router-link to="/admin/upload" class="nav-item" :class="{ active: $route.path === '/admin/upload' }">
          <el-icon class="nav-icon"><UploadFilled /></el-icon>
          <span>上传文件</span>
        </router-link>
        <router-link to="/admin/favorites" class="nav-item" :class="{ active: $route.path === '/admin/favorites' }">
          <el-icon class="nav-icon"><StarFilled /></el-icon>
          <span>收藏管理</span>
        </router-link>
        <router-link to="/admin/tags" class="nav-item" :class="{ active: $route.path === '/admin/tags' }">
          <el-icon class="nav-icon"><PriceTag /></el-icon>
          <span>标签管理</span>
        </router-link>

        <div class="nav-section-label" style="margin-top: 16px">分类</div>
        <div v-for="cat in store.categories" :key="cat.id">
          <router-link
            :to="`/admin/category/${cat.id}`"
            class="nav-item"
            :class="{ active: $route.path === `/admin/category/${cat.id}` }"
          >
            <el-icon class="nav-icon"><FolderOpened /></el-icon>
            <span>{{ cat.name }}</span>
            <span class="nav-badge">{{ cat.media_count || 0 }}</span>
          </router-link>
        </div>
      </nav>

      <div class="sidebar-footer" style="margin-top:auto;">
        <router-link to="/" class="sidebar-footer-item">
          <el-icon><HomeFilled /></el-icon>
          <span>返回前台</span>
        </router-link>
      </div>
    </aside>

    <!-- Main Content -->
    <div class="main-content">
      <header class="app-header">
        <div class="header-left">
          <h1 class="header-title">{{ pageTitle }}</h1>
        </div>
        <div class="header-right">
          <router-link to="/admin/search" class="header-search-link" title="搜索管理">
            <el-icon style="font-size:20px"><Search /></el-icon>
          </router-link>
          <button class="header-action-btn" @click="refreshData" title="刷新">
            <el-icon :class="{ 'is-loading': store.loading }"><Refresh /></el-icon>
          </button>
        </div>
      </header>

      <main class="content-area">
        <slot />
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useGalleryStore } from '../stores/gallery'
import { ElMessage } from 'element-plus'
import {
  PictureFilled, HomeFilled, Setting, StarFilled,
  FolderOpened, Refresh, DataBoard, UploadFilled,
  Search, PriceTag
} from '@element-plus/icons-vue'

const route = useRoute()
const store = useGalleryStore()

const pageTitle = computed(() => {
  if (route.path === '/admin') return '后台管理'
  if (route.path === '/admin/upload') return '上传文件'
  if (route.path === '/admin/favorites') return '收藏管理'
  if (route.path === '/admin/search') return '搜索管理'
  if (route.path === '/admin/tags') return '标签管理'
  if (route.params.id) {
    const cat = store.categories.find(c => c.id == route.params.id)
    return cat ? `管理: ${cat.name}` : '管理分类'
  }
  return '后台管理'
})

async function refreshData() {
  await Promise.all([
    store.fetchStats(),
    store.fetchCategories(),
  ])
  ElMessage.success('已刷新')
}

onMounted(async () => {
  await Promise.all([
    store.fetchStats(),
    store.fetchCategories(),
  ])
})
</script>
