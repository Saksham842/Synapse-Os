'use client';

import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { History, X, RefreshCw, ChevronRight, Play, Database, FileText, CheckCircle2 } from 'lucide-react';

interface RoundEntry {
  id: number;
  round_id: string;
  timestamp: string;
  department: string;
  bid_V: number;
  bid_W: number;
  bid_D: number;
  f_i_granted: number;
  mode: string;
  tokens_actual: number;
  W_i_actual: number;
  reputation_before: number;
  reputation_after: number;
}

interface WorkerOutputEntry {
  id: number;
  round_id: string;
  department: string;
  worker_name: string;
  output_text: string;
  tokens: number;
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const DEPT_COLORS: Record<string, string> = {
  Sales: '#7C93FF',
  Marketing: '#F2A65A',
  Operations: '#38EF7D',
  Intelligence: '#B088FF',
  Customer: '#00F0FF',
  'Back Office': '#FF6584',
  Deals: '#FFD166',
};

export default function RunHistoryPanel() {
  const [rounds, setRounds] = useState<RoundEntry[]>([]);
  const [loading, setLoading] = useState(false);
  const [runningCoalition, setRunningCoalition] = useState(false);
  const [sortOrder, setSortOrder] = useState<'desc' | 'asc'>('desc');
  const [selectedRow, setSelectedRow] = useState<RoundEntry | null>(null);
  const [workerOutputs, setWorkerOutputs] = useState<WorkerOutputEntry[]>([]);
  const [loadingWorkers, setLoadingWorkers] = useState(false);

  const fetchHistory = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/history/recent?n=10`);
      if (res.ok) {
        const data = await res.json();
        setRounds(data.rounds || []);
      }
    } catch (e) {
      console.error('Failed to fetch run history:', e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const handleRunCoalition = async () => {
    setRunningCoalition(true);
    try {
      const res = await fetch(`${API_BASE}/coalition/run`, {
        method: 'POST',
      });
      if (res.ok) {
        await fetchHistory();
      }
    } catch (e) {
      console.error('Failed to trigger coalition run:', e);
    } finally {
      setRunningCoalition(false);
    }
  };

  const handleRowClick = async (row: RoundEntry) => {
    setSelectedRow(row);
    setLoadingWorkers(true);
    try {
      const res = await fetch(`${API_BASE}/history/workers?round_id=${row.round_id}&department=${encodeURIComponent(row.department)}`);
      if (res.ok) {
        const data = await res.json();
        setWorkerOutputs(data.worker_outputs || []);
      }
    } catch (e) {
      console.error('Failed to fetch worker outputs:', e);
    } finally {
      setLoadingWorkers(false);
    }
  };

  // Sort rows
  const sortedRounds = [...rounds].sort((a, b) => {
    const tA = new Date(a.timestamp).getTime();
    const tB = new Date(b.timestamp).getTime();
    return sortOrder === 'desc' ? tB - tA : tA - tB;
  });

  return (
    <div
      style={{
        background: 'rgba(27, 33, 84, 0.9)',
        border: '1px solid rgba(124, 147, 255, 0.28)',
        borderRadius: 14,
        padding: '18px 20px',
        backdropFilter: 'blur(16px)',
        boxShadow: '0 8px 32px rgba(16, 20, 43, 0.5)',
        marginBottom: 20,
        position: 'relative',
      }}
    >
      {/* Panel Header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 14, flexWrap: 'wrap', gap: 10 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <span
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              justifyContent: 'center',
              width: 24,
              height: 24,
              borderRadius: '50%',
              background: 'rgba(124, 147, 255, 0.2)',
              color: '#7C93FF',
            }}
          >
            <History size={14} />
          </span>
          <span style={{ fontSize: 13, fontWeight: 700, color: '#F5F6FA', letterSpacing: '0.04em' }}>
            COALITION RUN HISTORY (PERSISTED IN SQLite)
          </span>
          <span
            style={{
              fontSize: 9,
              fontFamily: 'monospace',
              padding: '2px 8px',
              borderRadius: 999,
              background: 'rgba(124, 147, 255, 0.15)',
              color: '#7C93FF',
              border: '1px solid rgba(124, 147, 255, 0.35)',
              fontWeight: 700,
            }}
          >
            {rounds.length} ENTRIES
          </span>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <button
            onClick={() => setSortOrder(sortOrder === 'desc' ? 'asc' : 'desc')}
            style={{
              padding: '4px 8px',
              fontSize: 10,
              fontFamily: 'monospace',
              borderRadius: 6,
              background: 'rgba(16, 20, 43, 0.6)',
              border: '1px solid rgba(124, 147, 255, 0.25)',
              color: '#CAD4FF',
              cursor: 'pointer',
            }}
          >
            Sort: {sortOrder === 'desc' ? 'Newest First' : 'Oldest First'}
          </button>

          <button
            onClick={fetchHistory}
            disabled={loading}
            style={{
              padding: '4px 8px',
              fontSize: 10,
              fontFamily: 'monospace',
              borderRadius: 6,
              background: 'rgba(16, 20, 43, 0.6)',
              border: '1px solid rgba(124, 147, 255, 0.25)',
              color: '#CAD4FF',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: 4,
            }}
          >
            <RefreshCw size={10} className={loading ? 'animate-spin' : ''} />
            Refresh
          </button>

          <button
            onClick={handleRunCoalition}
            disabled={runningCoalition}
            style={{
              padding: '5px 12px',
              fontSize: 10,
              fontFamily: 'monospace',
              fontWeight: 700,
              borderRadius: 6,
              background: runningCoalition ? 'rgba(56, 239, 125, 0.3)' : 'rgba(56, 239, 125, 0.18)',
              border: '1px solid rgba(56, 239, 125, 0.45)',
              color: '#38EF7D',
              cursor: runningCoalition ? 'not-allowed' : 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: 4,
              transition: 'all 0.15s ease',
            }}
          >
            <Play size={10} className={runningCoalition ? 'animate-spin' : ''} />
            {runningCoalition ? 'Solving 7-Queen Nash...' : 'Run Coalition Round'}
          </button>
        </div>
      </div>

      {/* Compact History Table */}
      <div style={{ overflowX: 'auto' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 11, fontFamily: 'monospace' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid rgba(124, 147, 255, 0.2)', color: '#9AA2C9', textAlign: 'left' }}>
              <th style={{ padding: '6px 8px', fontWeight: 600 }}>TIMESTAMP</th>
              <th style={{ padding: '6px 8px', fontWeight: 600 }}>ROUND ID</th>
              <th style={{ padding: '6px 8px', fontWeight: 600 }}>DEPARTMENT</th>
              <th style={{ padding: '6px 8px', fontWeight: 600 }}>f_i GRANTED</th>
              <th style={{ padding: '6px 8px', fontWeight: 600 }}>MODE</th>
              <th style={{ padding: '6px 8px', fontWeight: 600 }}>TOKENS</th>
              <th style={{ padding: '6px 8px', fontWeight: 600 }}>REPUTATION</th>
              <th style={{ padding: '6px 8px', fontWeight: 600, textAlign: 'right' }}>ACTION</th>
            </tr>
          </thead>
          <tbody>
            {sortedRounds.length === 0 ? (
              <tr>
                <td colSpan={8} style={{ padding: '24px 8px', textAlign: 'center', color: '#9AA2C9' }}>
                  No historical coalition rounds recorded yet. Click "Run Coalition Round" to execute a live 7-Queen Nash solve.
                </td>
              </tr>
            ) : (
              sortedRounds.map((row) => {
                const deptColor = DEPT_COLORS[row.department] || '#7C93FF';
                const timeStr = new Date(row.timestamp).toLocaleTimeString();
                const isSelected = selectedRow?.id === row.id;

                return (
                  <tr
                    key={row.id}
                    onClick={() => handleRowClick(row)}
                    style={{
                      borderBottom: '1px solid rgba(124, 147, 255, 0.1)',
                      cursor: 'pointer',
                      background: isSelected ? 'rgba(124, 147, 255, 0.15)' : 'transparent',
                      transition: 'background 0.15s ease',
                    }}
                    onMouseEnter={(e) => {
                      if (!isSelected) e.currentTarget.style.background = 'rgba(124, 147, 255, 0.08)';
                    }}
                    onMouseLeave={(e) => {
                      if (!isSelected) e.currentTarget.style.background = 'transparent';
                    }}
                  >
                    <td style={{ padding: '8px 8px', color: '#CAD4FF' }}>{timeStr}</td>
                    <td style={{ padding: '8px 8px', color: '#9AA2C9' }}>{row.round_id}</td>
                    <td style={{ padding: '8px 8px', fontWeight: 700, color: deptColor }}>
                      <span style={{ display: 'inline-block', width: 6, height: 6, borderRadius: '50%', background: deptColor, marginRight: 6 }} />
                      {row.department}
                    </td>
                    <td style={{ padding: '8px 8px', color: '#F5F6FA', fontWeight: 700 }}>
                      {row.f_i_granted.toFixed(2)} <span style={{ fontSize: 9, color: '#9AA2C9' }}>k-cyc/s</span>
                    </td>
                    <td style={{ padding: '8px 8px' }}>
                      <span
                        style={{
                          fontSize: 9,
                          fontWeight: 700,
                          padding: '2px 6px',
                          borderRadius: 999,
                          background: row.mode === 'live' ? 'rgba(16, 185, 129, 0.18)' : 'rgba(242, 166, 90, 0.18)',
                          color: row.mode === 'live' ? '#10B981' : '#F2A65A',
                          border: row.mode === 'live' ? '1px solid rgba(16, 185, 129, 0.35)' : '1px solid rgba(242, 166, 90, 0.35)',
                        }}
                      >
                        {row.mode.toUpperCase()}
                      </span>
                    </td>
                    <td style={{ padding: '8px 8px', color: '#CAD4FF' }}>{row.tokens_actual.toLocaleString()}</td>
                    <td style={{ padding: '8px 8px', color: '#10B981' }}>{row.reputation_after.toFixed(3)}</td>
                    <td style={{ padding: '8px 8px', textAlign: 'right' }}>
                      <span style={{ display: 'inline-flex', alignItems: 'center', gap: 2, color: '#7C93FF', fontSize: 10 }}>
                        Drilldown <ChevronRight size={10} />
                      </span>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>

      {/* WORKER OUTPUT DRILLDOWN DRAWER (Framer Motion Drawer) */}
      <AnimatePresence>
        {selectedRow && (
          <>
            {/* Backdrop */}
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setSelectedRow(null)}
              style={{
                position: 'fixed',
                inset: 0,
                background: 'rgba(16, 20, 43, 0.65)',
                backdropFilter: 'blur(4px)',
                zIndex: 90,
              }}
            />

            {/* Drawer */}
            <motion.div
              initial={{ x: '100%' }}
              animate={{ x: 0 }}
              exit={{ x: '100%' }}
              transition={{ type: 'spring', damping: 26, stiffness: 260 }}
              style={{
                position: 'fixed',
                top: 0,
                right: 0,
                bottom: 0,
                width: '100%',
                maxWidth: 480,
                background: '#141840',
                borderLeft: '1px solid rgba(124, 147, 255, 0.3)',
                padding: '24px 22px',
                zIndex: 100,
                overflowY: 'auto',
                boxShadow: '-8px 0 40px rgba(16, 20, 43, 0.8)',
                display: 'flex',
                flexDirection: 'column',
              }}
            >
              {/* Drawer Header */}
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 16 }}>
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                    <span style={{ width: 8, height: 8, borderRadius: '50%', background: DEPT_COLORS[selectedRow.department] || '#7C93FF' }} />
                    <span style={{ fontSize: 16, fontWeight: 800, color: '#fff' }}>{selectedRow.department} Queen</span>
                    <span
                      style={{
                        fontSize: 9,
                        fontFamily: 'monospace',
                        padding: '1px 6px',
                        borderRadius: 999,
                        background: 'rgba(124, 147, 255, 0.18)',
                        color: '#7C93FF',
                        border: '1px solid rgba(124, 147, 255, 0.35)',
                      }}
                    >
                      3 WORKERS
                    </span>
                  </div>
                  <div style={{ fontSize: 10, fontFamily: 'monospace', color: '#9AA2C9', marginTop: 3 }}>
                    Round: {selectedRow.round_id} • f_i: {selectedRow.f_i_granted.toFixed(2)} k-cyc/s • {new Date(selectedRow.timestamp).toLocaleTimeString()}
                  </div>
                </div>

                <button
                  onClick={() => setSelectedRow(null)}
                  style={{
                    background: 'rgba(255, 255, 255, 0.08)',
                    border: 'none',
                    borderRadius: 6,
                    padding: 6,
                    color: '#9AA2C9',
                    cursor: 'pointer',
                  }}
                >
                  <X size={16} />
                </button>
              </div>

              {/* Drawer Content */}
              {loadingWorkers ? (
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: 200, color: '#9AA2C9' }}>
                  <RefreshCw size={18} className="animate-spin" />
                  <span style={{ marginLeft: 8, fontFamily: 'monospace', fontSize: 12 }}>Loading worker outputs...</span>
                </div>
              ) : workerOutputs.length === 0 ? (
                <div style={{ padding: 20, textAlign: 'center', color: '#9AA2C9', fontFamily: 'monospace', fontSize: 12 }}>
                  No worker output records found for this round.
                </div>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
                  {workerOutputs.map((w, idx) => {
                    let formattedJson = w.output_text;
                    try {
                      const parsed = JSON.parse(w.output_text);
                      formattedJson = JSON.stringify(parsed, null, 2);
                    } catch {}

                    return (
                      <div
                        key={w.id || idx}
                        style={{
                          background: 'rgba(27, 33, 84, 0.85)',
                          border: '1px solid rgba(124, 147, 255, 0.22)',
                          borderRadius: 10,
                          padding: '12px 14px',
                        }}
                      >
                        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 }}>
                          <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                            <FileText size={12} color="#7C93FF" />
                            <span style={{ fontSize: 12, fontWeight: 700, color: '#F5F6FA' }}>
                              Worker 0{idx + 1}: {w.worker_name}
                            </span>
                          </div>
                          <span
                            style={{
                              fontSize: 9,
                              fontFamily: 'monospace',
                              color: '#CAD4FF',
                              background: 'rgba(124, 147, 255, 0.1)',
                              padding: '2px 6px',
                              borderRadius: 4,
                            }}
                          >
                            {w.tokens} tokens
                          </span>
                        </div>

                        <pre
                          style={{
                            background: '#0B0D1F',
                            border: '1px solid rgba(124, 147, 255, 0.15)',
                            borderRadius: 6,
                            padding: '10px 12px',
                            fontSize: 10,
                            fontFamily: 'monospace',
                            color: '#CAD4FF',
                            overflowX: 'auto',
                            maxHeight: 220,
                            margin: 0,
                            whiteSpace: 'pre-wrap',
                            wordBreak: 'break-word',
                          }}
                        >
                          {formattedJson}
                        </pre>
                      </div>
                    );
                  })}
                </div>
              )}
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </div>
  );
}
