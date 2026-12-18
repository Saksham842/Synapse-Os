"use client";

import { useEffect, useRef, useState } from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { Html, OrbitControls, PointerLockControls } from "@react-three/drei";
import * as THREE from "three";

export type OfficePipelineItem = {
  playbook_id: string;
  persona_name: string;
  doing_now: string;
  paused: boolean;
  reputation_ema: number;
  cost_usd: number;
};

type Office3DProps = {
  pipeline: OfficePipelineItem[];
  selectedPlaybook: string;
  onSelectPlaybook: (id: string) => void;
  awaitingApproval: number;
  fileCount: number;
  matchedPct: number;
  pctSaved: number;
  personaOn: boolean;
};

type RoomKey = "overview" | "finance" | "manager" | "vault";

const ROOM_PRESETS: Record<RoomKey, { pos: [number, number, number]; target: [number, number, number]; label: string }> = {
  overview: { pos: [0, 12, 14], target: [0, 0, 0], label: "Overview" },
  finance: { pos: [-6, 4.5, 6.5], target: [-6, 0.8, 0], label: "Finance Room" },
  manager: { pos: [5.5, 4.5, 2.5], target: [5.5, 0.8, -3], label: "Manager Office" },
  vault: { pos: [5.5, 4.5, 9.5], target: [5.5, 1.0, 4], label: "Second Brain Vault" },
};

const DESK_COORDS: Record<string, [number, number, number]> = {
  receipt_scanner: [-8.2, 0, -2.5],
  expense_reconciler: [-6.0, 0, 0.5],
  bank_reconciliation: [-3.8, 0, 3.2],
};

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

function AgentDesk({
  item,
  position,
  selected,
  awaitingApproval,
  personaOn,
  onSelect,
}: {
  item: OfficePipelineItem;
  position: [number, number, number];
  selected: boolean;
  awaitingApproval: number;
  personaOn: boolean;
  onSelect: () => void;
}) {
  const ringColor = item.paused ? "#EF4444" : awaitingApproval > 0 && item.playbook_id === "expense_reconciler" ? "#F59E0B" : "#10B981";
  const label = personaOn ? item.persona_name : item.playbook_id;

  return (
    <group position={position} onClick={(e) => { e.stopPropagation(); onSelect(); }}>
      {/* Desk */}
      <mesh position={[0, 0.45, 0]} castShadow receiveShadow>
        <boxGeometry args={[1.8, 0.1, 1.0]} />
        <meshStandardMaterial color={selected ? "#24324D" : "#1D2432"} />
      </mesh>
      {/* Monitor */}
      <mesh position={[0, 0.85, -0.25]}>
        <boxGeometry args={[0.9, 0.55, 0.06]} />
        <meshStandardMaterial color="#0B0D12" emissive="#5B8DEF" emissiveIntensity={selected ? 0.5 : 0.2} />
      </mesh>
      {/* Low-poly Avatar */}
      <mesh position={[0, 0.85, 0.45]}>
        <capsuleGeometry args={[0.22, 0.45, 4, 8]} />
        <meshStandardMaterial color="#5B8DEF" />
      </mesh>
      {/* Live Status Ring */}
      <mesh position={[0, 0.03, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <ringGeometry args={[1.05, 1.22, 32]} />
        <meshBasicMaterial color={ringColor} />
      </mesh>
      <Html position={[0, 1.6, 0]} center distanceFactor={12}>
        <div className="whitespace-nowrap rounded bg-[#0B0D12]/90 border border-slate-700 px-2 py-0.5 text-[10px] font-mono text-slate-200 pointer-events-none">
          {label} · $0.00
        </div>
      </Html>
    </group>
  );
}

export default function Office3D({
  pipeline,
  selectedPlaybook,
  onSelectPlaybook,
  awaitingApproval,
  fileCount,
  matchedPct,
  pctSaved,
  personaOn,
}: Office3DProps) {
  const [mode, setMode] = useState<"overview" | "walk">("overview");
  const [room, setRoom] = useState<RoomKey>("overview");
  const [nearDesk, setNearDesk] = useState<string | null>(null);

  const nearItem = pipeline.find((p) => p.playbook_id === nearDesk);

  return (
    <div className="relative h-[560px] w-full overflow-hidden rounded-lg border border-slate-800 bg-[#0B0D12]">
      {/* Top-Left Translucent Telemetry HUD */}
      <div className="pointer-events-none absolute left-3 top-3 z-10 rounded border border-slate-800 bg-[#0B0D12]/80 px-3 py-2 text-[11px] font-mono backdrop-blur">
        <div className="text-[#5B8DEF] font-semibold">LIVE TELEMETRY</div>
        <div className="mt-1 text-emerald-300">BATCH MATCHED: {matchedPct}%</div>
        <div className="text-slate-300">$0.00 toolbox/ steps</div>
        <div className="text-emerald-400">USD SAVED (-{pctSaved}% v2 synthetic)</div>
      </div>

      {/* Top-Right Camera & Room-Jump Pills */}
      <div className="absolute right-3 top-3 z-10 flex flex-wrap items-center justify-end gap-1.5">
        <button
          onClick={() => setMode(mode === "overview" ? "walk" : "overview")}
          className="rounded border border-[#5B8DEF] bg-[#13161D]/90 px-2.5 py-1 text-xs font-medium text-white hover:bg-[#5B8DEF]/30"
        >
          {mode === "overview" ? "Walk In (WASD)" : "Overview Orbit"}
        </button>
        {(Object.keys(ROOM_PRESETS) as RoomKey[]).map((key) => (
          <button
            key={key}
            onClick={() => { setMode("overview"); setRoom(key); }}
            className={`rounded px-2.5 py-1 text-xs font-medium border ${room === key ? "bg-[#5B8DEF] border-[#5B8DEF] text-white" : "bg-[#13161D]/90 border-slate-700 text-slate-300"}`}
          >
            {ROOM_PRESETS[key].label}
          </button>
        ))}
      </div>

      {/* Walk-In [E] Talk Prompt */}
      {mode === "walk" && nearItem && (
        <div className="pointer-events-none absolute bottom-4 left-1/2 z-10 -translate-x-1/2 rounded border border-[#5B8DEF] bg-[#0B0D12]/90 px-3 py-1.5 text-xs font-mono text-white">
          [E] Talk to {personaOn ? nearItem.persona_name : nearItem.playbook_id}
        </div>
      )}

      <Canvas shadows camera={{ position: [0, 12, 14], fov: 50 }}>
        <color attach="background" args={["#0B0D12"]} />
        <ambientLight intensity={0.6} />
        <directionalLight position={[8, 14, 8]} intensity={1.1} castShadow />

        {/* Floorplan Slab */}
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow>
          <planeGeometry args={[24, 16]} />
          <meshStandardMaterial color="#13161D" />
        </mesh>
        <gridHelper args={[24, 24, "#1E293B", "#161B26"]} position={[0, 0.01, 0]} />

        {/* Room Dividers (Glass Low-Poly Walls) */}
        <mesh position={[-0.5, 1, 0]}>
          <boxGeometry args={[0.12, 2, 14]} />
          <meshStandardMaterial color="#1E293B" transparent opacity={0.55} />
        </mesh>
        <mesh position={[5.5, 1, 0.5]}>
          <boxGeometry args={[10, 2, 0.12]} />
          <meshStandardMaterial color="#1E293B" transparent opacity={0.55} />
        </mesh>

        {/* Finance Room */}
        <Html position={[-6, 2.6, -5.5]} center distanceFactor={14}>
          <div className="rounded bg-[#13161D]/90 border border-slate-700 px-2 py-0.5 text-[11px] font-mono text-slate-300 pointer-events-none">
            FINANCE ROOM
          </div>
        </Html>
        {pipeline.map((item) => (
          <AgentDesk
            key={item.playbook_id}
            item={item}
            position={DESK_COORDS[item.playbook_id] ?? [-6, 0, 0]}
            selected={selectedPlaybook === item.playbook_id}
            awaitingApproval={awaitingApproval}
            personaOn={personaOn}
            onSelect={() => onSelectPlaybook(item.playbook_id)}
          />
        ))}

        {/* Manager Office */}
        <group position={[5.5, 0, -3]}>
          <mesh position={[0, 0.45, 0]}>
            <boxGeometry args={[2.4, 0.1, 1.2]} />
            <meshStandardMaterial color="#1F2937" />
          </mesh>
          <mesh position={[0, 0.9, 0.6]}>
            <capsuleGeometry args={[0.25, 0.5, 4, 8]} />
            <meshStandardMaterial color="#F59E0B" />
          </mesh>
          <Html position={[0, 2.0, 0]} center distanceFactor={12}>
            <div className="whitespace-nowrap rounded border border-amber-500/60 bg-[#0B0D12]/90 px-2.5 py-1 text-[11px] font-mono text-amber-300 pointer-events-none">
              YOU · APPROVER — Waiting on you: {awaitingApproval}
            </div>
          </Html>
        </group>

        {/* Second Brain Vault */}
        <group position={[5.5, 0, 4]}>
          {[-1.5, 0, 1.5].map((xOff, idx) => (
            <mesh key={idx} position={[xOff, 1.0, 0]}>
              <boxGeometry args={[0.9, 2.0, 0.6]} />
              <meshStandardMaterial color="#162033" emissive="#5B8DEF" emissiveIntensity={0.35} />
            </mesh>
          ))}
          <Html position={[0, 2.4, 0]} center distanceFactor={12}>
            <div className="whitespace-nowrap rounded border border-[#5B8DEF]/60 bg-[#0B0D12]/90 px-2.5 py-1 text-[11px] font-mono text-sky-300 pointer-events-none">
              SECOND BRAIN VAULT · {fileCount} workspace files
            </div>
          </Html>
        </group>

        {mode === "overview" ? (
          <OrbitControls target={ROOM_PRESETS[room].target} enableDamping />
        ) : (
          <PointerLockControls />
        )}
        <CameraRig mode={mode} room={room} onNearDesk={setNearDesk} onTalkNearest={onSelectPlaybook} />
      </Canvas>
    </div>
  );
}
