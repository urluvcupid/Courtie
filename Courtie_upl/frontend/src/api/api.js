import axios from 'axios'
import { getStoredToken } from '../auth/auth'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
})

api.interceptors.request.use((config) => {
  const token = getStoredToken()

  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  } else if (config.headers.Authorization) {
    delete config.headers.Authorization
  }

  return config
})

export async function registerUser(data) {
  const response = await api.post('/auth/register', data)
  return response.data
}

export async function loginUser(data) {
  const response = await api.post('/auth/login', data)
  return response.data
}

export async function getAuthMe() {
  const response = await api.get('/auth/me')
  return response.data
}

export async function getMyProfile() {
  const response = await api.get('/users/me')
  return response.data
}

export async function updateMyProfile(data) {
  const response = await api.patch('/users/me', data)
  return response.data
}

export async function getMyActivity() {
  const response = await api.get('/users/me/activity')
  return response.data
}

export async function getMyGames() {
  const response = await api.get('/users/me/games')
  return response.data
}

export async function getMyCreatedGames() {
  const response = await api.get('/users/me/created-games')
  return response.data
}

export async function getPublicUserProfile(username) {
  const response = await api.get(`/users/${encodeURIComponent(username)}/public`)
  return response.data
}

export async function getMyMessages() {
  const response = await api.get('/users/me/messages')
  return response.data
}

export async function deleteMyMessage(messageId) {
  const response = await api.delete(`/users/me/messages/${messageId}`)
  return response.data
}

export async function getVenues() {
  const response = await api.get('/venues')
  return response.data
}

export async function getVenue(id) {
  const response = await api.get(`/venues/${id}`)
  return response.data
}

export async function createGame(venueId, data) {
  const response = await api.post(`/venues/${venueId}/games`, data)
  return response.data
}

export async function getVenueGames(venueId) {
  const response = await api.get(`/venues/${venueId}/games`)
  return response.data
}

export async function getGame(gameId) {
  const response = await api.get(`/games/${gameId}`)
  return response.data
}

export async function joinGame(gameId) {
  const response = await api.post(`/games/${gameId}/join`)
  return response.data
}

export async function leaveGame(gameId) {
  const response = await api.delete(`/games/${gameId}/leave`)
  return response.data
}

export async function cancelGame(gameId) {
  const response = await api.patch(`/games/${gameId}/cancel`)
  return response.data
}

export async function updateGame(gameId, data) {
  const response = await api.patch(`/games/${gameId}`, data)
  return response.data
}

export async function deleteGame(gameId) {
  const response = await api.delete(`/games/${gameId}`)
  return response.data
}

export async function deleteGameAsAdmin(gameId) {
  const response = await api.delete(`/admin/games/${gameId}`)
  return response.data
}

export async function createVenue(data) {
  const response = await api.post('/admin/venues', data)
  return response.data
}

export async function updateVenue(venueId, data) {
  const response = await api.patch(`/admin/venues/${venueId}`, data)
  return response.data
}

export async function deleteVenue(venueId) {
  const response = await api.delete(`/admin/venues/${venueId}`)
  return response.data
}

export async function getAdminReports() {
  const response = await api.get('/admin/reports')
  return response.data
}

export async function resolveReport(reportId) {
  const response = await api.patch(`/admin/reports/${reportId}/resolve`)
  return response.data
}

export async function deleteMessageAsAdmin(messageId) {
  const response = await api.delete(`/admin/messages/${messageId}`)
  return response.data
}

export async function joinVenue(venueId, data) {
  const response = await api.post(`/venues/${venueId}/join`, data)
  return response.data
}

export async function joinVenueAsMe(venueId, data) {
  const response = await api.post(`/venues/${venueId}/join/me`, data)
  return response.data
}

export async function leaveVenue(venueId, username) {
  const response = await api.delete(
    `/venues/${venueId}/players/${encodeURIComponent(username)}`,
  )
  return response.data
}

export async function leaveVenueAsMe(venueId) {
  const response = await api.delete(`/venues/${venueId}/leave/me`)
  return response.data
}

export async function getMessages(venueId) {
  const response = await api.get(`/venues/${venueId}/messages`)
  return response.data
}

export async function createMessage(venueId, data) {
  const response = await api.post(`/venues/${venueId}/messages`, data)
  return response.data
}

export async function createMessageAsMe(venueId, data) {
  const response = await api.post(`/venues/${venueId}/messages/me`, data)
  return response.data
}

export async function deleteVenueMessageAsMe(venueId, messageId) {
  const response = await api.delete(`/venues/${venueId}/messages/${messageId}/me`)
  return response.data
}

export async function reportMessage(messageId, data) {
  const response = await api.post(`/messages/${messageId}/report`, data)
  return response.data
}

export async function predictAdoption(data) {
  const response = await api.post('/predict-adoption', data)
  return response.data
}

export function getErrorMessage(error, fallback = 'Something went wrong. Please try again.') {
  return error?.response?.data?.detail || error?.message || fallback
}
