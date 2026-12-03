/**
 * 文件名称：endpoints.ts
 * 所属层级：接口调用层（api）
 * 功能说明：按业务流程分组的类型化接口函数，页面只调用本文件，不直接拼路径。
 *
 */

import { api, newRequestId } from './client'
import type {
  AssignableDoctor,
  AuthStatusOut,
  EventPage,
  EvidenceSearchResult,
  EvidenceStatus,
  FlowUnitOut,
  LoginOut,
  Patient,
  PatientCreateIn,
  PatientImportOut,
  StateOut,
  TestContextOut,
  UserOut,
  ReferenceData,
  ClinicalV03Result,
} from '../types'

/** 账号相关接口。 */
export const authApi = {
  status: (signal?: AbortSignal) => api.get<AuthStatusOut>('/api/auth/status', signal),
  bootstrap: (payload: { username: string; display_name: string; password: string }) =>
    api.post<LoginOut>('/api/auth/bootstrap', payload),
  login: (payload: { username: string; password: string }) =>
    api.post<LoginOut>('/api/auth/login', payload),
  register: (payload: {
    username: string
    display_name: string
    department: string | null
    password: string
    password_confirm: string
    invite_code?: string
  }) => api.post<{ message: string }>('/api/auth/register', payload),
  logout: () => api.post<void>('/api/auth/logout'),
  me: (signal?: AbortSignal) => api.get<UserOut>('/api/auth/me', signal),
  assignableDoctors: (signal?: AbortSignal) =>
    api.get<AssignableDoctor[]>('/api/auth/assignable-doctors', signal),
}

/** 患者档案相关接口。 */
export const patientApi = {
  list: (signal?: AbortSignal) => api.get<Patient[]>('/api/patients', signal),
  create: (payload: PatientCreateIn) => api.post<Patient>('/api/patients', payload),
  updateProfile: (id: number, payload: PatientCreateIn) =>
    api.put<Patient>(`/api/patients/${id}/profile`, payload),
  importFile: (file: File) => {
    const body = new FormData()
    body.append('file', file)
    return api.post<PatientImportOut>('/api/patients/import', body)
  },
  get: (id: number, signal?: AbortSignal) => api.get<Patient>(`/api/patients/${id}`, signal),
  events: (id: number, signal?: AbortSignal) =>
    api.get<EventPage>(`/api/patients/${id}/events?limit=20`, signal),
  transferOwner: (id: number, ownerId: number) =>
    api.put<Patient>(`/api/patients/${id}/owner`, { owner_id: ownerId }),
  updateHeight: (id: number, heightCm: number) =>
    api.put<Patient>(`/api/patients/${id}/height`, { height_cm: heightCm }),
}

/** 登录前后均可读取的非敏感参考字典。 */
export const referenceApi = {
  get: (signal?: AbortSignal) => api.get<ReferenceData>('/api/reference', signal),
}

/** 页脚显示实际运行版本，不在前端写死。 */
export const systemApi = {
  health: (signal?: AbortSignal) => api.get<{ status: string; version: string }>('/api/health', signal),
}

/** 领域数据（由后端导出，前端只渲染不硬编码）。 */
export const domainApi = {
  states: (signal?: AbortSignal) => api.get<StateOut[]>('/api/domain/states', signal),
  flowUnits: (signal?: AbortSignal) => api.get<FlowUnitOut[]>('/api/domain/flow-units', signal),
}

/** 全局只读医学依据；不依赖患者归属，但后端仍要求有效登录。 */
export const evidenceApi = {
  original: (key: string) => api.blob(`/api/evidence/materials/${encodeURIComponent(key)}/original`),
  status: (signal?: AbortSignal) => api.get<EvidenceStatus>('/api/evidence/status', signal),
  search: (query: string, limit = 20, signal?: AbortSignal) => {
    const params = new URLSearchParams({ q: query, limit: String(limit) })
    return api.get<EvidenceSearchResult>(`/api/evidence/search?${params.toString()}`, signal)
  },
}

/** 测试支持接口。后端仍会执行测试模式、账号、患者三重守卫。 */
export const testSupportApi = {
  context: (signal?: AbortSignal) => api.get<TestContextOut>('/api/test-context', signal),
  setSimulatedDate: (simulatedDate: string | null) =>
    api.post<TestContextOut>('/api/test-context/simulated-date', {
      simulated_date: simulatedDate,
    }),
  jumpState: (patientId: number, targetState: string) =>
    api.post<Patient>(`/api/patients/${patientId}/debug/jump-state`, {
      target_state: targetState,
      request_id: newRequestId('debug'),
    }),
}

/** 临床流程 v0.3：所有写入都携带患者版本与幂等键。 */
export const clinicalV03Api = {
  submit: (
    patientId: number,
    action: string,
    expectedRevision: number,
    payload: Record<string, unknown>,
  ) => api.post<ClinicalV03Result>(`/api/patients/${patientId}/clinical-v03/${action}`, {
    clinical_contract_version: 'v0.3',
    request_id: newRequestId(`v03-${action}`),
    expected_revision: expectedRevision,
    ...payload,
  }),
  observation: (patientId: number, signal?: AbortSignal) =>
    api.get<ClinicalV03Result>(`/api/patients/${patientId}/clinical-v03/observation`, signal),
}
