import React, { useEffect, useState } from 'react'
import { CheckCircle2, XCircle, Play } from 'lucide-react'
import { api } from '../api'
import MermaidDiagram from './MermaidDiagram'

export default function LabOverview() {
  const [sequence, setSequence] = useState('R -> A -> E -> P -> E -> F')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const evaluate = async (seq = sequence) => {
    setLoading(true)
    setError('')
    try {
      const data = await api.evaluateLab(seq)
      setResult(data)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    evaluate('R -> A -> E -> P -> E -> F')
  }, [])

  return (
    <div>
      <div className="grid-4">
        <div className="card" style={{ marginBottom: 0 }}>
          <span className="badge badge-info">DFA / NFA</span>
          <h3 style={{ marginTop: '0.5rem' }}>Session Validation</h3>
          <p className="muted" style={{ margin: 0 }}>
            Deterministic & nondeterministic state transitions over rehabilitation events.
          </p>
        </div>
        <div className="card" style={{ marginBottom: 0 }}>
          <span className="badge badge-info">Regular Expressions</span>
          <h3 style={{ marginTop: '0.5rem' }}>Sequence Matching</h3>
          <p className="muted" style={{ margin: 0 }}>
            Pattern verification via <code className="mono">^R(A|B)((E|C)+P?)*F$</code>.
          </p>
        </div>
        <div className="card" style={{ marginBottom: 0 }}>
          <span className="badge badge-info">CFG / PDA</span>
          <h3 style={{ marginTop: '0.5rem' }}>Grammar & Stack</h3>
          <p className="muted" style={{ margin: 0 }}>
            Program generation, parse trees, and nested activity stack validation.
          </p>
        </div>
        <div className="card" style={{ marginBottom: 0 }}>
          <span className="badge badge-info">Turing Machine</span>
          <h3 style={{ marginTop: '0.5rem' }}>Computational Sim</h3>
          <p className="muted" style={{ margin: 0 }}>
            Tape, read/write head, transition table, and Universal TM mode.
          </p>
        </div>
      </div>

      <div className="card">
        <h2>Laboratory Workflow Evaluator</h2>
        <p className="muted">
          Test a rehabilitation event sequence simultaneously across the Lab DFA, Regular Expression engine, and Turing Machine simulator.
        </p>

        <div className="input-row">
          <input
            type="text"
            className="mono"
            value={sequence}
            onChange={(e) => setSequence(e.target.value)}
            placeholder="e.g. R -> A -> E -> P -> E -> F"
          />
          <button className="btn btn-primary" onClick={() => evaluate()} disabled={loading}>
            <Play size={16} /> {loading ? 'Evaluating...' : 'Evaluate Workflow'}
          </button>
        </div>

        <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
          {[
            'R -> A -> E -> P -> E -> F',
            'R -> B -> C -> E -> F',
            'R -> E -> E -> F',
            'R -> A -> E -> P',
          ].map((preset) => (
            <button
              key={preset}
              className="chip mono"
              onClick={() => {
                setSequence(preset)
                evaluate(preset)
              }}
            >
              {preset}
            </button>
          ))}
        </div>

        {error && <div className="result-box rejected">{error}</div>}

        {result && (
          <div style={{ marginTop: '1rem' }}>
            <div className="grid-2">
              <div className={`result-box ${result.dfa.accepted ? 'accepted' : 'rejected'}`}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <strong>DFA Validation</strong>
                  <span className={`badge ${result.dfa.accepted ? 'badge-success' : 'badge-danger'}`}>
                    {result.dfa.accepted ? <CheckCircle2 size={14} /> : <XCircle size={14} />}
                    {result.dfa.accepted ? 'Accepted' : 'Rejected'}
                  </span>
                </div>
                <p className="muted" style={{ marginBottom: 0 }}>{result.dfa.explanation}</p>
              </div>

              <div className={`result-box ${result.regex.accepted ? 'accepted' : 'rejected'}`}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <strong>Regex Validation</strong>
                  <span className={`badge ${result.regex.accepted ? 'badge-success' : 'badge-danger'}`}>
                    {result.regex.accepted ? <CheckCircle2 size={14} /> : <XCircle size={14} />}
                    {result.regex.accepted ? 'Accepted' : 'Rejected'}
                  </span>
                </div>
                <p className="muted" style={{ marginBottom: 0 }}>{result.regex.explanation}</p>
              </div>
            </div>

            <div className={`result-box ${result.turing_machine.accepted ? 'accepted' : 'rejected'}`}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <strong>Turing Machine Simulation — Workflow: {result.workflow_status}</strong>
                <span className={`badge ${result.turing_machine.accepted ? 'badge-success' : 'badge-danger'}`}>
                  {result.turing_machine.accepted ? 'Halted & Accepted' : 'Rejected'} ({result.turing_machine.steps_taken} steps)
                </span>
              </div>
              <p className="muted" style={{ marginBottom: 0 }}>{result.turing_machine.explanation}</p>
            </div>

            <div style={{ marginTop: '1rem' }}>
              <h3>Lab DFA State Diagram</h3>
              <MermaidDiagram chart={result.dfa.mermaid} />
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
