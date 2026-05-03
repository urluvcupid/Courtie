import { reactive } from 'vue'

const TOKEN_KEY = 'courtie_access_token'
const USER_KEY = 'courtie_user'

function readStoredUser() {
  const storedUser = localStorage.getItem(USER_KEY)
  if (!storedUser) {
    return null
  }

  try {
    return JSON.parse(storedUser)
  } catch {
    localStorage.removeItem(USER_KEY)
    return null
  }
}

export const authState = reactive({
  token: localStorage.getItem(TOKEN_KEY),
  user: readStoredUser(),
})

export function getStoredToken() {
  return localStorage.getItem(TOKEN_KEY)
}

export function setAuth(token, user) {
  localStorage.setItem(TOKEN_KEY, token)
  localStorage.setItem(USER_KEY, JSON.stringify(user))
  authState.token = token
  authState.user = user
}

export function updateStoredUser(user) {
  localStorage.setItem(USER_KEY, JSON.stringify(user))
  authState.user = user
}

export function logout() {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(USER_KEY)
  authState.token = null
  authState.user = null
}
