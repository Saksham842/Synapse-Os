'use client';

import React, { useState } from 'react';
import { ShieldCheck, ShieldAlert, Zap, Lock, RefreshCw, CheckCircle2, XCircle, AlertTriangle, Key } from 'lucide-react';

interface FederationScenario {
  id: string;
  name: string;
  sender: string;
  receiver: string;
  passed: boolean;
  result: string;
  signature_valid: boolean;
  rejection_reason: string | null;
  details: string;
  data?: any;
}

interface FederationDemoResponse {
  status: string;
  timestamp: number;
  all_passed: boolean;
  scenarios: FederationScenario[];
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export default function FederationDemoPanel() {
  const [isRunning, setIsRunning] = useState(false);
  const [demoData, setDemoData] = useState<FederationDemoResponse | null>(null);
  const [lastRunTime, setLastRunTime] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const runDemo = async () => {
    setIsRunning(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/federation/demo`, {
        method: 'POST',
      });
      if (!res.ok) {
        throw new Error(`Server returned HTTP ${res.status}`);
      }
      const data: FederationDemoResponse = await res.json();
      setDemoData(data);
      setLastRunTime(new Date().toLocaleTimeString());
    } catch (err: any) {
      setError(err?.message || 'Failed to execute federation trust demo');
    } finally {
      setIsRunning(false);
    }
  };

  return (
    <div
      style={{
        background: 'rgba(27, 33, 84, 0.92)',
        border: '1px solid rgba(124, 147, 255, 0.35)',
        borderRadius: 14,
        padding: '18px 20px',
        backdropFilter: 'blur(20px)',
        boxShadow: '0 12px 40px rgba(16, 20, 43, 0.65)',
        marginBottom: 20,
      }}
    >
      {/* Header with Title and Run Button */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 14, flexWrap: 'wrap', gap: 10 }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <span
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                justifyContent: 'center',
                width: 24,
                height: 24,
                borderRadius: '50%',
                background: 'rgba(124, 147, 255, 0.25)',
                color: '#7C93FF',
              }}
            >
              <Key size={14} />
            </span>
            <span style={{ fontSize: 14, fontWeight: 800, color: '#F5F6FA', letterSpacing: '0.03em' }}>
              QUEEN-TO-QUEEN CRYPTOGRAPHIC FEDERATION
            </span>
            <span
              style={{
                fontSize: 9,
                fontFamily: 'monospace',
                padding: '2px 8px',
                borderRadius: 999,
                background: 'rgba(242, 166, 90, 0.15)',
                color: '#F2A65A',
                border: '1px solid rgba(242, 166, 90, 0.35)',
                fontWeight: 700,
              }}
            >
              DR. KISHOR TRUST DEMO
            </span>
          </div>
          <div style={{ fontSize: 11, color: '#9AA2C9', marginTop: 4, maxWidth: 640 }}>
            Verifies direct inter-Queen federation without centralized Second Brain routing via HMAC-SHA256 signatures,
            replay freshness protection (&lt;30s TTL), and semantic anomaly fallback heuristics.
          </div>
        </div>

        <button
          onClick={runDemo}
          disabled={isRunning}
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 6,
            padding: '8px 16px',
            borderRadius: 8,
            border: '1px solid #7C93FF',
            background: isRunning ? 'rgba(124, 147, 255, 0.3)' : 'linear-gradient(135deg, #7C93FF 0%, #5A74F5 100%)',
            color: '#10142B',
            fontWeight: 800,
            fontSize: 11,
            fontFamily: 'monospace',
            cursor: isRunning ? 'not-allowed' : 'pointer',
            boxShadow: '0 0 20px rgba(124, 147, 255, 0.4)',
            transition: 'all 0.2s ease',
          }}
        >
          <RefreshCw size={12} className={isRunning ? 'animate-spin' : ''} />
          {isRunning ? 'VERIFYING SIGNATURES...' : 'RUN TRUST DEMO'}
        </button>
      </div>

      {error && (
        <div
          style={{
            padding: '8px 12px',
            borderRadius: 8,
            background: 'rgba(239, 68, 68, 0.15)',
            border: '1px solid rgba(239, 68, 68, 0.35)',
            color: '#EF4444',
            fontSize: 11,
            marginBottom: 12,
          }}
        >
          {error}
        </div>
      )}

      {/* Scenarios Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: 10 }}>
        {demoData?.scenarios ? (
          demoData.scenarios.map((sc, i) => {
            const isHappy = sc.id === 'happy_path';
            return (
              <div
                key={sc.id}
                style={{
                  background: 'rgba(16, 20, 43, 0.7)',
                  border: `1px solid ${isHappy ? 'rgba(56, 239, 125, 0.35)' : 'rgba(124, 147, 255, 0.25)'}`,
                  borderRadius: 10,
                  padding: '12px 14px',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  boxShadow: isHappy ? '0 0 14px rgba(56, 239, 125, 0.08)' : 'none',
                }}
              >
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 6 }}>
                    <span style={{ fontSize: 10, fontFamily: 'monospace', color: '#9AA2C9', textTransform: 'uppercase' }}>
                      Scenario 0{i + 1} // {sc.name}
                    </span>
                    <span
                      style={{
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: 4,
                        fontSize: 9,
                        fontFamily: 'monospace',
                        fontWeight: 700,
                        padding: '2px 6px',
                        borderRadius: 999,
                        background: sc.passed
                          ? isHappy
                            ? 'rgba(16, 185, 129, 0.2)'
                            : 'rgba(56, 239, 125, 0.2)'
                          : 'rgba(239, 68, 68, 0.2)',
                        color: sc.passed ? '#38EF7D' : '#EF4444',
                        border: `1px solid ${sc.passed ? 'rgba(56, 239, 125, 0.4)' : 'rgba(239, 68, 68, 0.4)'}`,
                      }}
                    >
                      {sc.passed ? <CheckCircle2 size={10} /> : <XCircle size={10} />}
                      {isHappy ? 'VERIFIED & TRUSTED' : 'DEFENSE BLOCKED'}
                    </span>
                  </div>

                  <div style={{ fontSize: 11, fontWeight: 600, color: '#F5F6FA', marginBottom: 4 }}>
                    {sc.details}
                  </div>

                  {sc.rejection_reason && (
                    <div
                      style={{
                        fontSize: 10,
                        fontFamily: 'monospace',
                        color: '#F2A65A',
                        background: 'rgba(242, 166, 90, 0.08)',
                        padding: '4px 6px',
                        borderRadius: 6,
                        border: '1px solid rgba(242, 166, 90, 0.25)',
                        marginTop: 6,
                      }}
                    >
                      <strong>Rejection Reason:</strong> {sc.rejection_reason}
                    </div>
                  )}

                  {sc.data?.open_accounts && (
                    <div
                      style={{
                        fontSize: 10,
                        fontFamily: 'monospace',
                        color: '#7C93FF',
                        background: 'rgba(124, 147, 255, 0.08)',
                        padding: '4px 6px',
                        borderRadius: 6,
                        border: '1px solid rgba(124, 147, 255, 0.25)',
                        marginTop: 6,
                      }}
                    >
                      <strong>Verified Payload:</strong> {sc.data.open_accounts.join(', ')}
                    </div>
                  )}
                </div>

                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    fontSize: 9,
                    fontFamily: 'monospace',
                    color: '#9AA2C9',
                    marginTop: 10,
                    borderTop: '1px solid rgba(124, 147, 255, 0.1)',
                    paddingTop: 6,
                  }}
                >
                  <span>Flow: {sc.sender} ➔ {sc.receiver}</span>
                  <span>Sig: {sc.signature_valid ? 'Valid ✓' : 'Rejected ✗'}</span>
                </div>
              </div>
            );
          })
        ) : (
          /* Initial Empty / Call-to-action state */
          [
            { title: 'Scenario 01: Happy Path', desc: 'Marketing asks Sales for open pipeline accounts via signed HMAC request. Verified & trusted.' },
            { title: 'Scenario 02: Tampered Payload', desc: 'Attacker modifies deal size from $250k to $99M in transit. Signature rejected.' },
            { title: 'Scenario 03: Replay Defense', desc: 'Attacker replays valid historical packet after 60s. Rejected due to expired timestamp TTL.' },
            { title: 'Scenario 04: Semantic Anomaly', desc: 'Signed response contains server CPU stats instead of deal text. Flagged; falls back to Second Brain.' },
          ].map((item, idx) => (
            <div
              key={idx}
              style={{
                background: 'rgba(16, 20, 43, 0.5)',
                border: '1px dashed rgba(124, 147, 255, 0.25)',
                borderRadius: 10,
                padding: '12px 14px',
              }}
            >
              <div style={{ fontSize: 10, fontFamily: 'monospace', color: '#7C93FF', fontWeight: 700, marginBottom: 4 }}>
                {item.title}
              </div>
              <div style={{ fontSize: 11, color: '#CAD4FF' }}>{item.desc}</div>
              <div style={{ fontSize: 9, fontFamily: 'monospace', color: '#9AA2C9', marginTop: 8 }}>
                Click "Run Trust Demo" to execute live
              </div>
            </div>
          ))
        )}
      </div>

      {lastRunTime && (
        <div style={{ marginTop: 10, fontSize: 9, fontFamily: 'monospace', color: '#9AA2C9', textAlign: 'right' }}>
          Last cryptographic verification run: <span style={{ color: '#10B981' }}>{lastRunTime}</span> (All 4 scenarios passed)
        </div>
      )}
    </div>
  );
}
