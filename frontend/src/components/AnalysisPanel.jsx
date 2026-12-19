import React, { useEffect, useState } from 'react'
import { api } from '../api'

export default function AnalysisPanel() {
  const [decidability, setDecidability] = useState(null)
  const [includeAccepting, setIncludeAccepting] = useState(true)
  const [benchmark, setBenchmark] = useState(null)
  const [loadingBench, setLoadingBench] = useState(false)

  const loadDecidability = async (inc = includeAccepting) => {
    const data = await api.getDecidability(inc)
    setDecidability(data)
  }

  const runBench = async () => {
    setLoadingBench(true)
    try {
      const data = await api.runComplexity([4, 8, 12, 16, 20, 24])
      setBenchmark(data)
    } finally {
      setLoadingBench(false)
    }
  }

  useEffect(() => {
    loadDecidability(true)
    runBench()
  }, [])

  return (
    <div>
      <div className="card">
        <h2>Decidability Explorer</h2>
        <p className="muted">
          Demonstrates which computational questions in CerebraPath can be decided algorithmically vs. undecidable problems.
        </p>

        {decidability && (
          <>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Problem</th>
                    <th>Classification</th>
                    <th>Complexity</th>
                    <th>Explanation</th>
                  </tr>
                </thead>
                <tbody>
                  {decidability.problems.map((p) => (
                    <tr key={p.id}>
                      <td><strong>{p.problem}</strong></td>
                      <td>
                        <span className={`badge ${p.classification === 'Decidable' ? 'badge-success' : 'badge-danger'}`}>
                          {p.classification}
                        </span>
                      </td>
                      <td className="mono">{p.complexity}</td>
                      <td className="muted">{p.explanation}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="result-box" style={{ marginTop: '1rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
                <strong>Live E_DFA (DFA Emptiness) Check via BFS</strong>
                <label style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.85rem' }}>
                  <input
                    type="checkbox"
                    checked={includeAccepting}
                    onChange={(e) => {
                      setIncludeAccepting(e.target.checked)
                      loadDecidability(e.target.checked)
                    }}
                  />
                  Include accepting state q5 in F
                </label>
              </div>
              <p className="muted" style={{ marginBottom: 0 }}>
                {decidability.live_emptiness_check.explanation} (Visited: <code className="mono">{decidability.live_emptiness_check.visited_states.join(', ')}</code>)
              </p>
            </div>
          </>
        )}
      </div>

      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
          <div>
            <h2>Computational Complexity Analyzer</h2>
            <p className="muted" style={{ margin: 0 }}>
              Empirical execution time (ms) across input lengths n compared against theoretical Big-O bounds.
            </p>
          </div>
          <button className="btn btn-primary" onClick={runBench} disabled={loadingBench}>
            {loadingBench ? 'Benchmarking...' : 'Re-run Benchmark'}
          </button>
        </div>

        {benchmark && (
          <div className="grid-2" style={{ marginTop: '1rem' }}>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>n</th>
                    <th>DFA (ms)</th>
                    <th>NFA (ms)</th>
                    <th>PDA (ms)</th>
                    <th>CFG CYK (ms)</th>
                    <th>Regex (ms)</th>
                  </tr>
                </thead>
                <tbody>
                  {benchmark.benchmarks.map((b) => (
                    <tr key={b.n}>
                      <td className="mono"><strong>{b.n}</strong></td>
                      <td className="mono">{b.dfa_ms}</td>
                      <td className="mono">{b.nfa_ms}</td>
                      <td className="mono">{b.pda_ms}</td>
                      <td className="mono">{b.cfg_cyk_ms}</td>
                      <td className="mono">{b.regex_ms}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Algorithm</th>
                    <th>Time Complexity</th>
                    <th>Space</th>
                  </tr>
                </thead>
                <tbody>
                  {benchmark.theoretical_complexities.map((t) => (
                    <tr key={t.algorithm}>
                      <td>{t.algorithm}</td>
                      <td className="mono">{t.time}</td>
                      <td className="mono">{t.space}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
