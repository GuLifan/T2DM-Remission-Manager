/**
 * 文件名称：PatientWorkspacePage.test.tsx
 * 所属层级：页面测试（pages）
 * 功能说明：验证患者工作台的导航与单轨渲染规则。

 * 覆盖要点：
 *   1. 未到达的流程单元必须禁用（防止跳步）；
 *   2. 已完成单元可点击回看，回看为只读；
 *   3. 当前环节只渲染一套临床工作区（不再区分旧流程页面）；
 *   4. 旧契约患者给出明确提示，不静默进入不可用界面。
 */

import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'

vi.mock('./clinical/ClinicalPage', () => ({
  default: ({ patient }: { patient: { id: number; current_state: string } }) => (
    <div data-testid="clinical-page">单轨临床工作区 {patient.current_state}</div>
  ),
}))

import PatientWorkspacePage from './PatientWorkspacePage'

const PATIENT = {
  id: 7,
  name: '测试患者',
  gender: '女',
  birth_date: '1980-01-01',
  medical_record_no: 'MRN-UI-0001',
  department: '内分泌科',
  contact_phone: null,
  created_by: 1,
  owner_id: 1,
  owner_display_name: '张医生',
  can_edit: true,
  profile_complete: true,
  is_test_patient: false,
  clinical_contract_version: 'v0.3',
  clinical_revision: 3,
  // 当前处于阶段复评（第 3 个单元）
  current_state: 'ST32',
  stage: '缓解诱导',
  stage_goal: '减重',
  interventions: '结构化生活方式',
  next_review_date: '2026-12-20',
  height_cm: 170,
  weight_kg: 80,
  bmi: 27.7,
  last_med_stop_date: null,
  lifestyle_start_date: null,
  surgery_date: null,
  earliest_judge_date: null,
  remission_confirmed_date: null,
  has_glucose_lowering_drug: true,
  drug_purpose: '器官获益',
  observation_status: 'none',
  observation_cycle: 0,
  applicable_interventions: null,
  actual_stop_confirmed: null,
  current_remission_evaluation: null,
  objective_assessment_event_id: null,
  archived: false,
  created_at: '2026-09-01T09:00:00',
  updated_at: '2026-09-24T09:00:00',
}

const FLOW_UNITS = [
  { key: 'pre', index: 1, label: '60秒缓解预评估', states: ['ST10'] },
  { key: 'full', index: 2, label: '完整评估与计划', states: ['ST20'] },
  { key: 'review', index: 3, label: '阶段复评', states: ['ST31', 'ST32'] },
  { key: 'obs', index: 4, label: '缓解观察期', states: ['ST40'] },
  { key: 'judge', index: 5, label: '缓解判定', states: ['ST50'] },
  { key: 'post', index: 6, label: '缓解后复评', states: ['ST60'] },
]

const EVENTS = {
  total: 2,
  items: [
    {
      id: 2,
      rule_id: 'T01',
      source: 'doctor',
      source_state: 'ST10',
      target_state: 'ST20',
      template_id: 'OUT-E1-ENTER',
      output_text: '当前可进入完整缓解评估。',
      operator_id: 1,
      simulated_date: null,
      created_at: '2026-09-10T10:00:00',
    },
    {
      id: 1,
      rule_id: 'P01',
      source: 'doctor',
      source_state: 'ST00',
      target_state: 'ST10',
      template_id: null,
      output_text: '医生已确认重新发起本次预评估。',
      operator_id: 1,
      simulated_date: null,
      created_at: '2026-09-09T09:00:00',
    },
  ],
}

function jsonOk(body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status: 200,
    headers: { 'Content-Type': 'application/json' },
  })
}

function stubFetch(options?: { patient?: typeof PATIENT; canUseTestTools?: boolean }) {
  const loadedPatient = options?.patient ?? PATIENT
  const fetchMock = vi.fn((input: RequestInfo | URL) => {
    const url = String(input)
    if (url.includes('/clinical-v04/records')) return Promise.resolve(jsonOk([]))
    if (url.includes('/api/patients/7/events')) return Promise.resolve(jsonOk(EVENTS))
    if (url.includes('/api/patients/7/debug/jump-state')) {
      return Promise.resolve(jsonOk({ ...loadedPatient, current_state: 'ST40', stage: null }))
    }
    if (url.includes('/api/patients/7')) return Promise.resolve(jsonOk(loadedPatient))
    if (url.includes('/api/auth/assignable-doctors')) {
      return Promise.resolve(jsonOk([{ id: 2, display_name: '李医生', department: '内分泌科' }]))
    }
    if (url.includes('/api/domain/flow-units')) return Promise.resolve(jsonOk(FLOW_UNITS))
    if (url.includes('/api/evidence/status')) {
      return Promise.resolve(
        jsonOk({
          expected_count: 4,
          indexed_count: 4,
          searchable: true,
          last_imported_at: '2026-09-24T10:00:00',
          materials: [],
        }),
      )
    }
    if (url.includes('/api/domain/states')) {
      return Promise.resolve(
        jsonOk([
          { code: 'ST32', name: '主动管理—缓解诱导阶段' },
          { code: 'ST40', name: '缓解观察期' },
        ]),
      )
    }
    if (url.includes('/api/test-context')) {
      return Promise.resolve(
        jsonOk({
          test_mode_enabled: options?.canUseTestTools ?? false,
          can_use_test_tools: options?.canUseTestTools ?? false,
          real_date: '2026-09-24',
          effective_date: '2026-09-24',
          simulated_date: null,
        }),
      )
    }
    return Promise.resolve(jsonOk({}))
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

const DOCTOR = {
  id: 1,
  username: 'doctor',
  display_name: '张医生',
  role: 'doctor',
  is_test_account: false,
  simulated_date: null,
}

describe('PatientWorkspacePage 导航与单轨渲染', () => {
  afterEach(() => vi.restoreAllMocks())

  it('未到达的流程单元被禁用，已完成单元可点击回看', async () => {
    stubFetch()
    render(<PatientWorkspacePage patientId={7} currentUser={DOCTOR} onBack={() => undefined} />)

    const observation = await screen.findByRole('button', { name: /缓解观察期/ })
    expect(observation).toBeDisabled()
    const preAssessment = screen.getByRole('button', { name: /60秒缓解预评估/ })
    expect(preAssessment).toBeEnabled()
  })

  it('点击已完成单元进入只读回看，且不出现提交按钮', async () => {
    stubFetch()
    const user = userEvent.setup()
    render(<PatientWorkspacePage patientId={7} currentUser={DOCTOR} onBack={() => undefined} />)

    await user.click(await screen.findByRole('button', { name: /60秒缓解预评估/ }))
    expect(await screen.findByText(/该环节的历史记录/)).toBeInTheDocument()
    expect(screen.getByText('当前可进入完整缓解评估。')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /保存|提交/ })).not.toBeInTheDocument()
  })

  it('当前环节只渲染一套临床工作区', async () => {
    stubFetch()
    render(<PatientWorkspacePage patientId={7} currentUser={DOCTOR} onBack={() => undefined} />)
    expect(await screen.findByTestId('clinical-page')).toHaveTextContent('ST32')
  })

  it('旧契约患者给出明确提示，不渲染不可用界面', async () => {
    stubFetch({ patient: { ...PATIENT, clinical_contract_version: 'v1.0' } })
    render(<PatientWorkspacePage patientId={7} currentUser={DOCTOR} onBack={() => undefined} />)
    expect(await screen.findByText(/该病例采用旧版流程资料/)).toBeInTheDocument()
    expect(screen.queryByTestId('clinical-page')).not.toBeInTheDocument()
  })

  it('非责任医生工作台显示明确只读原因', async () => {
    stubFetch({ patient: { ...PATIENT, owner_id: 2, owner_display_name: '李医生', can_edit: false } })
    render(<PatientWorkspacePage patientId={7} currentUser={DOCTOR} onBack={() => undefined} />)
    expect(await screen.findByText('您的账户暂无权限编辑此条记录')).toBeInTheDocument()
  })

  it('管理员保留身高更正但不转移病例归属', async () => {
    const fetchMock = stubFetch()
    render(
      <PatientWorkspacePage
        patientId={7}
        currentUser={{ ...DOCTOR, id: 9, role: 'admin', display_name: '管理员' }}
        onBack={() => undefined}
      />,
    )
    await screen.findByText(/责任医生：张医生/)
    expect(screen.queryByRole('button', { name: '转移责任医生' })).not.toBeInTheDocument()
    expect(fetchMock.mock.calls.some(([url]) => String(url).endsWith('/owner'))).toBe(false)
  })

  it('从工作台唯一入口打开真实医学依据抽屉', async () => {
    stubFetch()
    const user = userEvent.setup()
    render(<PatientWorkspacePage patientId={7} currentUser={DOCTOR} onBack={() => undefined} />)
    const trigger = await screen.findByRole('button', { name: '查阅医学依据' })
    await user.click(trigger)
    expect(await screen.findByRole('dialog', { name: '医学依据' })).toBeInTheDocument()
    expect(await screen.findByText('已载入 4 份医学依据。')).toBeInTheDocument()
  })
})
