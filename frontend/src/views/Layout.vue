<template>
  <el-container class="layout-container">
    <el-aside width="200px">
      <div class="logo">
        <h3>会议室布置</h3>
      </div>
      <el-menu
        :default-active="activeMenu"
        router
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409EFF"
      >
        <el-menu-item index="/dashboard">
          <el-icon><DataAnalysis /></el-icon>
          <span>数据看板</span>
        </el-menu-item>
        <el-menu-item index="/tasks">
          <el-icon><List /></el-icon>
          <span>任务列表</span>
        </el-menu-item>
        <el-menu-item v-if="userRole === 'admin' || userRole === 'applicant'" index="/tasks/create">
          <el-icon><Plus /></el-icon>
          <span>创建任务</span>
        </el-menu-item>
        <el-sub-menu v-if="userRole === 'admin'" index="admin">
          <template #title>
            <el-icon><Setting /></el-icon>
            <span>系统管理</span>
          </template>
          <el-menu-item index="/users">
            <el-icon><User /></el-icon>
            <span>用户管理</span>
          </el-menu-item>
          <el-menu-item index="/meeting-rooms">
            <el-icon><OfficeBuilding /></el-icon>
            <span>会议室管理</span>
          </el-menu-item>
          <el-menu-item index="/setup-templates">
            <el-icon><CopyDocument /></el-icon>
            <span>布置模板</span>
          </el-menu-item>
          <el-menu-item index="/equipment-packages">
            <el-icon><Box /></el-icon>
            <span>设备包管理</span>
          </el-menu-item>
          <el-menu-item index="/time-slots">
            <el-icon><Clock /></el-icon>
            <span>时段管理</span>
          </el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header>
        <div class="header-right">
          <span>{{ userRoleText }}</span>
          <el-button type="text" @click="handleLogout">退出登录</el-button>
        </div>
      </el-header>
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { roleMap } from '@/types'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const activeMenu = computed(() => route.path)
const userRole = computed(() => userStore.userRole)
const userRoleText = computed(() => roleMap[userStore.userRole] || '')

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.layout-container {
  height: 100vh;
}

.el-aside {
  background-color: #304156;
  color: #fff;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #2b2f3a;
}

.logo h3 {
  color: #fff;
  margin: 0;
  font-size: 16px;
}

.el-menu {
  border-right: none;
}

.el-header {
  background-color: #fff;
  border-bottom: 1px solid #e6e6e6;
  display: flex;
  align-items: center;
  justify-content: flex-end;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.el-main {
  background-color: #f0f2f5;
  padding: 20px;
}
</style>
