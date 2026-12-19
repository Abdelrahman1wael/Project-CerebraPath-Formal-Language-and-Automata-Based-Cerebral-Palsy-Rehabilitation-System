import React, { useEffect, useState } from 'react'
import { Play, SkipForward, RotateCcw } from 'lucide-react'
import { api } from '../api'

export default function TuringMachinePanel() {
  const [sequence, setSequence] = useState('R A E P E F')
  const [utmMode, setUtmMode] = useState(false)
  const [customJson, setCustomJson] = useState(
    JSON.stringify(
      [
        { state: 'q0', read: 'a', next_state: 'q0', write: 'b', move: 'R', description: 'Replace a with b' },
        { state: 'q0', read: '_', next_state: 'q_accept', write: '_', move: 'S', description: 'Accept on blank' },
      ],
      null,
      2,
    ),
  )
  const [result, setResult] = useState(null)
  const [viewStep, setViewStep] = useState(0)
  const [error, setError] = useState('')

  const runSimulation = async (seq = sequence, isUtm = utmMode) => {
    setError('')
    try {
      const payload = { sequence: seq }
      if (isUtm) {
        payload.custom_transitions = JSON.parse(customJson)
      }
      const res = await api.runTm(payload)
      setResult(res)
      setViewStep(res.trace.length)
    } catch (e) {
      setError(e.message)
    }
  }

  useEffect(() => {
    runSimulation('R A E P E F', false)
  }, [])

  const currentSnapshot =
    result && result.trace.length > 0 && viewStep > 0 && viewStep <= result.trace.length
      ? result.trace[viewStep - 1]
      : null

  const displayedTape = currentSnapshot
    ? currentSnapshot.tape_after
    : result
      ? result.final_tape
      : []
  const displayedHead = currentSnapshot
    ? currentSnapshot.head + (currentSnapshot.move === 'R' ? 1 : currentSnapshot.move === 'L' ? -1 : 0)
    : result
      ? result.head
      : 0

  return (
    <div className="card">
      <h2>Turing Machine & Universal TM Simulator</h2>
      <p className="muted">
        Single-tape Turing Machine with infinite blank-padded tape (<code className="mono">_</code>), read/write head, transition table, and step-by-step execution trace.
      </p>

      <div className="input-row">
        <input
          type="text"
          className="mono"
          value={sequence}
          onChange={(e) => setSequence(e.target.value)}
          placeholder="R A E P E F"
        />
        <button className="btn btn-primary" onClick={() => runSimulation()}>
          <Play size={16} /> Run TM
        </button>
        <label style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.88rem' }}>
          <input
            type="checkbox"
            checked={utmMode}
            onChange={(e) => {
              setUtmMode(e.target.checked)
              if (e.target.checked) setSequence('a a a')
              else setSequence('R A E P E F')
            }}
          />
          Universal TM (Custom Table)
        </label>
      </div>

      {utmMode && (
        <div style={{ marginBottom: '1rem' }}>
          <label className="muted">Encoded Machine Definition (JSON transition rules):</label>
          <textarea
            rows={5}
            className="mono"
            style={{ width: '100%', marginTop: '0.35rem' }}
            value={customJson}
            onChange={(e) => setCustomJson(e.target.value)}
          />
        </div>
      )}

      {error && <div className="result-box rejected">{error}</div>}

      {result && (
        <>
          <div className={`result-box ${result.accepted ? 'accepted' : 'rejected'}`}>
            <strong>{result.accepted ? 'Accepted' : 'Rejected'}</strong> ({result.final_state}) — {result.explanation}
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginTop: '1rem' }}>
            <button className="btn" onClick={() => setViewStep(0)} disabled={viewStep <= 0}>
              <RotateCcw size={14} /> Reset View
            </button>
            <button
              className="btn"
              onClick={() => setViewStep((s) => Math.min(result.trace.length, s + 1))}
              disabled={viewStep >= result.trace.length}
            >
              <SkipForward size={14} /> Step ({viewStep}/{result.trace.length})
            </button>
          </div>

          <div className="tape-container">
            {displayedTape.map((cell, idx) => (
              <div key={idx} className={`tape-cell ${idx === displayedHead ? 'head' : ''}`}>
                {idx === displayedHead && <span className="tape-head-label">HEAD</span>}
                <span>{cell}</span>
              </div>
            ))}
          </div>

          <div className="grid-2">
            <div>
              <h3>Execution Trace</h3>
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Step</th>
                      <th>State</th>
                      <th>Read</th>
                      <th>Write</th>
                      <th>Move</th>
                      <th>Next</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.trace.map((t) => (
                      <tr key={t.step} style={{ background: t.step === viewStep ? '#eff6ff' : undefined }}>
                        <td>{t.step}</td>
                        <td className="mono">{t.state}</td>
                        <td className="mono">{t.read}</td>
                        <td className="mono">{t.write}</td>
                        <td className="mono">{t.move}</td>
                        <td className="mono">{t.next_state}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div>
              <h3>Transition Table δ(q, a)</h3>
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>State</th>
                      <th>Read</th>
                      <th>Next</th>
                      <th>Write</th>
                      <th>Move</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.transition_table.map((row, idx) => (
                      <tr key={idx}>
                        <td className="mono">{row.state}</td>
                        <td className="mono">{row.read}</td>
                        <td className="mono">{row.next_state}</td>
                        <td className="mono">{row.write}</td>
                        <td className="mono">{row.move}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  )
}
