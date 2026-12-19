const API_BASE = '/api'

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'API request failed')
  }
  return res.json()
}

export const api = {
  health: () => request('/health'),
  evaluateLab: (sequence) =>
    request('/lab/evaluate', { method: 'POST', body: JSON.stringify({ sequence, mode: 'lab' }) }),

  getAutomataDefinitions: () => request('/automata/definitions'),
  runFsm: (inputs) => request('/automata/fsm', { method: 'POST', body: JSON.stringify({ inputs }) }),
  runDfa: (sequence, mode = 'standard') =>
    request('/automata/dfa', { method: 'POST', body: JSON.stringify({ sequence, mode }) }),
  runNfa: (sequence) => request('/automata/nfa', { method: 'POST', body: JSON.stringify({ sequence }) }),
  minimizeDfa: () => request('/automata/minimize'),

  getGrammarPresets: () => request('/grammar/presets'),
  runRegex: (sequence, pattern, preset_key) =>
    request('/grammar/regex', { method: 'POST', body: JSON.stringify({ sequence, pattern, preset_key }) }),
  generateCfg: (num_activities) =>
    request('/grammar/cfg/generate', { method: 'POST', body: JSON.stringify({ num_activities }) }),
  parseCfg: (sequence) =>
    request('/grammar/cfg/parse', { method: 'POST', body: JSON.stringify({ sequence }) }),
  getCfgAmbiguity: () => request('/grammar/cfg/ambiguity'),
  runPda: (sequence, mode) =>
    request('/grammar/pda', { method: 'POST', body: JSON.stringify({ sequence, mode }) }),

  runTm: (payload) => request('/tm/simulate', { method: 'POST', body: JSON.stringify(payload) }),

  getDecidability: (include_accepting = true) =>
    request(`/analysis/decidability?include_accepting=${include_accepting}`),
  runComplexity: (sizes) =>
    request('/analysis/complexity', { method: 'POST', body: JSON.stringify({ sizes }) }),

  listPatients: () => request('/patients'),
  createPatient: (payload) =>
    request('/patients', { method: 'POST', body: JSON.stringify(payload) }),
  listTherapists: () => request('/therapists'),
  listSessions: () => request('/sessions'),
  createSession: (payload) =>
    request('/sessions', { method: 'POST', body: JSON.stringify(payload) }),
  listValidations: () => request('/validations'),
}
