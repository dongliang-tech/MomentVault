<template>
  <PublicLayout v-if="isPublicRoute">
    <router-view />
  </PublicLayout>
  <AdminLayout v-else-if="!isLoginRoute">
    <router-view />
  </AdminLayout>
  <router-view v-else />
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import PublicLayout from './layouts/PublicLayout.vue'
import AdminLayout from './layouts/AdminLayout.vue'

const route = useRoute()

const isPublicRoute = computed(() => {
  return !route.path.startsWith('/admin')
})

const isLoginRoute = computed(() => {
  return route.path === '/admin/login'
})
</script>
