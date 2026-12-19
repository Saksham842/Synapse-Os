"use client";

import React, { Component, useEffect, useMemo, useRef, useState } from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { Html, Line, OrbitControls, PointerLockControls } from "@react-three/drei";
import * as THREE from "three";

export type OfficePipelineItem = {
  playbook_id: string;
  persona_name: string;
  doing_now: string;
  paused: boolean;
  reputation_ema: number;
  cost_usd: number;
};

export type OfficeLiveQueen = {
  id: string;
  name: string;
  playbooks_active: number;
  awaiting_approval: number;
  status: string;
};

type RoomKey = "overview" | "manager" | "finance" | "vault" | "expansion";

const ROOM_PRESETS: Record<RoomKey, { pos: [number, number, number]; target: [number, number, number]; label: string }> = {
  overview: { pos: [0, 20, 22], target: [0, 0.5, 0], label: "Overview" },
  manager: { pos: [0, 7.5, 6.5], target: [0, 0.8, -1.5], label: "Manager Office" },
  finance: { pos: [-11.5, 7.5, 7.5], target: [-10.5, 0.8, 0], label: "Finance Room" },
  vault: { pos: [-1.5, 7.0, 13.5], target: [0, 0.8, 7.5], label: "Second Brain Vault" },
  expansion: { pos: [12.5, 9.0, 9.5], target: [10.5, 0.8, 0], label: "Expansion Wing" },
};

const DESK_COORDS: Record<string, [number, number, number]> = {
  receipt_scanner: [-12.5, 0, -2.5],
  expense_reconciler: [-10.5, 0, 0.5],
  bank_reconciliation: [-8.5, 0, 3.5],
};

const EXPANSION_ROOMS = [
  { id: "sales_ops", label: "Sales Floor", pos: [8.5, 0, -5.5] as [number, number, number], scope: "Lead qualification, quote cap (<=10%), CRM hygiene." },
  { id: "marketing_ops", label: "Marketing Studio", pos: [14.0, 0, -5.5] as [number, number, number], scope: "SEO/GEO audits, content briefs, read-only UTM attribution." },
  { id: "operations", label: "Operations Hub", pos: [8.5, 0, 0.0] as [number, number, number], scope: "Vendor SLA tracking and delivery checklists (Planned)." },
  { id: "support", label: "Support Desk", pos: [14.0, 0, 0.0] as [number, number, number], scope: "Ticket triage and escalation routing (Planned)." },
  { id: "research", label: "Research Lab", pos: [8.5, 0, 5.5] as [number, number, number], scope: "Competitive intelligence synthesis (Planned)." },
  { id: "legal", label: "Legal Review", pos: [14.0, 0, 5.5] as [number, number, number], scope: "MSA redline & compliance review gate (Planned)." },
];

type Office3DProps = {
  pipeline: OfficePipelineItem[];
  liveQueens: OfficeLiveQueen[];
  selectedPlaybook: string;
  onSelectPlaybook: (id: string) => void;
  onSelectQueen: (queenId: "back_office" | "sales_ops" | "marketing_ops") => void;
  onFocusApprover: () => void;
  awaitingApproval: number;
  fileTree: string[];
  matchedPct: number;
  personaOn: boolean;
};

class WebGLErrorBoundary extends Component<{ fallback: React.ReactNode; children: React.ReactNode }, { hasError: boolean }> {
  constructor(props: { fallback: React.ReactNode; children: React.ReactNode }) {
    super(props);
    this.state = { hasError: false };
  }
  static getDerivedStateFromError() {
    return { hasError: true };
  }
  render() {
    return this.state.hasError ? this.props.fallback : this.props.children;
  }
}

function hasWebGL(): boolean {
  if (typeof window === "undefined") return false;
  try {
    const c = document.createElement("canvas");
    return !!(window.WebGLRenderingContext && (c.getContext("webgl") || c.getContext("experimental-webgl")));
  } catch {
    return false;
  }
}

function CameraRig({
  mode,
  room,
  onNearDesk,
  onTalkNearest,
}: {
  mode: "overview" | "walk";
  room: RoomKey;
  onNearDesk: (id: string | null) => void;
  onTalkNearest: (id: string) => void;
}) {
  const { camera } = useThree();
  const keys = useRef<Record<string, boolean>>({});
  const flyTarget = useRef<THREE.Vector3 | null>(null);
  const nearestRef = useRef<string | null>(null);

  useEffect(() => {
    const preset = ROOM_PRESETS[room];
    flyTarget.current = new THREE.Vector3(...preset.pos);
    if (mode === "walk") {
      camera.position.set(preset.target[0], 1.7, preset.target[2] + 4.0);
      flyTarget.current = null;
    }
  }, [room, mode, camera]);

  useEffect(() => {
    const onDown = (e: KeyboardEvent) => {
      keys.current[e.code] = true;
      if (e.code === "KeyE" && mode === "walk" && nearestRef.current) {
        onTalkNearest(nearestRef.current);
      }
    };
    const onUp = (e: KeyboardEvent) => {
      keys.current[e.code] = false;
    };
    window.addEventListener("keydown", onDown);
    window.addEventListener("keyup", onUp);
    return () => {
      window.removeEventListener("keydown", onDown);
      window.removeEventListener("keyup", onUp);
    };
  }, [mode, onTalkNearest]);

  useFrame((_, delta) => {
    if (mode === "overview" && flyTarget.current) {
      camera.position.lerp(flyTarget.current, Math.min(1, delta * 4));
      if (camera.position.distanceTo(flyTarget.current) < 0.1) {
        flyTarget.current = null;
      }
    }
    if (mode === "walk") {
      const speed = 5.5 * delta;
      const forward = new THREE.Vector3();
      camera.getWorldDirection(forward);
      forward.y = 0;
      forward.normalize();
      const right = new THREE.Vector3().crossVectors(forward, new THREE.Vector3(0, 1, 0)).normalize();

      if (keys.current["KeyW"] || keys.current["ArrowUp"]) camera.position.addScaledVector(forward, speed);
      if (keys.current["KeyS"] || keys.current["ArrowDown"]) camera.position.addScaledVector(forward, -speed);
      if (keys.current["KeyA"] || keys.current["ArrowLeft"]) camera.position.addScaledVector(right, -speed);
      if (keys.current["KeyD"] || keys.current["ArrowRight"]) camera.position.addScaledVector(right, speed);
      camera.position.x = THREE.MathUtils.clamp(camera.position.x, -16.5, 16.5);
      camera.position.z = THREE.MathUtils.clamp(camera.position.z, -10.5, 11.5);
      camera.position.y = 1.7;

      let closest: string | null = null;
      let minDist = 3.5;
      for (const [id, coords] of Object.entries(DESK_COORDS)) {
        const d = Math.hypot(camera.position.x - coords[0], camera.position.z - coords[2]);
        if (d < minDist) {
          minDist = d;
          closest = id;
        }
      }
      if (closest !== nearestRef.current) {
        nearestRef.current = closest;
        onNearDesk(closest);
      }
    }
  });

  return null;
}

function Workstation({
  item,
  position,
  selected,
  awaitingApproval,
  personaOn,
  onClick,
}: {
  item: OfficePipelineItem;
  position: [number, number, number];
  selected: boolean;
  awaitingApproval: number;
  personaOn: boolean;
  onClick: () => void;
}) {
  const ringRef = useRef<THREE.Mesh>(null);
  const ringColor = item.paused
    ? "#EF4444"
    : awaitingApproval > 0
      ? "#F59E0B"
      : selected
        ? "#5B8DEF"
        : "#10B981";

  useFrame(({ clock }) => {
    if (ringRef.current) {
      const s = 1 + Math.sin(clock.getElapsedTime() * 2.5) * 0.04;
      ringRef.current.scale.set(s, s, 1);
    }
  });

  const label = personaOn ? item.persona_name.split(" · ")[0] : item.playbook_id;

  return (
    <group position={position} onClick={(e) => { e.stopPropagation(); onClick(); }}>
      <mesh position={[0, 0.42, 0]}>
        <boxGeometry args={[1.9, 0.08, 1.0]} />
        <meshStandardMaterial color={selected ? "#1E293B" : "#181C26"} roughness={0.6} />
      </mesh>
      <mesh position={[0, 0.72, -0.25]}>
        <boxGeometry args={[0.9, 0.5, 0.06]} />
        <meshStandardMaterial color="#0B0D12" emissive={ringColor} emissiveIntensity={0.45} />
      </mesh>
      <mesh ref={ringRef} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.03, 0]}>
        <ringGeometry args={[0.95, 1.12, 32]} />
        <meshBasicMaterial color={ringColor} />
      </mesh>
      <Html position={[0, 1.35, 0]} center distanceFactor={14}>
        <button
          onClick={onClick}
          className={`whitespace-nowrap rounded border px-2 py-0.5 text-[10px] font-sans transition-colors ${
            selected
              ? "border-[#5B8DEF] bg-[#13161D]/95 text-white"
              : "border-[#1F2430] bg-[#13161D]/90 text-slate-200 hover:border-[#5B8DEF]"
          }`}
        >
          <span className="font-semibold">{label}</span>{" "}
          <span className="font-mono text-[9px] text-slate-400">EMA {item.reputation_ema.toFixed(2)}</span>
        </button>
      </Html>
    </group>
  );
}

function OfficeScene({
  pipeline,
  liveQueens,
  selectedPlaybook,
  onSelectPlaybook,
  onSelectQueen,
  onFocusApprover,
  onSelectPlannedRoom,
  awaitingApproval,
  vaultCounts,
  personaOn,
  mode,
  room,
  onNearDesk,
}: {
  pipeline: OfficePipelineItem[];
  liveQueens: OfficeLiveQueen[];
  selectedPlaybook: string;
  onSelectPlaybook: (id: string) => void;
  onSelectQueen: (queenId: "back_office" | "sales_ops" | "marketing_ops") => void;
  onFocusApprover: () => void;
  onSelectPlannedRoom: (room: { label: string; scope: string }) => void;
  awaitingApproval: number;
  vaultCounts: Record<string, number>;
  personaOn: boolean;
  mode: "overview" | "walk";
  room: RoomKey;
  onNearDesk: (id: string | null) => void;
}) {
  const liveMap = useMemo(() => new Map(liveQueens.map((q) => [q.id, q])), [liveQueens]);
  const preset = ROOM_PRESETS[room];

  return (
    <>
      <color attach="background" args={["#0B0D12"]} />
      <ambientLight intensity={0.75} />
      <directionalLight position={[12, 22, 14]} intensity={1.1} color="#E6EDF3" />
      <pointLight position={[0, 5, -1.5]} intensity={1.2} color="#F59E0B" distance={14} />
      <pointLight position={[-10.5, 5, 0]} intensity={1.2} color="#5B8DEF" distance={16} />

      <CameraRig mode={mode} room={room} onNearDesk={onNearDesk} onTalkNearest={onSelectPlaybook} />
      {mode === "overview" ? (
        <OrbitControls makeDefault target={preset.target} enableDamping dampingFactor={0.08} maxPolarAngle={Math.PI / 2.15} minDistance={6} maxDistance={34} />
      ) : (
        <PointerLockControls />
      )}

      {/* Main Architectural Slab & Hairline Grid */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]}>
        <planeGeometry args={[38, 26]} />
        <meshStandardMaterial color="#13161D" roughness={0.92} />
      </mesh>
      <gridHelper args={[38, 38, "#1F2430", "#1F2430"]} position={[0, 0.01, 0]} />

      {/* Central Command — Manager Office */}
      <group position={[0, 0, -2.0]} onClick={(e) => { e.stopPropagation(); onFocusApprover(); }}>
        <mesh position={[0, 0.02, 0]} rotation={[-Math.PI / 2, 0, 0]}>
          <planeGeometry args={[7.2, 6.2]} />
          <meshStandardMaterial color="#161B26" />
        </mesh>
        <mesh position={[0, 0.45, 0]}>
          <boxGeometry args={[2.6, 0.1, 1.2]} />
          <meshStandardMaterial color="#1E2432" />
        </mesh>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.03, 0]}>
          <ringGeometry args={[1.4, 1.55, 40]} />
          <meshBasicMaterial color={awaitingApproval > 0 ? "#F59E0B" : "#10B981"} />
        </mesh>
        <Html position={[0, 1.6, 0]} center distanceFactor={15}>
          <button
            onClick={onFocusApprover}
            className="rounded-md border border-[#F59E0B]/60 bg-[#13161D]/95 px-2.5 py-1 text-[10px] shadow"
          >
            <div className="font-semibold text-white">YOU · APPROVER &amp; Admin Controller</div>
            <div className="font-mono text-[#F59E0B]">Waiting on you: {awaitingApproval}</div>
          </button>
        </Html>
      </group>

      {/* Live Wing — Finance-Ops Room */}
      <group position={[0, 0, 0]}>
        <mesh position={[-10.5, 0.02, 0.5]} rotation={[-Math.PI / 2, 0, 0]}>
          <planeGeometry args={[8.5, 11.5]} />
          <meshStandardMaterial color="#151B28" />
        </mesh>
        <Html position={[-10.5, 2.2, -5.2]} center distanceFactor={18}>
          <div className="rounded border border-[#5B8DEF]/50 bg-[#13161D]/95 px-2 py-0.5 text-[10px] font-mono text-[#5B8DEF]">
            FINANCE-OPS · LIVE
          </div>
        </Html>
        {pipeline.map((item) => {
          const coords = DESK_COORDS[item.playbook_id] ?? [-10.5, 0, 0];
          return (
            <Workstation
              key={item.playbook_id}
              item={item}
              position={coords}
              selected={selectedPlaybook === item.playbook_id}
              awaitingApproval={awaitingApproval}
              personaOn={personaOn}
              onClick={() => onSelectPlaybook(item.playbook_id)}
            />
          );
        })}
        <Line points={[[-12.5, 0.25, -2.5], [-10.5, 0.25, 0.5], [-8.5, 0.25, 3.5], [0, 0.25, -2.0]]} color="#5B8DEF" lineWidth={1.2} />
      </group>

      {/* Data Core — Second Brain Vault */}
      <group position={[0, 0, 7.2]}>
        <mesh position={[0, 0.02, 0]} rotation={[-Math.PI / 2, 0, 0]}>
          <planeGeometry args={[7.4, 5.2]} />
          <meshStandardMaterial color="#141923" />
        </mesh>
        {[-2.2, -1.1, 0, 1.1, 2.2].map((x, idx) => (
          <mesh key={x} position={[x, 0.75, 0]}>
            <boxGeometry args={[0.65, 1.5, 0.8]} />
            <meshStandardMaterial color="#1A2233" emissive="#5B8DEF" emissiveIntensity={idx % 2 === 0 ? 0.25 : 0.15} />
          </mesh>
        ))}
        <Html position={[0, 2.0, 0]} center distanceFactor={16}>
          <div className="rounded border border-[#1F2430] bg-[#13161D]/95 px-2.5 py-1 text-center text-[10px]">
            <div className="font-semibold text-white">Second Brain Vault</div>
            <div className="font-mono text-[9px] text-sky-300">
              in:{vaultCounts.inputs} parsed:{vaultCounts.parsed} rec:{vaultCounts.reconciled} exc:{vaultCounts.exceptions} rev:{vaultCounts.review}
            </div>
            <div className="font-mono text-[9px] text-amber-300">UNREVIEWED CONTEXT · NOT POLICY</div>
          </div>
        </Html>
      </group>

      {/* Expansion Wing — 6 Department Rooms (Dynamic Live / Planned) */}
      {EXPANSION_ROOMS.map((rm) => {
        const live = liveMap.get(rm.id);
        const isLive = live?.status === "LIVE";
        return (
          <group
            key={rm.id}
            position={rm.pos}
            onClick={(e) => {
              e.stopPropagation();
              if (isLive && (rm.id === "sales_ops" || rm.id === "marketing_ops")) {
                onSelectQueen(rm.id);
              } else {
                onSelectPlannedRoom({ label: rm.label, scope: rm.scope });
              }
            }}
          >
            <mesh position={[0, 0.9, 0]}>
              <boxGeometry args={[4.6, 1.8, 4.4]} />
              <meshStandardMaterial
                color={isLive ? "#172033" : "#13161D"}
                transparent
                opacity={isLive ? 0.55 : 0.22}
              />
            </mesh>
            <lineSegments position={[0, 0.9, 0]}>
              <edgesGeometry args={[new THREE.BoxGeometry(4.6, 1.8, 4.4)]} />
              <lineBasicMaterial color={isLive ? "#5B8DEF" : "#2A3142"} />
            </lineSegments>
            <Html position={[0, 2.05, 0]} center distanceFactor={18}>
              <button
                onClick={() => {
                  if (isLive && (rm.id === "sales_ops" || rm.id === "marketing_ops")) {
                    onSelectQueen(rm.id);
                  } else {
                    onSelectPlannedRoom({ label: rm.label, scope: rm.scope });
                  }
                }}
                className={`whitespace-nowrap rounded border px-2 py-1 text-[10px] ${
                  isLive
                    ? "border-[#5B8DEF] bg-[#13161D]/95 text-white"
                    : "border-[#2A3142] bg-[#13161D]/85 text-slate-300"
                }`}
              >
                <div className="font-semibold">{rm.label}</div>
                <div className={`font-mono text-[9px] ${isLive ? "text-emerald-400" : "text-amber-300"}`}>
                  {isLive ? `LIVE · ${live.playbooks_active} playbooks · ${live.awaiting_approval} ask` : "PLANNED · NO LIVE TELEMETRY"}
                </div>
              </button>
            </Html>
          </group>
        );
      })}
    </>
  );
}

function FallbackFloorplan({
  liveQueens,
  awaitingApproval,
  matchedPct,
  onSelectQueen,
  onSelectPlannedRoom,
}: {
  liveQueens: OfficeLiveQueen[];
  awaitingApproval: number;
  matchedPct: number;
  onSelectQueen: (queenId: "back_office" | "sales_ops" | "marketing_ops") => void;
  onSelectPlannedRoom: (room: { label: string; scope: string }) => void;
}) {
  const liveMap = new Map(liveQueens.map((q) => [q.id, q]));
  return (
    <div className="rounded-lg border border-[#1F2430] bg-[#0B0D12] p-4 space-y-3">
      <div className="flex items-center justify-between text-xs font-mono text-slate-300">
        <span>ARCHITECTURAL 2D FLOORPLAN FALLBACK (WebGL unavailable)</span>
        <span className="text-emerald-400">MATCHED: {matchedPct}% · AWAITING: {awaitingApproval}</span>
      </div>
      <div className="grid gap-2 sm:grid-cols-3 text-xs">
        <div className="rounded border border-[#5B8DEF]/50 bg-[#13161D] p-3">
          <div className="font-semibold">Finance Room (back_office)</div>
          <div className="font-mono text-[11px] text-emerald-400">LIVE · $0.00 toolbox/</div>
        </div>
        <div className="rounded border border-[#F59E0B]/50 bg-[#13161D] p-3">
          <div className="font-semibold">Manager Office (YOU · APPROVER)</div>
          <div className="font-mono text-[11px] text-[#F59E0B]">Waiting on you: {awaitingApproval}</div>
        </div>
        <div className="rounded border border-[#1F2430] bg-[#13161D] p-3">
          <div className="font-semibold">Second Brain Vault</div>
          <div className="font-mono text-[11px] text-amber-300">UNREVIEWED CONTEXT · NOT POLICY</div>
        </div>
      </div>
      <div className="grid gap-2 sm:grid-cols-3 text-xs">
        {EXPANSION_ROOMS.map((rm) => {
          const live = liveMap.get(rm.id);
          const isLive = live?.status === "LIVE";
          return (
            <button
              key={rm.id}
              onClick={() => {
                if (isLive && (rm.id === "sales_ops" || rm.id === "marketing_ops")) onSelectQueen(rm.id);
                else onSelectPlannedRoom({ label: rm.label, scope: rm.scope });
              }}
              className="text-left rounded border border-[#2A3142] bg-[#13161D]/80 p-2.5"
            >
              <div className="font-semibold">{rm.label}</div>
              <div className={`font-mono text-[10px] ${isLive ? "text-emerald-400" : "text-amber-300"}`}>
                {isLive ? `LIVE · ${live.playbooks_active} playbooks` : "PLANNED · NO LIVE TELEMETRY"}
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}

export default function Office3D({
  pipeline,
  liveQueens,
  selectedPlaybook,
  onSelectPlaybook,
  onSelectQueen,
  onFocusApprover,
  awaitingApproval,
  fileTree,
  matchedPct,
  personaOn,
}: Office3DProps) {
  const [mode, setMode] = useState<"overview" | "walk">("overview");
  const [room, setRoom] = useState<RoomKey>("overview");
  const [nearDesk, setNearDesk] = useState<string | null>(null);
  const [plannedPopover, setPlannedPopover] = useState<{ label: string; scope: string } | null>(null);
  const [webglReady, setWebglReady] = useState<boolean>(true);

  useEffect(() => {
    setWebglReady(hasWebGL());
  }, []);

  const vaultCounts = useMemo(() => {
    const countPrefix = (p: string) => fileTree.filter((f) => f.startsWith(`${p}/`)).length;
    return {
      inputs: countPrefix("inputs"),
      parsed: countPrefix("parsed"),
      reconciled: countPrefix("reconciled"),
      exceptions: countPrefix("exceptions"),
      review: countPrefix("review"),
    };
  }, [fileTree]);

  const liveCount = liveQueens.filter((q) => q.status === "LIVE").length;

  return (
    <div className="relative h-[540px] w-full overflow-hidden rounded-lg border border-[#1F2430] bg-[#0B0D12]">
      {/* Top-Left Minimal Telemetry HUD */}
      <div className="pointer-events-none absolute left-3 top-3 z-20 rounded-md border border-[#1F2430] bg-[#13161D]/85 px-3 py-2 backdrop-blur-md">
        <div className="grid grid-cols-2 gap-x-4 gap-y-1 font-mono text-[11px]">
          <div className="text-slate-400">LIVE QUEENS: <span className="text-[#5B8DEF]">{liveCount} / 7</span></div>
          <div className="text-slate-400">MATCHED: <span className="text-[#10B981]">{matchedPct}%</span></div>
          <div className="text-slate-400">TOOLBOX STEPS: <span className="text-[#10B981]">$0.00</span></div>
          <div className="text-slate-400">PENDING APPROVALS: <span className="text-[#F59E0B]">{awaitingApproval}</span></div>
        </div>
      </div>

      {/* Top-Right Dual Camera Toggle */}
      <div className="absolute right-3 top-3 z-20 flex items-center gap-1 rounded-md border border-[#1F2430] bg-[#13161D]/85 p-1 backdrop-blur-md text-xs">
        <button
          onClick={() => setMode("overview")}
          className={`rounded px-2.5 py-1 font-medium ${mode === "overview" ? "bg-[#5B8DEF] text-white" : "text-slate-300 hover:bg-slate-800"}`}
        >
          Overview
        </button>
        <button
          onClick={() => setMode("walk")}
          className={`hidden sm:inline-block rounded px-2.5 py-1 font-medium ${mode === "walk" ? "bg-[#5B8DEF] text-white" : "text-slate-300 hover:bg-slate-800"}`}
        >
          Walk In
        </button>
      </div>

      {mode === "walk" && nearDesk && (
        <div className="pointer-events-none absolute left-1/2 top-14 z-20 -translate-x-1/2 rounded border border-[#5B8DEF] bg-[#13161D]/95 px-3 py-1 text-xs font-mono text-white">
          Press [E] to Talk to {nearDesk}
        </div>
      )}

      {plannedPopover && (
        <div className="absolute left-3 bottom-16 z-20 max-w-xs rounded border border-[#2A3142] bg-[#13161D]/95 p-3 text-xs shadow-lg">
          <div className="flex items-center justify-between gap-2">
            <span className="font-semibold text-white">{plannedPopover.label}</span>
            <button onClick={() => setPlannedPopover(null)} className="font-mono text-[10px] text-slate-400 hover:text-white">✕</button>
          </div>
          <div className="mt-1 font-mono text-[10px] text-[#F59E0B]">PLANNED · NO LIVE TELEMETRY</div>
          <p className="mt-1 text-slate-300">{plannedPopover.scope}</p>
        </div>
      )}

      <WebGLErrorBoundary
        fallback={
          <FallbackFloorplan
            liveQueens={liveQueens}
            awaitingApproval={awaitingApproval}
            matchedPct={matchedPct}
            onSelectQueen={onSelectQueen}
            onSelectPlannedRoom={setPlannedPopover}
          />
        }
      >
        {webglReady ? (
          <Canvas camera={{ position: [0, 20, 22], fov: 45 }}>
            <OfficeScene
              pipeline={pipeline}
              liveQueens={liveQueens}
              selectedPlaybook={selectedPlaybook}
              onSelectPlaybook={onSelectPlaybook}
              onSelectQueen={onSelectQueen}
              onFocusApprover={onFocusApprover}
              onSelectPlannedRoom={setPlannedPopover}
              awaitingApproval={awaitingApproval}
              vaultCounts={vaultCounts}
              personaOn={personaOn}
              mode={mode}
              room={room}
              onNearDesk={setNearDesk}
            />
          </Canvas>
        ) : (
          <FallbackFloorplan
            liveQueens={liveQueens}
            awaitingApproval={awaitingApproval}
            matchedPct={matchedPct}
            onSelectQueen={onSelectQueen}
            onSelectPlannedRoom={setPlannedPopover}
          />
        )}
      </WebGLErrorBoundary>

      {/* Bottom-Center Floating Room-Jump Bar */}
      <div className="absolute bottom-3 left-1/2 z-20 flex max-w-[94%] -translate-x-1/2 flex-wrap justify-center gap-1 rounded-full border border-[#1F2430] bg-[#13161D]/85 px-2.5 py-1.5 backdrop-blur-md">
        {(Object.keys(ROOM_PRESETS) as RoomKey[]).map((key) => (
          <button
            key={key}
            onClick={() => setRoom(key)}
            className={`rounded-full px-2.5 py-1 text-[11px] font-medium transition-colors ${
              room === key ? "bg-[#5B8DEF] text-white" : "text-slate-300 hover:bg-slate-800"
            }`}
          >
            {ROOM_PRESETS[key].label}
          </button>
        ))}
      </div>
    </div>
  );
}
