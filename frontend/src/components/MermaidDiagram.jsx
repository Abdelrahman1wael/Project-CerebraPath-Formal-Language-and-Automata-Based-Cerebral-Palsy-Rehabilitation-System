import React, { useEffect, useId, useRef } from 'react'
import mermaid from 'mermaid'

mermaid.initialize({
  startOnLoad: false,
  theme: 'default',
  securityLevel: 'loose',
})

export default function MermaidDiagram({ chart }) {
  const containerRef = useRef(null)
  const rawId = useId()
  const safeId = `mermaid_${rawId.replace(/:/g, '_')}`

  useEffect(() => {
    let active = true
    if (!chart || !containerRef.current) return
    mermaid
      .render(safeId, chart)
      .then(({ svg }) => {
        if (active && containerRef.current) {
          containerRef.current.innerHTML = svg
        }
      })
      .catch(() => {
        if (active && containerRef.current) {
          containerRef.current.innerText = chart
        }
      })
    return () => {
      active = false
    }
  }, [chart, safeId])

  if (!chart) return null
  return <div ref={containerRef} className="mermaid-box" />
}
