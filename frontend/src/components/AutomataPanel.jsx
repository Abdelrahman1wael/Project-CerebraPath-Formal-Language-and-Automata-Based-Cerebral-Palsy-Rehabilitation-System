import React, { useEffect, useState } from 'react'
import { api } from '../api'
import MermaidDiagram from './MermaidDiagram'

export default function AutomataPanel() {
  const [subTab, setSubTab] = useState('dfa')
  const [dfaInput, setDfaInput] = useState('RAEEPEC')
  const [dfaResult, setDfaResult] = useState(null)

  const [nfaInput, setNfaInput] = useState('Assessment -> Motor Activity -> Rest -> Completion')
  const [nfaResult, setNfaResult] = useState(null)

  const [fsmInputs, setFsmInputs] = useState([
    'Register',
    'Assessment completed',
    'Start exercise',
    'Rest required',
    'Resume',
    'Exercises completed',
  ])
  const [fsmResult, setFsmResult] = useState(null)

  const [minResult, setMinResult] = useState(null)

  const runDfa = async (seq = dfaInput) => {
    const res = await api.runDfa(seq, 'standard')
    setDfaResult(res)
  }

  const runNfa = async (seq = nfaInput) => {
    const res = await api.runNfa(seq)
    setNfaResult(res)
  }

  const runFsm = async (events = fsmInputs) => {
    const res = await api.runFsm(events)
    setFsmResult(res)
  }

  const loadMinimization = async () => {
    const res = await api.minimizeDfa()
    setMinResult(res)
  }

  useEffect(() => {
    runDfa('RAEEPEC')
    runNfa('Assessment -> Motor Activity -> Rest -> Completion')
    runFsm(fsmInputs)
    loadMinimization()
  }, [])

  return (
    <div>
      <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem', flexWrap: 'wrap' }}>
        {[
          { id: 'dfa', label: 'DFA (Session Validation)' },
          { id: 'nfa', label: 'NFA (Multiple Paths)' },
          { id: 'fsm', label: 'FA State Machine (S0–S6)' },
          { id: 'min', label: 'DFA Minimization' },
        ].map((t) => (
          <button
            key={t.id}
            className={`btn ${subTab === t.id ? 'btn-primary' : ''}`}
            onClick={() => setSubTab(t.id)}
          >
            {t.label}
          </button>
        ))}
      </div>

      {subTab === 'dfa' && (
        <div className="card">
          <h2>Deterministic Finite Automaton (DFA)</h2>
          <p className="muted">
            Formal tuple <code className="mono">M = (Q, Σ, δ, q0, F)</code> with{' '}
            <code className="mono">Σ = &#123;R, A, E, P, C&#125;</code> (R=Registration, A=Assessment, E=Exercise, P=Pause, C=Completion).
          </p>
          <div className="input-row">
            <input
              type="text"
              className="mono"
              value={dfaInput}
              onChange={(e) => setDfaInput(e.target.value)}
            />
            <button className="btn btn-primary" onClick={() => runDfa()}>
              Validate DFA
            </button>
          </div>
          <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
            {['RAEEPEC', 'REEAC', 'RAEC', 'AEPEC'].map((ex) => (
              <button
                key={ex}
                className="chip mono"
                onClick={() => {
                  setDfaInput(ex)
                  runDfa(ex)
                }}
              >
                {ex}
              </button>
            ))}
          </div>

          {dfaResult && (
            <>
              <div className={`result-box ${dfaResult.accepted ? 'accepted' : 'rejected'}`}>
                <strong>{dfaResult.accepted ? 'Accepted' : 'Rejected'}</strong> — {dfaResult.explanation}
              </div>
              {dfaResult.trace?.length > 0 && (
                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        <th>Step</th>
                        <th>Symbol</th>
                        <th>From</th>
                        <th>To</th>
                        <th>Transition</th>
                      </tr>
                    </thead>
                    <tbody>
                      {dfaResult.trace.map((t) => (
                        <tr key={t.step}>
                          <td>{t.step}</td>
                          <td className="mono">{t.symbol}</td>
                          <td className="mono">{t.from_state}</td>
                          <td className="mono">{t.to_state}</td>
                          <td>{t.note}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
              <div style={{ marginTop: '1rem' }}>
                <MermaidDiagram chart={dfaResult.mermaid} />
              </div>
            </>
          )}
        </div>
      )}

      {subTab === 'nfa' && (
        <div className="card">
          <h2>Nondeterministic Finite Automaton (NFA)</h2>
          <p className="muted">
            Supports multiple valid session paths (Motor → Rest → Completion, Cognitive → Completion, or Motor → Cognitive → Completion).
          </p>
          <div className="input-row">
            <input
              type="text"
              className="mono"
              value={nfaInput}
              onChange={(e) => setNfaInput(e.target.value)}
            />
            <button className="btn btn-primary" onClick={() => runNfa()}>
              Simulate NFA
            </button>
          </div>
          <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
            {[
              'Assessment -> Motor Activity -> Rest -> Completion',
              'Assessment -> Cognitive Activity -> Completion',
              'Assessment -> Motor Activity -> Cognitive Activity -> Completion',
              'Motor Activity -> Completion',
            ].map((ex) => (
              <button
                key={ex}
                className="chip"
                onClick={() => {
                  setNfaInput(ex)
                  runNfa(ex)
                }}
              >
                {ex}
              </button>
            ))}
          </div>

          {nfaResult && (
            <>
              <div className={`result-box ${nfaResult.accepted ? 'accepted' : 'rejected'}`}>
                <strong>{nfaResult.accepted ? 'Accepted' : 'Rejected'}</strong> — {nfaResult.explanation}
              </div>
              {nfaResult.steps?.length > 0 && (
                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        <th>Step</th>
                        <th>Symbol</th>
                        <th>Active States Before</th>
                        <th>Active States After</th>
                      </tr>
                    </thead>
                    <tbody>
                      {nfaResult.steps.map((s) => (
                        <tr key={s.step}>
                          <td>{s.step}</td>
                          <td className="mono">{s.symbol}</td>
                          <td className="mono">{`{${s.from_states.join(', ')}}`}</td>
                          <td className="mono">{`{${s.to_states.join(', ')}}`}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
              <div style={{ marginTop: '1rem' }}>
                <MermaidDiagram chart={nfaResult.mermaid} />
              </div>
            </>
          )}
        </div>
      )}

      {subTab === 'fsm' && (
        <div className="card">
          <h2>Rehabilitation Session State Machine (S0–S6)</h2>
          <p className="muted">
            Click events to build a session workflow and simulate transitions across S0 (Registration) through S5 (Completed) or S6 (Cancelled).
          </p>
          <div style={{ display: 'flex', gap: '0.45rem', flexWrap: 'wrap', marginBottom: '0.75rem' }}>
            {[
              'Register',
              'Assessment completed',
              'Start exercise',
              'Rest required',
              'Resume',
              'Exercises completed',
              'Cancel',
            ].map((ev) => (
              <button
                key={ev}
                className="chip"
                onClick={() => {
                  const next = [...fsmInputs, ev]
                  setFsmInputs(next)
                  runFsm(next)
                }}
              >
                + {ev}
              </button>
            ))}
            <button
              className="btn"
              onClick={() => {
                setFsmInputs([])
                runFsm([])
              }}
            >
              Clear
            </button>
          </div>
          <div className="mono" style={{ padding: '0.6rem', background: '#f8fafc', borderRadius: 8, border: '1px solid #dce3ee' }}>
            {fsmInputs.length ? fsmInputs.join(' → ') : '(empty input)'}
          </div>
          {fsmResult && (
            <>
              <div className={`result-box ${fsmResult.accepted ? 'accepted' : 'rejected'}`}>
                <strong>Final State: {fsmResult.final_state} ({fsmResult.final_state_label})</strong> — {fsmResult.explanation}
              </div>
              <div style={{ marginTop: '1rem' }}>
                <MermaidDiagram chart={fsmResult.mermaid} />
              </div>
            </>
          )}
        </div>
      )}

      {subTab === 'min' && minResult && (
        <div className="card">
          <h2>DFA State Minimization (Partition Refinement)</h2>
          <p className="muted">
            Reduces an 8-state rehabilitation DFA with redundant exercise/pause states into{' '}
            <strong>{minResult.minimized_state_count}</strong> minimal equivalence classes.
          </p>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Minimized State</th>
                  <th>Equivalent Original States</th>
                </tr>
              </thead>
              <tbody>
                {minResult.equivalence_classes.map((eq) => (
                  <tr key={eq.minimized_state}>
                    <td className="mono">{eq.minimized_state}</td>
                    <td className="mono">{`{${eq.original_states.join(', ')}}`}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div style={{ marginTop: '1rem' }}>
            <MermaidDiagram chart={minResult.mermaid} />
          </div>
        </div>
      )}
    </div>
  )
}
