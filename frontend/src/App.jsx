import React, { useState } from 'react'
import { Activity, Cpu, GitBranch, BookOpen, BarChart3, Users } from 'lucide-react'
import LabOverview from './components/LabOverview'
import AutomataPanel from './components/AutomataPanel'
import GrammarPanel from './components/GrammarPanel'
import TuringMachinePanel from './components/TuringMachinePanel'
import AnalysisPanel from './components/AnalysisPanel'
import PatientsPanel from './components/PatientsPanel'

const TABS = [
  { id: 'lab', label: 'Laboratory', icon: Activity },
  { id: 'automata', label: 'Automata (FA/DFA/NFA)', icon: GitBranch },
  { id: 'grammar', label: 'Grammar (Regex/CFG/PDA)', icon: BookOpen },
  { id: 'tm', label: 'Turing Machine', icon: Cpu },
  { id: 'analysis', label: 'Decidability & Complexity', icon: BarChart3 },
  { id: 'patients', label: 'Patients & Sessions', icon: Users },
]

export default function App() {
  const [activeTab, setActiveTab] = useState('lab')

  return (
    <div className="app-shell">
      <header className="top-header">
        <div className="header-inner">
          <div>
            <h1 className="brand-title">CerebraPath</h1>
            <p className="brand-subtitle">Theory of Computation Laboratory</p>
          </div>
          <div className="disclaimer-pill">
            Educational Computational Model — Not a Medical Diagnostic or Treatment System
          </div>
        </div>
      </header>

      <nav className="nav-bar">
        <div className="nav-inner">
          {TABS.map((tab) => {
            const Icon = tab.icon
            return (
              <button
                key={tab.id}
                className={`nav-tab ${activeTab === tab.id ? 'active' : ''}`}
                onClick={() => setActiveTab(tab.id)}
              >
                <Icon size={16} />
                {tab.label}
              </button>
            )
          })}
        </div>
      </nav>

      <main className="main-content">
        {activeTab === 'lab' && <LabOverview />}
        {activeTab === 'automata' && <AutomataPanel />}
        {activeTab === 'grammar' && <GrammarPanel />}
        {activeTab === 'tm' && <TuringMachinePanel />}
        {activeTab === 'analysis' && <AnalysisPanel />}
        {activeTab === 'patients' && <PatientsPanel />}
      </main>
    </div>
  )
}
