import { createRouter, createWebHistory } from 'vue-router'
import LoginView from './views/LoginView.vue'
import StudentView from './views/StudentView.vue'
import TeacherView from './views/TeacherView.vue'
import { getRole } from './lib/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: () => (getRole() === 'teacher' ? '/teacher' : getRole() === 'student' ? '/student' : '/login') },
    { path: '/login', component: LoginView, meta: { public: true } },
    { path: '/student', component: StudentView, meta: { role: 'student' } },
    { path: '/teacher', component: TeacherView, meta: { role: 'teacher' } },
  ],
})

router.beforeEach((to) => {
  const role = getRole()
  if (to.meta.public) return true
  if (!role) return '/login'
  if (to.meta.role && to.meta.role !== role) {
    return role === 'teacher' ? '/teacher' : '/student'
  }
  return true
})

export default router
