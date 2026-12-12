'use client';

import React, { useState } from 'react';
import { ShieldCheck, Cpu, Database, Network, ArrowRight, CheckCircle2, History } from 'lucide-react';

export default function BeforeAfterWidget() {
  const [activeView, setActiveView] = useState<'after' | 'compare'>('compare');

  return (
    <div
      style={{
        background: 'rgba(27, 33, 84, 0.85)',
        border: '1px solid rgba(124, 147, 255, 0.28)',
        borderRadius: 14,
        padding: '16px 20px',
        backdropFilter: 'blur(16px)',
        boxShadow: '0 8px 32px rgba(16, 20, 43, 0.45)',
        marginBottom: 20,
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 14 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <span
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              justifyContent: 'center',
              width: 22,
              height: 22,
              borderRadius: '50%',
              background: 'rgba(124, 147, 255, 0.2)',
              color: '#7C93FF',
            }}
          >
            <ShieldCheck size={14} />
          </span>
          <span style={{ fontSize: 13, fontWeight: 700, color: '#F5F6FA', letterSpacing: '0.04em' }}>
            ARCHITECTURE EXPANSION: 7-QUEEN COALITION
          </span>
          <span
            style={{
              fontSize: 9,
              fontFamily: 'monospace',
              padding: '2px 8px',
              borderRadius: 999,
              background: 'rgba(16, 185, 129, 0.15)',
              color: '#10B981',
              border: '1px solid rgba(16, 185, 129, 0.35)',
              fontWeight: 700,
            }}
          >
            PHASE 2 COMPLETE
          </span>
        </div>

        <div style={{ display: 'flex', gap: 4, background: 'rgba(16, 20, 43, 0.6)', padding: 3, borderRadius: 8 }}>
          <button
            onClick={() => setActiveView('compare')}
            style={{
              padding: '3px 10px',
              fontSize: 10,
              fontFamily: 'monospace',
              fontWeight: 600,
              borderRadius: 6,
              border: 'none',
              cursor: 'pointer',
              background: activeView === 'compare' ? '#7C93FF' : 'transparent',
              color: activeView === 'compare' ? '#10142B' : '#9AA2C9',
              transition: 'all 0.15s ease',
            }}
          >
            Before vs After
          </button>
          <button
            onClick={() => setActiveView('after')}
            style={{
              padding: '3px 10px',
              fontSize: 10,
              fontFamily: 'monospace',
              fontWeight: 600,
              borderRadius: 6,
              border: 'none',
              cursor: 'pointer',
              background: activeView === 'after' ? '#7C93FF' : 'transparent',
              color: activeView === 'after' ? '#10142B' : '#9AA2C9',
              transition: 'all 0.15s ease',
            }}
          >
            Active Fleet Spec
          </button>
        </div>
      </div>

      {activeView === 'compare' ? (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: 12 }}>
          {/* BEFORE CARD */}
          <div
            style={{
              background: 'rgba(16, 20, 43, 0.55)',
              border: '1px solid rgba(242, 166, 90, 0.25)',
              borderRadius: 10,
              padding: '12px 14px',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 10 }}>
              <span style={{ fontSize: 11, fontWeight: 700, color: '#F2A65A', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
                Previous State (Phase 1 Baseline)
              </span>
              <span style={{ fontSize: 9, fontFamily: 'monospace', color: '#9AA2C9' }}>2 Real / 5 Simulated</span>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8, fontSize: 11, color: '#CAD4FF' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <span style={{ color: '#F2A65A', width: 14 }}>•</span>
                <span><strong>2 Real Queens:</strong> Sales & Marketing (5 mock distributions)</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <span style={{ color: '#F2A65A', width: 14 }}>•</span>
                <span><strong>4 Workers:</strong> Scrapers & drafters only</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <span style={{ color: '#F2A65A', width: 14 }}>•</span>
                <span><strong>Centralized Communication:</strong> Queens talk only to allocator</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <span style={{ color: '#F2A65A', width: 14 }}>•</span>
                <span><strong>Telemetry:</strong> In-memory simulator deque (no persistence)</span>
              </div>
            </div>
          </div>

          {/* AFTER CARD */}
          <div
            style={{
              background: 'rgba(16, 20, 43, 0.75)',
              border: '1px solid rgba(56, 239, 125, 0.35)',
              borderRadius: 10,
              padding: '12px 14px',
              boxShadow: '0 0 16px rgba(56, 239, 125, 0.08)',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 10 }}>
              <span style={{ fontSize: 11, fontWeight: 700, color: '#38EF7D', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
                Current State (Phase 2 Swarm)
              </span>
              <span style={{ fontSize: 9, fontFamily: 'monospace', color: '#38EF7D' }}>All 7 Real Queens</span>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8, fontSize: 11, color: '#F5F6FA' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <CheckCircle2 size={13} color="#38EF7D" />
                <span><strong>7 Real Queens:</strong> Sales, Mktg, Ops, Intel, Cust, BackOff, Deals</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <CheckCircle2 size={13} color="#38EF7D" />
                <span><strong>21 Real Workers:</strong> 3 specialized LLM agents per department</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <CheckCircle2 size={13} color="#38EF7D" />
                <span><strong>Direct Federation:</strong> HMAC-SHA256 signing + replay + anomaly checks</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <CheckCircle2 size={13} color="#38EF7D" />
                <span><strong>SQLite Data Layer:</strong> Persisted rounds & worker outputs in <code style={{ color: '#7C93FF' }}>history.db</code></span>
              </div>
            </div>
          </div>
        </div>
      ) : (
        /* COMPACT STAT TILES */
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 10 }}>
          <div style={{ background: 'rgba(16, 20, 43, 0.6)', padding: '10px 12px', borderRadius: 8, border: '1px solid rgba(124, 147, 255, 0.2)' }}>
            <div style={{ fontSize: 9, fontFamily: 'monospace', color: '#9AA2C9', textTransform: 'uppercase' }}>Department Queens</div>
            <div style={{ fontSize: 18, fontWeight: 800, color: '#7C93FF', marginTop: 2 }}>7 / 7 Real</div>
            <div style={{ fontSize: 9, color: '#10B981', marginTop: 2 }}>+250% expansion</div>
          </div>
          <div style={{ background: 'rgba(16, 20, 43, 0.6)', padding: '10px 12px', borderRadius: 8, border: '1px solid rgba(124, 147, 255, 0.2)' }}>
            <div style={{ fontSize: 9, fontFamily: 'monospace', color: '#9AA2C9', textTransform: 'uppercase' }}>Active Worker Fleet</div>
            <div style={{ fontSize: 18, fontWeight: 800, color: '#38EF7D', marginTop: 2 }}>21 Agents</div>
            <div style={{ fontSize: 9, color: '#CAD4FF', marginTop: 2 }}>3 per department</div>
          </div>
          <div style={{ background: 'rgba(16, 20, 43, 0.6)', padding: '10px 12px', borderRadius: 8, border: '1px solid rgba(124, 147, 255, 0.2)' }}>
            <div style={{ fontSize: 9, fontFamily: 'monospace', color: '#9AA2C9', textTransform: 'uppercase' }}>Direct Federation</div>
            <div style={{ fontSize: 18, fontWeight: 800, color: '#F2A65A', marginTop: 2 }}>HMAC-SHA256</div>
            <div style={{ fontSize: 9, color: '#CAD4FF', marginTop: 2 }}>Replay + Anomaly</div>
          </div>
          <div style={{ background: 'rgba(16, 20, 43, 0.6)', padding: '10px 12px', borderRadius: 8, border: '1px solid rgba(124, 147, 255, 0.2)' }}>
            <div style={{ fontSize: 9, fontFamily: 'monospace', color: '#9AA2C9', textTransform: 'uppercase' }}>Persistence Layer</div>
            <div style={{ fontSize: 18, fontWeight: 800, color: '#B088FF', marginTop: 2 }}>SQLite DB</div>
            <div style={{ fontSize: 9, color: '#CAD4FF', marginTop: 2 }}>Rounds & outputs</div>
          </div>
        </div>
      )}
    </div>
  );
}
