import axios from 'axios'

// Client API — voir DTS section 6.1. L'attache du token JWT (Authorization:
// Bearer <token>) sur les routes protégées est ajoutée en L01.
export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
})
