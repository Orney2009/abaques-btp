import { AxiosError, type InternalAxiosRequestConfig } from 'axios'
import { onTestFinished } from 'vitest'
import { api } from '@/services/api'

/**
 * Remplace la couche HTTP du client `api` pour le test en cours : `repondre`
 * renvoie le corps d'une réponse 200, ou lève `erreurHttp` / `erreurReseau`.
 */
export function simulerApi(repondre: (config: InternalAxiosRequestConfig) => unknown) {
  const adapterOrigine = api.defaults.adapter
  api.defaults.adapter = async (config: InternalAxiosRequestConfig) => ({
    data: await repondre(config),
    status: 200,
    statusText: 'OK',
    headers: {},
    config,
  })
  onTestFinished(() => {
    api.defaults.adapter = adapterOrigine
  })
}

export function erreurHttp(config: InternalAxiosRequestConfig, status: number, data: unknown = {}) {
  const reponse = { data, status, statusText: '', headers: {}, config }
  return new AxiosError(`Request failed with status code ${status}`, AxiosError.ERR_BAD_REQUEST, config, null, reponse)
}

export function erreurReseau(config: InternalAxiosRequestConfig) {
  return new AxiosError('Network Error', AxiosError.ERR_NETWORK, config)
}
