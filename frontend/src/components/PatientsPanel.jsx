import React, { useEffect, useState } from 'react'
import { api } from '../api'

export default function PatientsPanel() {
  const [patients, setPatients] = useState([])
  const [sessions, setSessions] = useState([])
  const [validations, setValidations] = useState([])
  const [code, setCode] = useState('CP-1004')
  const [name, setName] = useState('')
  const [dob, setDob] = useState('2017-05-15')
  const [notes, setNotes] = useState('')
  const [error, setError] = useState('')

  const loadAll = async () => {
    const [p, s, v] = await Promise.all([
      api.listPatients(),
      api.listSessions(),
      api.listValidations(),
    ])
    setPatients(p)
    setSessions(s)
    setValidations(v)
  }

  useEffect(() => {
    loadAll()
  }, [])

  const handleAddPatient = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await api.createPatient({ patient_code: code, name, date_of_birth: dob, notes })
      setName('')
      setNotes('')
      await loadAll()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div>
      <div className="grid-2">
        <div className="card">
          <h2>Patient Profiles (Educational Records)</h2>
          <form onSubmit={handleAddPatient} className="input-row">
            <input
              type="text"
              placeholder="CP-1004"
              value={code}
              onChange={(e) => setCode(e.target.value)}
              required
              style={{ maxWidth: 120 }}
            />
            <input
              type="text"
              placeholder="Patient Name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
            />
            <input
              type="date"
              value={dob}
              onChange={(e) => setDob(e.target.value)}
              required
            />
            <button type="submit" className="btn btn-primary">Add Patient</button>
          </form>
          {error && <div className="result-box rejected">{error}</div>}
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Code</th>
                  <th>Name</th>
                  <th>DOB</th>
                  <th>Notes</th>
                </tr>
              </thead>
              <tbody>
                {patients.map((p) => (
                  <tr key={p.patient_id}>
                    <td className="mono">{p.patient_code}</td>
                    <td><strong>{p.name}</strong></td>
                    <td className="mono">{p.date_of_birth}</td>
                    <td className="muted">{p.notes}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="card">
          <h2>Therapy Sessions</h2>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Code</th>
                  <th>Patient</th>
                  <th>Therapist</th>
                  <th>Sequence</th>
                  <th>Approved</th>
                </tr>
              </thead>
              <tbody>
                {sessions.map((s) => (
                  <tr key={s.session_id}>
                    <td className="mono">{s.session_code}</td>
                    <td>{s.patient_name}</td>
                    <td>{s.therapist_name}</td>
                    <td className="mono">{s.activity_sequence}</td>
                    <td>
                      <span className={`badge ${s.therapist_approved ? 'badge-success' : 'badge-warning'}`}>
                        {s.therapist_approved ? 'Approved' : 'Pending'}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div className="card">
        <h2>Recent Formal Validation Logs</h2>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Engine</th>
                <th>Input</th>
                <th>Result</th>
                <th>Explanation</th>
              </tr>
            </thead>
            <tbody>
              {validations.map((v) => (
                <tr key={v.result_id}>
                  <td><span className="badge badge-info">{v.engine_type}</span></td>
                  <td className="mono">{v.input_sequence}</td>
                  <td>
                    <span className={`badge ${v.accepted ? 'badge-success' : 'badge-danger'}`}>
                      {v.accepted ? 'Accepted' : 'Rejected'}
                    </span>
                  </td>
                  <td className="muted">{v.explanation}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
