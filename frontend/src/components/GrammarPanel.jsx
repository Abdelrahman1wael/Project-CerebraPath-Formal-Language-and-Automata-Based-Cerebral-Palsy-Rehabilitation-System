import React, { useEffect, useState } from 'react'
import { api } from '../api'
import MermaidDiagram from './MermaidDiagram'

export default function GrammarPanel() {
  const [subTab, setSubTab] = useState('regex')

  // Regex
  const [presetKey, setPresetKey] = useState('session_activity')
  const [pattern, setPattern] = useState('^R(A|B)((E|C)+P?)*F$')
  const [regexInput, setRegexInput] = useState('RAEEPF')
  const [regexResult, setRegexResult] = useState(null)
  const [presets, setPresets] = useState({})

  // CFG
  const [numActivities, setNumActivities] = useState(3)
  const [cfgGen, setCfgGen] = useState(null)
  const [cfgInput, setCfgInput] = useState('Registration Assessment BalanceActivity Rest MemoryActivity Completion')
  const [cfgParse, setCfgParse] = useState(null)
  const [ambiguity, setAmbiguity] = useState(null)

  // PDA
  const [pdaMode, setPdaMode] = useState('ab')
  const [pdaInput, setPdaInput] = useState('aaabbb')
  const [pdaResult, setPdaResult] = useState(null)

  useEffect(() => {
    api.getGrammarPresets().then((d) => setPresets(d.regex_presets || {}))
    api.runRegex('RAEEPF', '^R(A|B)(E|C)*P?F$', 'session_activity').then(setRegexResult)
    api.generateCfg(3).then(setCfgGen)
    api.parseCfg('Registration Assessment BalanceActivity Rest MemoryActivity Completion').then(setCfgParse)
    api.getCfgAmbiguity().then(setAmbiguity)
    api.runPda('aaabbb', 'ab').then(setPdaResult)
  }, [])

  const handlePresetChange = (key) => {
    setPresetKey(key)
    const p = presets[key]
    if (p) {
      setPattern(p.pattern)
      setRegexInput(p.example_valid)
      api.runRegex(p.example_valid, p.pattern, key).then(setRegexResult)
    }
  }

  return (
    <div>
      <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem', flexWrap: 'wrap' }}>
        {[
          { id: 'regex', label: 'Regular Expressions' },
          { id: 'cfg', label: 'CFG & Parse Trees' },
          { id: 'ambiguity', label: 'CFG Ambiguity' },
          { id: 'pda', label: 'PDA (Nested Stack)' },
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

      {subTab === 'regex' && (
        <div className="card">
          <h2>Regular Expression Validator</h2>
          <div className="input-row">
            <select value={presetKey} onChange={(e) => handlePresetChange(e.target.value)}>
              {Object.entries(presets).map(([k, v]) => (
                <option key={k} value={k}>
                  {v.name}
                </option>
              ))}
            </select>
            <input
              type="text"
              className="mono"
              value={pattern}
              onChange={(e) => setPattern(e.target.value)}
              placeholder="Regex pattern"
            />
          </div>
          <div className="input-row">
            <input
              type="text"
              className="mono"
              value={regexInput}
              onChange={(e) => setRegexInput(e.target.value)}
              placeholder="Input string"
            />
            <button
              className="btn btn-primary"
              onClick={() => api.runRegex(regexInput, pattern, presetKey).then(setRegexResult)}
            >
              Match Regex
            </button>
          </div>
          {presets[presetKey] && (
            <p className="muted">{presets[presetKey].description}</p>
          )}
          {regexResult && (
            <div className={`result-box ${regexResult.accepted ? 'accepted' : 'rejected'}`}>
              <strong>{regexResult.accepted ? 'Accepted' : 'Rejected'}</strong> — {regexResult.explanation}
            </div>
          )}
        </div>
      )}

      {subTab === 'cfg' && (
        <div className="grid-2">
          <div className="card">
            <h2>CFG Program Generator</h2>
            <p className="muted">
              Generates structurally valid rehabilitation programs from <code className="mono">G = (V, Σ, P, S)</code>.
            </p>
            <div className="input-row">
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                Activities:
                <input
                  type="number"
                  min={1}
                  max={8}
                  value={numActivities}
                  onChange={(e) => setNumActivities(Number(e.target.value))}
                  style={{ width: 70 }}
                />
              </label>
              <button
                className="btn btn-primary"
                onClick={() => api.generateCfg(numActivities).then(setCfgGen)}
              >
                Generate Program
              </button>
            </div>
            {cfgGen && (
              <>
                <div className="result-box accepted">
                  <div className="mono" style={{ fontWeight: 600 }}>{cfgGen.sequence}</div>
                  <p className="muted" style={{ marginBottom: 0, marginTop: '0.4rem' }}>
                    {cfgGen.notice}
                  </p>
                </div>
                <div style={{ marginTop: '1rem' }}>
                  <MermaidDiagram chart={cfgGen.mermaid} />
                </div>
              </>
            )}
          </div>

          <div className="card">
            <h2>CFG Membership & Parse Tree</h2>
            <div className="input-row">
              <input
                type="text"
                className="mono"
                value={cfgInput}
                onChange={(e) => setCfgInput(e.target.value)}
              />
              <button
                className="btn btn-primary"
                onClick={() => api.parseCfg(cfgInput).then(setCfgParse)}
              >
                Parse
              </button>
            </div>
            {cfgParse && (
              <>
                <div className={`result-box ${cfgParse.accepted ? 'accepted' : 'rejected'}`}>
                  <strong>{cfgParse.accepted ? 'Accepted' : 'Rejected'}</strong> — {cfgParse.explanation}
                </div>
                {cfgParse.mermaid && (
                  <div style={{ marginTop: '1rem' }}>
                    <MermaidDiagram chart={cfgParse.mermaid} />
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      )}

      {subTab === 'ambiguity' && ambiguity && (
        <div className="card">
          <h2>CFG Ambiguity Demonstration</h2>
          <p className="muted">{ambiguity.explanation}</p>
          <p>
            <strong>Grammar:</strong> <code className="mono">{ambiguity.grammar}</code> |{' '}
            <strong>String:</strong> <code className="mono">{ambiguity.sequence}</code>
          </p>
          <div className="grid-2">
            {ambiguity.trees.map((t) => (
              <div key={t.name}>
                <h3>{t.name}</h3>
                <MermaidDiagram chart={t.mermaid} />
              </div>
            ))}
          </div>
        </div>
      )}

      {subTab === 'pda' && (
        <div className="card">
          <h2>Pushdown Automaton (PDA) — Nested Activity Validator</h2>
          <div className="input-row">
            <select
              value={pdaMode}
              onChange={(e) => {
                const m = e.target.value
                setPdaMode(m)
                const sample =
                  m === 'ab'
                    ? 'aaabbb'
                    : 'Session ExerciseGroup Exercise1 Exercise2 RestGroup RestActivity EndRestGroup EndExerciseGroup SessionCompleted'
                setPdaInput(sample)
                api.runPda(sample, m).then(setPdaResult)
              }}
            >
              <option value="ab">Abstract Language L = &#123;a^n b^n | n ≥ 0&#125;</option>
              <option value="nested_tags">Nested Rehabilitation Session Tags</option>
            </select>
            <input
              type="text"
              className="mono"
              value={pdaInput}
              onChange={(e) => setPdaInput(e.target.value)}
            />
            <button
              className="btn btn-primary"
              onClick={() => api.runPda(pdaInput, pdaMode).then(setPdaResult)}
            >
              Validate Stack
            </button>
          </div>

          <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
            {(pdaMode === 'ab'
              ? ['aaabbb', 'aabb', 'aabbb']
              : [
                  'Session ExerciseGroup Exercise1 RestGroup RestActivity EndRestGroup EndExerciseGroup SessionCompleted',
                  'Session ExerciseGroup EndRestGroup SessionCompleted',
                ]
            ).map((ex) => (
              <button
                key={ex}
                className="chip mono"
                onClick={() => {
                  setPdaInput(ex)
                  api.runPda(ex, pdaMode).then(setPdaResult)
                }}
              >
                {ex}
              </button>
            ))}
          </div>

          {pdaResult && (
            <div className="grid-2" style={{ marginTop: '1rem' }}>
              <div>
                <div className={`result-box ${pdaResult.accepted ? 'accepted' : 'rejected'}`}>
                  <strong>{pdaResult.accepted ? 'Accepted' : 'Rejected'}</strong> — {pdaResult.explanation}
                </div>
                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        <th>Step</th>
                        <th>Symbol</th>
                        <th>Stack</th>
                        <th>Action</th>
                      </tr>
                    </thead>
                    <tbody>
                      {pdaResult.trace.map((t) => (
                        <tr key={t.step}>
                          <td>{t.step}</td>
                          <td className="mono">{t.symbol}</td>
                          <td className="mono">[{t.stack.join(', ')}]</td>
                          <td>{t.action}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
              <div>
                <h3>Final Stack State</h3>
                <div className="stack-box">
                  {pdaResult.final_stack.map((item, idx) => (
                    <div key={idx} className="stack-item">
                      {item}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
