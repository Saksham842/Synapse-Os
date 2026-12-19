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

export type OfficeAskItem = {
  id: number;
  record_id: string;
  severity: string;
  defect_tags: string;
};

export type OfficeLiveQueen = {
  id: string;
  name: string;
  playbooks_active: number;
  awaiting_approval: number;
  status: string;
};

type Office3DProps = {
  pipeline: OfficePipelineItem[];
  asks: OfficeAskItem[];
  liveQueens?: OfficeLiveQueen[];
  selectedQueen?: "back_office" | "sales_ops" | "marketing_ops";
  onSelectQueen?: (queenId: "back_office" | "sales_ops" | "marketing_ops") => void;
  selectedPlaybook: string;
  onSelectPlaybook: (id: string) => void;
  awaitingApproval: number;
  fileCount: number;
  totalRecords: number;
  matchedCount: number;
  matchedPct: number;
  pctSaved: number;
  personaOn: boolean;
};

type RoomKey = "overview" | "finance" | "manager" | "vault" | "planned";

const ROOM_PRESETS: Record<RoomKey, { pos: [number, number, number]; target: [number, number, number]; label: string }> = {
  overview: { pos: [15.5, 13.5, 15.5], target: [0.2, 0.8, -0.5], label: "Overview" },
  finance: { pos: [1, 7.5, 9.5], target: [-3.5, 0.8, 0.5], label: "Work Floor" },
  manager: { pos: [9.5, 6.5, 3.5], target: [5.2, 1.0, -3.5], label: "Manager & Brain" },
  vault: { pos: [-1, 6.5, 8.5], target: [-4.2, 0.8, 1.2], label: "Parsed Vault" },
  planned: { pos: [18.5, 12.5, 14.0], target: [9.5, 0.8, 1.5], label: "Planned Wing" },
};

const PLANNED_ROOMS = [
  { id: "operations", label: "Operations Hub", pos: [12.8, 0, -4.2] as [number, number, number] },
  { id: "support", label: "Support Desk", pos: [12.8, 0, -0.5] as [number, number, number] },
  { id: "research", label: "Research Lab", pos: [12.8, 0, 3.2] as [number, number, number] },
  { id: "legal", label: "Legal Review", pos: [12.8, 0, 6.9] as [number, number, number] },
];

const DESK_SLOTS: [number, number, number][] = [
  [-6.4, 0, -2.5],
  [-1.4, 0, 0.8],
  [3.2, 0, 3.2],
];

const DESK_COORDS: Record<string, [number, number, number]> = {
  receipt_scanner: DESK_SLOTS[0],
  expense_reconciler: DESK_SLOTS[1],
  bank_reconciliation: DESK_SLOTS[2],
  lead_qualifier: DESK_SLOTS[0],
  proposal_drafter: DESK_SLOTS[1],
  crm_hygiene: DESK_SLOTS[2],
  seo_geo_auditor: DESK_SLOTS[0],
  content_brief_builder: DESK_SLOTS[1],
  campaign_attribution: DESK_SLOTS[2],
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
      camera.position.set(preset.target[0], 1.7, preset.target[2] + 3.5);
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
      if (camera.position.distanceTo(flyTarget.current) < 0.08) {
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
      camera.position.y = 1.7;

      let closest: string | null = null;
      let minDist = 3.5;
      for (const [id, coords] of Object.entries(DESK_COORDS)) {
        const d = camera.position.distanceTo(new THREE.Vector3(coords[0], 1.7, coords[2]));
        if (d < minDist) {
          minDist = d;
          closest = id;
        }
      }
      if (closest !== nearestRef.current) {
        nearestRef.current = closest;
        onNearDesk(closest);
      }
    } else if (nearestRef.current !== null) {
      nearestRef.current = null;
      onNearDesk(null);
    }
  });

  return null;
}

function DataPulse({ points, speed = 0.25, offset = 0, color = "#3B82F6" }: { points: [number, number, number][]; speed?: number; offset?: number; color?: string }) {
  const meshRef = useRef<THREE.Mesh>(null);
  const curve = useMemo(() => new THREE.CatmullRomCurve3(points.map((p) => new THREE.Vector3(...p))), [points]);

  useFrame(({ clock }) => {
    if (!meshRef.current) return;
    const t = (clock.getElapsedTime() * speed + offset) % 1;
    const pos = curve.getPointAt(t);
    meshRef.current.position.copy(pos);
  });

  return (
    <mesh ref={meshRef}>
      <sphereGeometry args={[0.14, 12, 12]} />
      <meshStandardMaterial color={color} emissive={color} emissiveIntensity={1.2} />
    </mesh>
  );
}

function SharedBrainAndManager({ awaitingApproval, fileCount }: { awaitingApproval: number; fileCount: number }) {
  const brainRef = useRef<THREE.Group>(null);
  const ringRef = useRef<THREE.Mesh>(null);
  const managerHeadRef = useRef<THREE.Mesh>(null);

  useFrame(({ clock }) => {
    const t = clock.getElapsedTime();
    if (brainRef.current) {
      brainRef.current.rotation.y = t * 0.6;
      brainRef.current.position.y = 1.25 + Math.sin(t * 2.0) * 0.08;
    }
    if (ringRef.current) {
      const s = 1 + Math.sin(t * 3.0) * 0.08;
      ringRef.current.scale.set(s, s, 1);
    }
    if (managerHeadRef.current) {
      managerHeadRef.current.position.y = 0.96 + Math.sin(t * 2.4) * 0.03;
    }
  });

  const nodeOffsets: [number, number, number][] = [
    [0.42, 0.2, 0.1], [-0.42, 0.15, -0.2], [0.1, 0.45, -0.35],
    [-0.15, -0.35, 0.38], [0.3, -0.25, -0.3], [-0.35, 0.35, 0.25],
  ];

  return (
    <group position={[4.5, 0, -3.5]}>
      {/* Shared Brain Pedestal */}
      <mesh position={[-1.5, 0.22, 0.4]} receiveShadow>
        <cylinderGeometry args={[1.05, 1.15, 0.44, 32]} />
        <meshStandardMaterial color="#FFFFFF" />
      </mesh>
      <mesh ref={ringRef} position={[-1.5, 0.46, 0.4]} rotation={[-Math.PI / 2, 0, 0]}>
        <ringGeometry args={[0.8, 0.95, 32]} />
        <meshBasicMaterial color="#6366F1" />
      </mesh>

      {/* Rotating Glowing Neural Brain Cluster */}
      <group ref={brainRef} position={[-1.5, 1.25, 0.4]}>
        <mesh>
          <icosahedronGeometry args={[0.55, 1]} />
          <meshStandardMaterial color="#4F46E5" emissive="#6366F1" emissiveIntensity={0.8} wireframe />
        </mesh>
        <mesh>
          <sphereGeometry args={[0.32, 16, 16]} />
          <meshStandardMaterial color="#818CF8" emissive="#4F46E5" emissiveIntensity={0.9} />
        </mesh>
        {nodeOffsets.map((p, i) => (
          <mesh key={i} position={p}>
            <sphereGeometry args={[0.09, 10, 10]} />
            <meshStandardMaterial color="#38BDF8" emissive="#38BDF8" emissiveIntensity={1.0} />
          </mesh>
        ))}
      </group>

      <Html position={[-1.5, 2.35, 0.4]} center distanceFactor={14}>
        <div className="whitespace-nowrap rounded-lg bg-white/95 border border-indigo-200 px-2.5 py-1 text-[11px] font-mono text-indigo-950 shadow-md pointer-events-none">
          <div className="font-bold">Shared Brain</div>
          <div className="text-[10px] text-indigo-600">rules.md · PLAYBOOK.md ({fileCount} files)</div>
        </div>
      </Html>

      {/* Director / Manager Desk (Admin Controller + YOU · APPROVER) */}
      <group position={[2.2, 0, -0.2]}>
        <mesh position={[0, 0.45, 0]} castShadow receiveShadow>
          <boxGeometry args={[2.2, 0.1, 1.1]} />
          <meshStandardMaterial color="#FFFFFF" />
        </mesh>
        <mesh position={[-0.4, 0.8, -0.28]}>
          <boxGeometry args={[0.7, 0.45, 0.05]} />
          <meshStandardMaterial color="#0F172A" emissive="#6366F1" emissiveIntensity={0.35} />
        </mesh>
        <mesh position={[0.4, 0.8, -0.28]}>
          <boxGeometry args={[0.7, 0.45, 0.05]} />
          <meshStandardMaterial color="#0F172A" emissive="#F59E0B" emissiveIntensity={0.35} />
        </mesh>
        <mesh position={[0, 0.45, 0.7]} castShadow>
          <boxGeometry args={[0.62, 0.58, 0.55]} />
          <meshStandardMaterial color="#4F46E5" />
        </mesh>
        <mesh ref={managerHeadRef} position={[0, 0.96, 0.6]} castShadow>
          <sphereGeometry args={[0.22, 16, 16]} />
          <meshStandardMaterial color="#FDBA74" />
        </mesh>
        <Html position={[0, 1.85, 0.1]} center distanceFactor={14}>
          <div className="whitespace-nowrap rounded-lg bg-[#111827] border border-amber-500/60 px-3 py-1 text-[11px] font-mono text-white shadow-lg pointer-events-none">
            <div className="font-bold text-amber-300">Director · Admin Controller</div>
            <div className="text-[10px] text-slate-200">YOU · APPROVER — Waiting: {awaitingApproval}</div>
          </div>
        </Html>
      </group>
    </group>
  );
}

function IsometricDesk({
  item,
  position,
  selected,
  chairColor,
  ask,
  personaOn,
  phaseOffset,
  onSelect,
}: {
  item: OfficePipelineItem;
  position: [number, number, number];
  selected: boolean;
  chairColor: string;
  ask?: OfficeAskItem;
  personaOn: boolean;
  phaseOffset: number;
  onSelect: () => void;
}) {
  const headRef = useRef<THREE.Mesh>(null);
  const screenRef = useRef<THREE.MeshStandardMaterial>(null);

  useFrame(({ clock }) => {
    const t = clock.getElapsedTime() + phaseOffset;
    if (headRef.current) {
      headRef.current.position.y = item.paused ? 0.92 : 0.92 + Math.sin(t * 3.5) * 0.035;
    }
    if (screenRef.current) {
      screenRef.current.emissiveIntensity = item.paused ? 0.05 : 0.25 + Math.sin(t * 4.0) * 0.1;
    }
  });

  const shortName = personaOn ? item.persona_name.split(" · ")[0] : item.playbook_id;
  const dotColor = item.paused ? "#EF4444" : ask ? "#F59E0B" : "#10B981";

  return (
    <group position={position} onClick={(e) => { e.stopPropagation(); onSelect(); }}>
      <mesh position={[0, 0.45, 0]} castShadow receiveShadow>
        <boxGeometry args={[1.9, 0.08, 1.05]} />
        <meshStandardMaterial color={selected ? "#DBEAFE" : "#FFFFFF"} />
      </mesh>
      {[[-0.85, 0.22, -0.45], [0.85, 0.22, -0.45], [-0.85, 0.22, 0.45], [0.85, 0.22, 0.45]].map((p, i) => (
        <mesh key={i} position={p as [number, number, number]}>
          <boxGeometry args={[0.06, 0.44, 0.06]} />
          <meshStandardMaterial color="#CBD5E1" />
        </mesh>
      ))}
      <mesh position={[-0.35, 0.78, -0.25]} castShadow>
        <boxGeometry args={[0.65, 0.42, 0.05]} />
        <meshStandardMaterial ref={screenRef} color="#1E293B" emissive="#3B82F6" emissiveIntensity={0.25} />
      </mesh>
      <mesh position={[0.35, 0.78, -0.25]} castShadow>
        <boxGeometry args={[0.65, 0.42, 0.05]} />
        <meshStandardMaterial color="#1E293B" emissive="#60A5FA" emissiveIntensity={0.2} />
      </mesh>
      <mesh position={[0, 0.42, 0.65]} castShadow>
        <boxGeometry args={[0.55, 0.5, 0.5]} />
        <meshStandardMaterial color={chairColor} />
      </mesh>
      <mesh ref={headRef} position={[0, 0.92, 0.55]} castShadow>
        <sphereGeometry args={[0.2, 16, 16]} />
        <meshStandardMaterial color="#FDBA74" />
      </mesh>

      <Html position={[0, 1.45, 0.35]} center distanceFactor={15}>
        <button
          onClick={onSelect}
          className="flex items-center gap-1.5 whitespace-nowrap rounded-full bg-white/95 border border-slate-200 px-2.5 py-0.5 text-[11px] font-medium text-slate-800 shadow-sm hover:border-blue-400"
        >
          <span className="h-2 w-2 rounded-full" style={{ backgroundColor: dotColor }} />
          {shortName}
        </button>
      </Html>

      {ask && (
        <Html position={[0, 2.25, -0.1]} center distanceFactor={14}>
          <div
            onClick={onSelect}
            className="cursor-pointer flex items-center gap-2.5 whitespace-nowrap rounded-lg bg-[#111827] px-3 py-1.5 text-[11px] text-white shadow-lg border border-slate-700"
          >
            <div>
              <div className="font-semibold">{shortName}</div>
              <div className="text-[10px] text-slate-300">{ask.record_id}: {ask.defect_tags}</div>
            </div>
            <span className="rounded bg-[#2563EB] px-2 py-0.5 text-[10px] font-semibold text-white">
              Decide &gt;
            </span>
          </div>
        </Html>
      )}
    </group>
  );
}

export default function Office3D({
  pipeline,
  asks,
  liveQueens = [],
  selectedQueen = "back_office",
  onSelectQueen,
  selectedPlaybook,
  onSelectPlaybook,
  awaitingApproval,
  fileCount,
  totalRecords,
  matchedCount,
  matchedPct,
  pctSaved,
  personaOn,
}: Office3DProps) {
  const [mode, setMode] = useState<"overview" | "walk">("overview");
  const [room, setRoom] = useState<RoomKey>("overview");
  const [nearDesk, setNearDesk] = useState<string | null>(null);
  const [webglReady, setWebglReady] = useState<boolean>(true);

  useEffect(() => {
    setWebglReady(hasWebGL());
  }, []);

  const nearItem = pipeline.find((p) => p.playbook_id === nearDesk);
  const chairColors: Record<string, string> = {
    receipt_scanner: "#2563EB",
    expense_reconciler: "#F97316",
    bank_reconciliation: "#10B981",
    lead_qualifier: "#2563EB",
    proposal_drafter: "#F97316",
    crm_hygiene: "#10B981",
    seo_geo_auditor: "#2563EB",
    content_brief_builder: "#F97316",
    campaign_attribution: "#10B981",
  };
  const liveCount = liveQueens.filter((q) => q.status === "LIVE").length || 3;
  const roomLabel = selectedQueen === "sales_ops" ? "SALES OPS FLOOR" : selectedQueen === "marketing_ops" ? "MARKETING STUDIO" : "BACK OFFICE FLOOR";

  const flowPath: [number, number, number][] = [
    [-6.4, 0.12, -2.5],
    [-4.2, 0.12, 1.2],
    [-1.4, 0.12, 0.8],
    [3.2, 0.12, 3.2],
    [3.0, 0.12, -3.1],
    [6.7, 0.12, -3.7],
  ];

  const fallbackView = (
    <div className="p-6 space-y-3 text-xs text-slate-800">
      <div className="font-mono font-semibold text-blue-700">{roomLabel} · ARCHITECTURAL FALLBACK</div>
      <div className="grid gap-2 sm:grid-cols-2">
        {PLANNED_ROOMS.map((pr) => (
          <div key={pr.id} className="rounded border border-slate-300 bg-white/80 p-2.5">
            <div className="font-semibold">{pr.label}</div>
            <div className="font-mono text-[10px] text-amber-600">PLANNED · NO LIVE TELEMETRY</div>
          </div>
        ))}
      </div>
    </div>
  );

  return (
    <div className="relative h-[580px] w-full overflow-hidden rounded-xl border border-slate-200 bg-[#F4F6FB] shadow-sm">
      <div className="pointer-events-none absolute left-3 top-3 z-10 rounded-lg border border-slate-200 bg-white/90 px-3 py-2 text-[11px] font-mono text-slate-700 shadow-sm backdrop-blur">
        <div className="text-[#2563EB] font-semibold">{roomLabel} · LIVE QUEENS: {liveCount} / 7 · TOOLBOX: $0.00</div>
        <div className="mt-0.5">MATCHED: <strong>{matchedCount}/{totalRecords} ({matchedPct}%)</strong> · SAVED: <strong className="text-emerald-600">-{pctSaved}%</strong> · PENDING: <strong className="text-amber-600">{awaitingApproval}</strong></div>
      </div>

      <div className="absolute right-3 top-3 z-10 flex flex-wrap items-center justify-end gap-1.5 max-w-[68%]">
        {onSelectQueen && (
          <div className="flex items-center gap-1 rounded-lg border border-slate-200 bg-white/95 p-0.5 shadow-sm">
            {(["back_office", "sales_ops", "marketing_ops"] as const).map((qid) => (
              <button
                key={qid}
                onClick={() => onSelectQueen(qid)}
                className={`rounded-md px-2 py-1 text-[11px] font-medium ${
                  selectedQueen === qid ? "bg-blue-600 text-white" : "text-slate-700 hover:bg-slate-100"
                }`}
              >
                {qid === "back_office" ? "Back Office" : qid === "sales_ops" ? "Sales Floor" : "Marketing Studio"}
              </button>
            ))}
          </div>
        )}
        <button
          onClick={() => setMode(mode === "overview" ? "walk" : "overview")}
          className="rounded-lg border border-blue-600 bg-blue-600 px-2.5 py-1 text-xs font-medium text-white shadow-sm hover:bg-blue-700"
        >
          {mode === "overview" ? "Walk In (WASD)" : "Overview Orbit"}
        </button>
        {(Object.keys(ROOM_PRESETS) as RoomKey[]).map((key) => (
          <button
            key={key}
            onClick={() => { setMode("overview"); setRoom(key); }}
            className={`rounded-lg px-2.5 py-1 text-xs font-medium border shadow-sm ${
              room === key ? "bg-slate-900 border-slate-900 text-white" : "bg-white/90 border-slate-200 text-slate-700 hover:bg-slate-50"
            }`}
          >
            {ROOM_PRESETS[key].label}
          </button>
        ))}
      </div>

      {mode === "walk" && nearItem && (
        <div className="pointer-events-none absolute bottom-4 left-1/2 z-10 -translate-x-1/2 rounded-lg bg-[#111827] px-3 py-1.5 text-xs font-mono text-white shadow-lg">
          [E] Talk to {personaOn ? nearItem.persona_name : nearItem.playbook_id}
        </div>
      )}

      <WebGLErrorBoundary fallback={fallbackView}>
        {webglReady ? (
          <Canvas shadows camera={{ position: [15.5, 13.5, 15.5], fov: 33 }}>
        <color attach="background" args={["#F4F6FB"]} />
        <ambientLight intensity={0.85} />
        <directionalLight position={[10, 18, 10]} intensity={1.1} castShadow />

        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow>
          <planeGeometry args={[20, 14]} />
          <meshStandardMaterial color="#FFFFFF" />
        </mesh>

        {/* Pastel Zone Mats */}
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-6.2, 0.01, -0.5]}>
          <planeGeometry args={[5.5, 11]} />
          <meshStandardMaterial color="#EFF6FF" />
        </mesh>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-1.0, 0.01, 0.5]}>
          <planeGeometry args={[4.5, 10]} />
          <meshStandardMaterial color="#FFF7ED" />
        </mesh>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[3.8, 0.01, 2.5]}>
          <planeGeometry args={[4.8, 7.5]} />
          <meshStandardMaterial color="#ECFDF5" />
        </mesh>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[4.5, 0.01, -3.5]}>
          <planeGeometry args={[7.5, 5.5]} />
          <meshStandardMaterial color="#F5F3FF" />
        </mesh>

        {/* Cutaway Back Walls */}
        <mesh position={[0, 1.8, -7]} receiveShadow>
          <boxGeometry args={[20, 3.6, 0.2]} />
          <meshStandardMaterial color="#E2E8F0" />
        </mesh>
        <mesh position={[-10, 1.8, 0]} receiveShadow>
          <boxGeometry args={[0.2, 3.6, 14]} />
          <meshStandardMaterial color="#E2E8F0" />
        </mesh>

        {/* Wall Kanban Board & Pipeline Today Screen */}
        <Html position={[-4.5, 2.1, -6.8]} center distanceFactor={16}>
          <div className="rounded bg-white border border-slate-300 px-3 py-1.5 shadow-sm text-[10px] font-mono text-slate-700 pointer-events-none">
            <div className="font-bold text-slate-900">KANBAN · WORKSPACE</div>
            <div>PARSED: {totalRecords} | MATCHED: {matchedCount} | ASKS: {awaitingApproval}</div>
          </div>
        </Html>
        <Html position={[4.5, 2.1, -6.8]} center distanceFactor={16}>
          <div className="rounded bg-[#0F172A] px-3 py-1.5 shadow-sm text-[10px] font-mono text-white pointer-events-none">
            <div className="text-sky-400 font-bold">PIPELINE TODAY</div>
            <div>{totalRecords} IN · {matchedCount} OK · {awaitingApproval} YES</div>
          </div>
        </Html>

        {/* Animated Data Flow Lines & Moving Pulses */}
        <Line points={flowPath} color="#60A5FA" lineWidth={2} />
        <DataPulse points={flowPath} speed={0.22} offset={0.0} color="#3B82F6" />
        <DataPulse points={flowPath} speed={0.22} offset={0.33} color="#F97316" />
        <DataPulse points={flowPath} speed={0.22} offset={0.66} color="#10B981" />

        {/* Glowing Parsed Vault Cylinder */}
        <group position={[-4.2, 0, 1.2]}>
          <mesh position={[0, 0.65, 0]} castShadow>
            <cylinderGeometry args={[0.65, 0.65, 1.3, 24]} />
            <meshStandardMaterial color="#1D4ED8" emissive="#3B82F6" emissiveIntensity={0.45} />
          </mesh>
          <Html position={[0, 1.75, 0]} center distanceFactor={15}>
            <div className="whitespace-nowrap rounded bg-white/95 border border-slate-200 px-2 py-0.5 text-[10px] font-mono text-slate-800 shadow-sm pointer-events-none">
              Parsed Vault · {totalRecords} records ({fileCount} files)
            </div>
          </Html>
        </group>

        {/* Agent Desks with Running Animations */}
        {pipeline.map((item, idx) => (
          <IsometricDesk
            key={item.playbook_id}
            item={item}
            position={DESK_COORDS[item.playbook_id] ?? [-4, 0, 0]}
            selected={selectedPlaybook === item.playbook_id}
            chairColor={chairColors[item.playbook_id] ?? "#64748B"}
            ask={asks[idx]}
            personaOn={personaOn}
            phaseOffset={idx * 1.4}
            onSelect={() => onSelectPlaybook(item.playbook_id)}
          />
        ))}

        {/* Prominent Animated Shared Brain & Director / Manager */}
        <SharedBrainAndManager awaitingApproval={awaitingApproval} fileCount={fileCount} />

        {/* Frosted Planned Wing Rooms */}
        {PLANNED_ROOMS.map((pr) => (
          <group key={pr.id} position={pr.pos}>
            <mesh position={[0, 0.7, 0]}>
              <boxGeometry args={[3.4, 1.4, 2.8]} />
              <meshStandardMaterial color="#E2E8F0" transparent opacity={0.35} />
            </mesh>
            <Html position={[0, 1.7, 0]} center distanceFactor={16}>
              <div className="whitespace-nowrap rounded bg-white/90 border border-slate-300 px-2 py-0.5 text-[10px] font-mono text-slate-700 shadow-sm pointer-events-none">
                <div className="font-semibold">{pr.label}</div>
                <div className="text-[9px] text-amber-600">PLANNED · NO LIVE TELEMETRY</div>
              </div>
            </Html>
          </group>
        ))}

        {mode === "overview" ? (
          <OrbitControls target={ROOM_PRESETS[room].target} enableDamping />
        ) : (
          <PointerLockControls />
        )}
        <CameraRig mode={mode} room={room} onNearDesk={setNearDesk} onTalkNearest={onSelectPlaybook} />
      </Canvas>
        ) : (
          fallbackView
        )}
      </WebGLErrorBoundary>
    </div>
  );
}
