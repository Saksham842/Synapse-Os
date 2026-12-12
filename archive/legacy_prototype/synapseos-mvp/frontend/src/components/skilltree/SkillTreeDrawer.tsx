'use client';

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  X,
  Download,
  CheckCircle2,
  ExternalLink,
  HelpCircle,
  FileCode,
  Sparkles,
  Layers,
  ArrowRight,
  Database,
  Play
} from 'lucide-react';
import { SkillNode } from '@/data/workforceSkillTreeData';

interface SkillTreeDrawerProps {
  node: SkillNode | null;
  onClose: () => void;
  onRunWorker?: (node: SkillNode) => void;
}

export default function SkillTreeDrawer({ node, onClose, onRunWorker }: SkillTreeDrawerProps) {
  const [status, setStatus] = useState<'NOT_STARTED' | 'IN_DEVELOPMENT' | 'LIVE'>(
    node?.status || 'LIVE'
  );
  const [downloadSuccess, setDownloadSuccess] = useState(false);

  if (!node) return null;

  const handleDownloadSkill = () => {
    // Generate simulated .skill.md content for immediate download
    const content = `# Skill: ${node.name}\nDepartment: ${node.department}\nCluster: ${node.cluster}\nCategory: ${node.categoryTag}\n\n## Summary\n${node.summary}\n\n## Replaces\n${node.whatItReplaces}\n\n## Sub-components\n${node.breaksInto.map((b) => `- ${b}`).join('\n')}\n\n## Human-in-the-Loop Protocol\n${node.theHuman}\n`;
    const blob = new Blob([content], { type: 'text/markdown;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', node.takeTheSkill.skillFile || `${node.id}.skill.md`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    setDownloadSuccess(true);
    setTimeout(() => setDownloadSuccess(false), 2800);
  };

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0, x: -30 }}
        animate={{ opacity: 1, x: 0 }}
        exit={{ opacity: 0, x: -30 }}
        transition={{ type: 'spring', damping: 25, stiffness: 220 }}
        onClick={(e) => e.stopPropagation()}
        style={{
          position: 'fixed',
          top: 80,
          left: 28,
          width: 440,
          maxWidth: 'calc(100vw - 56px)',
          maxHeight: 'calc(100vh - 120px)',
          background: 'rgba(14, 17, 24, 0.92)',
          backdropFilter: 'blur(20px)',
          border: '1px solid rgba(233, 228, 214, 0.16)',
          borderRadius: 12,
          boxShadow: '0 20px 60px rgba(0, 0, 0, 0.7), 0 0 1px rgba(233, 228, 214, 0.2)',
          overflowY: 'auto',
          padding: '24px 26px',
          color: '#E9E4D6',
          zIndex: 900,
          display: 'flex',
          flexDirection: 'column',
          pointerEvents: 'auto',
        }}
      >
          {/* Header Bar */}
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <span
                style={{
                  fontSize: 9,
                  fontWeight: 800,
                  fontFamily: 'monospace',
                  letterSpacing: '0.08em',
                  padding: '3px 8px',
                  borderRadius: 4,
                  background: node.isNodeZero ? 'rgba(242, 166, 90, 0.2)' : 'rgba(124, 147, 255, 0.18)',
                  color: node.isNodeZero ? '#F2A65A' : '#7C93FF',
                  border: `1px solid ${node.isNodeZero ? 'rgba(242, 166, 90, 0.4)' : 'rgba(124, 147, 255, 0.35)'}`,
                }}
              >
                {node.categoryTag}
              </span>
              {node.isNodeZero && (
                <span
                  style={{
                    fontSize: 9,
                    fontFamily: 'monospace',
                    padding: '2px 6px',
                    borderRadius: 4,
                    background: 'rgba(255, 255, 255, 0.08)',
                    color: '#9AA2C9',
                  }}
                >
                  BEFORE EVERYTHING
                </span>
              )}
            </div>

            <button
              onClick={onClose}
              style={{
                width: 32,
                height: 32,
                borderRadius: '50%',
                background: 'rgba(255, 255, 255, 0.06)',
                border: '1px solid rgba(255, 255, 255, 0.12)',
                color: '#9AA2C9',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                cursor: 'pointer',
                transition: 'all 0.15s ease',
              }}
            >
              <X size={16} />
            </button>
          </div>

          {/* Title & Subtitle */}
          <h1 style={{ fontSize: 26, fontWeight: 800, letterSpacing: '-0.02em', margin: '0 0 4px', color: '#FFFFFF' }}>
            {node.name}
          </h1>
          <div style={{ fontSize: 13, color: '#9AA2C9', marginBottom: 12 }}>
            {node.department} · {node.cluster}
          </div>

          {/* One-Liner Hook */}
          <p style={{ fontSize: 13.5, color: '#CAD4FF', lineHeight: 1.5, margin: '0 0 16px' }}>
            {node.summary}
          </p>

          {/* Download Skill Pill */}
          <div
            onClick={handleDownloadSkill}
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              padding: '10px 14px',
              borderRadius: 8,
              background: 'rgba(124, 147, 255, 0.12)',
              border: '1px solid rgba(124, 147, 255, 0.35)',
              cursor: 'pointer',
              marginBottom: 20,
              transition: 'all 0.2s ease',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <Download size={15} color="#7C93FF" />
              <span style={{ fontSize: 12, fontWeight: 600, color: '#FFFFFF' }}>
                {downloadSuccess ? 'Downloaded!' : node.skillDownload}
              </span>
            </div>
            <span style={{ fontSize: 11, fontFamily: 'monospace', color: '#7C93FF', fontWeight: 700 }}>
              Take it ↳
            </span>
          </div>

          {/* Section: BREAKS INTO */}
          <div style={{ marginBottom: 16 }}>
            <div style={{ fontSize: 10, fontFamily: 'monospace', fontWeight: 700, color: '#9AA2C9', letterSpacing: '0.06em', marginBottom: 6 }}>
              BREAKS INTO
            </div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
              {node.breaksInto.map((item) => (
                <span
                  key={item}
                  style={{
                    fontSize: 11,
                    fontFamily: 'monospace',
                    padding: '4px 8px',
                    borderRadius: 6,
                    background: 'rgba(16, 20, 43, 0.65)',
                    border: '1px solid rgba(124, 147, 255, 0.22)',
                    color: '#CAD4FF',
                  }}
                >
                  {item}
                </span>
              ))}
            </div>
          </div>

          {/* Section: WIRED INTO */}
          <div style={{ marginBottom: 16 }}>
            <div style={{ fontSize: 10, fontFamily: 'monospace', fontWeight: 700, color: '#9AA2C9', letterSpacing: '0.06em', marginBottom: 4 }}>
              WIRED INTO
            </div>
            <div style={{ fontSize: 12, color: '#CAD4FF' }}>{node.wiredInto}</div>
          </div>

          {/* Section: BUILDS ON */}
          <div style={{ marginBottom: 16 }}>
            <div style={{ fontSize: 10, fontFamily: 'monospace', fontWeight: 700, color: '#9AA2C9', letterSpacing: '0.06em', marginBottom: 6 }}>
              BUILDS ON
            </div>
            <span
              style={{
                display: 'inline-block',
                fontSize: 11,
                fontFamily: 'monospace',
                padding: '4px 8px',
                borderRadius: 6,
                background: 'rgba(16, 20, 43, 0.65)',
                border: '1px dashed rgba(124, 147, 255, 0.4)',
                color: '#7C93FF',
              }}
            >
              {node.buildsOn}
            </span>
          </div>

          {/* Section: WHAT IT REPLACES */}
          <div style={{ marginBottom: 20 }}>
            <div style={{ fontSize: 10, fontFamily: 'monospace', fontWeight: 700, color: '#9AA2C9', letterSpacing: '0.06em', marginBottom: 6 }}>
              WHAT IT REPLACES
            </div>
            <div
              style={{
                padding: '12px 14px',
                borderRadius: 8,
                background: 'rgba(16, 20, 43, 0.85)',
                border: '1px solid rgba(124, 147, 255, 0.25)',
                fontSize: 12,
                color: '#CAD4FF',
                lineHeight: 1.5,
              }}
            >
              {node.whatItReplaces}
            </div>
          </div>

          {/* Section: THE LADDER */}
          <div style={{ marginBottom: 20 }}>
            <div style={{ fontSize: 10, fontFamily: 'monospace', fontWeight: 700, color: '#9AA2C9', letterSpacing: '0.06em', marginBottom: 8 }}>
              THE LADDER
            </div>
            <div
              style={{
                borderRadius: 8,
                overflow: 'hidden',
                border: '1px solid rgba(124, 147, 255, 0.22)',
                background: 'rgba(16, 20, 43, 0.55)',
              }}
            >
              {[
                { label: 'HUMAN-LED', desc: node.ladder.humanLed, color: '#9AA2C9' },
                { label: 'HUMAN-ASSISTED', desc: node.ladder.humanAssisted, color: '#F2A65A' },
                { label: 'FULLY AUTONOMOUS', desc: node.ladder.fullyAutonomous, color: '#38EF7D' },
              ].map((row, i) => (
                <div
                  key={row.label}
                  style={{
                    display: 'grid',
                    gridTemplateColumns: '130px 1fr',
                    padding: '10px 12px',
                    fontSize: 11,
                    borderBottom: i < 2 ? '1px solid rgba(124, 147, 255, 0.15)' : 'none',
                    gap: 10,
                  }}
                >
                  <span style={{ fontWeight: 800, fontFamily: 'monospace', color: row.color, fontSize: 9.5 }}>
                    {row.label}
                  </span>
                  <span style={{ color: '#CAD4FF', lineHeight: 1.45 }}>{row.desc}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Section: THE HUMAN */}
          <div style={{ marginBottom: 16 }}>
            <div style={{ fontSize: 10, fontFamily: 'monospace', fontWeight: 700, color: '#9AA2C9', letterSpacing: '0.06em', marginBottom: 4 }}>
              THE HUMAN
            </div>
            <div style={{ fontSize: 12, color: '#CAD4FF', lineHeight: 1.5 }}>{node.theHuman}</div>
          </div>

          {/* Section: BUILD NOTES */}
          <div style={{ marginBottom: 20 }}>
            <div style={{ fontSize: 10, fontFamily: 'monospace', fontWeight: 700, color: '#9AA2C9', letterSpacing: '0.06em', marginBottom: 4 }}>
              BUILD NOTES
            </div>
            <div style={{ fontSize: 12, color: '#9AA2C9', lineHeight: 1.5 }}>{node.buildNotes}</div>
          </div>

          {/* Section: TAKE THE SKILL */}
          <div style={{ marginBottom: 22 }}>
            <div style={{ fontSize: 10, fontFamily: 'monospace', fontWeight: 700, color: '#9AA2C9', letterSpacing: '0.06em', marginBottom: 6 }}>
              TAKE THE SKILL
            </div>
            <div
              style={{
                padding: '12px 14px',
                borderRadius: 8,
                background: 'rgba(16, 20, 43, 0.85)',
                border: '1px solid rgba(124, 147, 255, 0.28)',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 6 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                  <CheckCircle2 size={13} color="#38EF7D" />
                  <span style={{ fontSize: 12, fontWeight: 700, color: '#FFFFFF' }}>
                    {node.takeTheSkill.name}
                  </span>
                </div>
                <button
                  onClick={handleDownloadSkill}
                  style={{
                    background: 'none',
                    border: 'none',
                    fontSize: 10,
                    fontFamily: 'monospace',
                    fontWeight: 700,
                    color: '#7C93FF',
                    cursor: 'pointer',
                  }}
                >
                  READ · SKILL.MD
                </button>
              </div>
              <p style={{ fontSize: 11, color: '#9AA2C9', margin: 0, lineHeight: 1.45 }}>
                {node.takeTheSkill.description}
              </p>
            </div>
          </div>

          {/* Section: YOUR STATUS */}
          <div style={{ marginTop: 'auto', paddingTop: 16, borderTop: '1px solid rgba(124, 147, 255, 0.18)' }}>
            <div style={{ fontSize: 10, fontFamily: 'monospace', fontWeight: 700, color: '#9AA2C9', letterSpacing: '0.06em', marginBottom: 8 }}>
              YOUR STATUS
            </div>
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(3, 1fr)',
                gap: 6,
                background: 'rgba(16, 20, 43, 0.7)',
                padding: 4,
                borderRadius: 8,
                border: '1px solid rgba(124, 147, 255, 0.2)',
                marginBottom: 10,
              }}
            >
              {(['NOT_STARTED', 'IN_DEVELOPMENT', 'LIVE'] as const).map((s) => {
                const isActive = status === s;
                const colors = {
                  NOT_STARTED: '#EF4444',
                  IN_DEVELOPMENT: '#F2A65A',
                  LIVE: '#38EF7D',
                };
                return (
                  <button
                    key={s}
                    onClick={() => setStatus(s)}
                    style={{
                      padding: '8px 4px',
                      fontSize: 10,
                      fontWeight: 800,
                      fontFamily: 'monospace',
                      borderRadius: 6,
                      border: 'none',
                      background: isActive ? colors[s] : 'transparent',
                      color: isActive ? '#10142B' : '#9AA2C9',
                      cursor: 'pointer',
                      transition: 'all 0.15s ease',
                    }}
                  >
                    {s.replace('_', ' ')}
                  </button>
                );
              })}
            </div>

            <button
              onClick={() => alert(`Skill documentation and playbook for '${node.name}' ready in documentation hub.`)}
              style={{
                width: '100%',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: 6,
                padding: '10px 14px',
                borderRadius: 8,
                background: 'rgba(255, 255, 255, 0.05)',
                border: '1px solid rgba(255, 255, 255, 0.12)',
                color: '#CAD4FF',
                fontSize: 11,
                fontFamily: 'monospace',
                fontWeight: 700,
                cursor: 'pointer',
              }}
            >
              <HelpCircle size={13} />
              NEED HELP BUILDING THIS?
            </button>
          </div>
        </motion.div>
    </AnimatePresence>
  );
}
