<template>
  <div class="login-page">
    <div class="login-card">
      <div class="login-header">
        <div class="login-logo">
          <div class="login-logo-icon">
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="3"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/></svg>
          </div>
        </div>
        <h1 class="login-title">后台管理</h1>
        <p class="login-desc">请输入管理员账号密码登录</p>
      </div>

      <el-form @submit.prevent="doLogin" class="login-form">
        <el-form-item>
          <el-input
            v-model="username"
            placeholder="用户名"
            size="large"
            prefix-icon="User"
            @keyup.enter="doLogin"
          />
        </el-form-item>
        <el-form-item>
          <el-input
            v-model="password"
            type="password"
            placeholder="密码"
            size="large"
            prefix-icon="Lock"
            show-password
            @keyup.enter="doLogin"
          />
        </el-form-item>
        <el-form-item>
          <el-button
            type="primary"
            size="large"
            :loading="loading"
            style="width:100%"
            @click="doLogin"
          >
            {{ loading ? '登录中...' : '登录' }}
          </el-button>
        </el-form-item>
        <div v-if="error" class="login-error">{{ error }}</div>
      </el-form>

      <div class="login-footer">
        <router-link to="/">返回首页</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const router = useRouter()
const username = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')

async function doLogin() {
  if (!username.value.trim() || !password.value) {
    error.value = '请输入用户名和密码'
    return
  }
  error.value = ''
  loading.value = true
  try {
    const fd = new FormData()
    fd.append('username', username.value)
    fd.append('password', password.value)
    const res = await fetch('/api/auth/login', { method: 'POST', body: fd })
    const data = await res.json()
    if (!res.ok) {
      error.value = data.detail || '登录失败'
      return
    }
    localStorage.setItem('admin_token', data.token)
    ElMessage.success('登录成功')
    router.push('/admin')
  } catch (e) {
    error.value = '网络错误，请重试'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(160deg, #2D2A3D 0%, #3A3550 35%, #4A3F5C 65%, #5C4A5A 100%);
  padding: 20px;
}

.login-card {
  width: 380px;
  max-width: 100%;
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  padding: 40px 36px 32px;
  box-shadow: 0 24px 80px rgba(0, 0, 0, 0.3);
}

.login-header {
  text-align: center;
  margin-bottom: 32px;
}

.login-logo {
  display: flex;
  justify-content: center;
  margin-bottom: 16px;
}

.login-logo-icon {
  width: 56px;
  height: 56px;
  background: linear-gradient(135deg, var(--primary), var(--accent));
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.login-title {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 6px;
}

.login-desc {
  font-size: 14px;
  color: var(--text-secondary);
}

.login-form {
  margin-bottom: 20px;
}

.login-error {
  text-align: center;
  color: var(--danger);
  font-size: 13px;
  margin-top: -12px;
}

.login-footer {
  text-align: center;
  font-size: 13px;
}

.login-footer a {
  color: var(--text-light);
  text-decoration: none;
}

.login-footer a:hover {
  color: var(--primary);
}
</style>
