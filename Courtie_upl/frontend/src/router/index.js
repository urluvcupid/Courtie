import { createRouter, createWebHistory } from 'vue-router'
import Home from '../pages/Home.vue'
import VenuePage from '../pages/VenuePage.vue'
import PredictorPage from '../pages/PredictorPage.vue'
import LoginPage from '../pages/LoginPage.vue'
import RegisterPage from '../pages/RegisterPage.vue'
import ProfilePage from '../pages/ProfilePage.vue'
import AdminPage from '../pages/AdminPage.vue'
import PublicProfilePage from '../pages/PublicProfilePage.vue'
import { authState } from '../auth/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: Home,
    },
    {
      path: '/venues/:id',
      name: 'venue',
      component: VenuePage,
      props: true,
    },
    {
      path: '/predictor',
      name: 'predictor',
      component: PredictorPage,
      meta: {
        requiresAdmin: true,
      },
    },
    {
      path: '/login',
      name: 'login',
      component: LoginPage,
    },
    {
      path: '/register',
      name: 'register',
      component: RegisterPage,
    },
    {
      path: '/profile',
      name: 'profile',
      component: ProfilePage,
    },
    {
      path: '/users/:username',
      name: 'public-profile',
      component: PublicProfilePage,
      props: true,
    },
    {
      path: '/admin',
      name: 'admin',
      component: AdminPage,
    },
  ],
})

router.beforeEach((to) => {
  if (!to.meta.requiresAdmin) {
    return true
  }

  if (authState.user?.role === 'admin') {
    return true
  }

  if (authState.token) {
    return { name: 'home' }
  }

  return { name: 'login' }
})

export default router
