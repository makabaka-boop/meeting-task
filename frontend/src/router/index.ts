import { createRouter, createWebHistory, RouteRecordRaw } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue')
  },
  {
    path: '/',
    component: () => import('@/views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue')
      },
      {
        path: 'tasks',
        name: 'Tasks',
        component: () => import('@/views/Tasks.vue')
      },
      {
        path: 'tasks/create',
        name: 'CreateTask',
        component: () => import('@/views/TaskForm.vue')
      },
      {
        path: 'tasks/:id/edit',
        name: 'EditTask',
        component: () => import('@/views/TaskForm.vue')
      },
      {
        path: 'tasks/:id',
        name: 'TaskDetail',
        component: () => import('@/views/TaskDetail.vue')
      },
      {
        path: 'meeting-rooms',
        name: 'MeetingRooms',
        component: () => import('@/views/admin/MeetingRooms.vue'),
        meta: { roles: ['admin'] }
      },
      {
        path: 'setup-templates',
        name: 'SetupTemplates',
        component: () => import('@/views/admin/SetupTemplates.vue'),
        meta: { roles: ['admin'] }
      },
      {
        path: 'equipment-packages',
        name: 'EquipmentPackages',
        component: () => import('@/views/admin/EquipmentPackages.vue'),
        meta: { roles: ['admin'] }
      },
      {
        path: 'time-slots',
        name: 'TimeSlots',
        component: () => import('@/views/admin/TimeSlots.vue'),
        meta: { roles: ['admin'] }
      },
      {
        path: 'users',
        name: 'Users',
        component: () => import('@/views/admin/Users.vue'),
        meta: { roles: ['admin'] }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  userStore.initFromStorage()

  const token = userStore.token
  const userRole = userStore.userRole

  if (to.path === '/login') {
    if (token) {
      next('/')
    } else {
      next()
    }
  } else {
    if (!token) {
      next('/login')
    } else {
      const requiredRoles = to.meta.roles as string[] | undefined
      if (requiredRoles && !requiredRoles.includes(userRole)) {
        next('/dashboard')
      } else {
        next()
      }
    }
  }
})

export default router
