import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  // ===== 后台登录 =====
  {
    path: '/admin/login',
    name: 'AdminLogin',
    component: () => import('../views/admin/Login.vue'),
  },
  // ===== 前台展示页 (Public Gallery) =====
  {
    path: '/',
    name: 'GalleryHome',
    component: () => import('../views/gallery/Home.vue'),
  },
  {
    path: '/category/:id',
    name: 'GalleryCategory',
    component: () => import('../views/gallery/CategoryDetail.vue'),
  },
  {
    path: '/favorites',
    name: 'GalleryFavorites',
    component: () => import('../views/gallery/Favorites.vue'),
  },
  // ===== 后台管理页 (Admin) =====
  {
    path: '/admin',
    name: 'AdminHome',
    component: () => import('../views/admin/Home.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/admin/category/:id',
    name: 'AdminCategoryDetail',
    component: () => import('../views/admin/CategoryDetail.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/admin/favorites',
    name: 'AdminFavorites',
    component: () => import('../views/admin/Favorites.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/admin/upload',
    name: 'AdminUpload',
    component: () => import('../views/admin/Upload.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/admin/search',
    name: 'AdminSearch',
    component: () => import('../views/admin/Search.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/admin/tags',
    name: 'AdminTags',
    component: () => import('../views/admin/Tags.vue'),
    meta: { requiresAuth: true },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// Navigation guard - check auth for admin routes
router.beforeEach((to, from, next) => {
  if (to.meta.requiresAuth) {
    const token = localStorage.getItem('admin_token')
    if (!token) {
      next({ name: 'AdminLogin', query: { redirect: to.fullPath } })
      return
    }
  }
  next()
})

export default router
