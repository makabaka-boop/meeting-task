import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useUserStore = defineStore('user', () => {
  const token = ref<string>('')
  const userRole = ref<string>('')
  const userId = ref<number>(0)

  const setToken = (t: string) => {
    token.value = t
    localStorage.setItem('token', t)
  }

  const setUserRole = (role: string) => {
    userRole.value = role
    localStorage.setItem('user_role', role)
  }

  const setUserId = (id: number) => {
    userId.value = id
    localStorage.setItem('user_id', String(id))
  }

  const logout = () => {
    token.value = ''
    userRole.value = ''
    userId.value = 0
    localStorage.removeItem('token')
    localStorage.removeItem('user_role')
    localStorage.removeItem('user_id')
  }

  const initFromStorage = () => {
    token.value = localStorage.getItem('token') || ''
    userRole.value = localStorage.getItem('user_role') || ''
    userId.value = Number(localStorage.getItem('user_id')) || 0
  }

  return {
    token,
    userRole,
    userId,
    setToken,
    setUserRole,
    setUserId,
    logout,
    initFromStorage
  }
})
