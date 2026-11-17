"use client";

import React, { Suspense, useEffect, useMemo, useRef, useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { Canvas, useFrame } from "@react-three/fiber";
import { ContactShadows, Environment, Float, Html, OrbitControls, useGLTF } from "@react-three/drei";
import * as THREE from "three";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import confetti from "canvas-confetti";
import { ArrowRight, Mic, Sparkles as LucideSparkles, Volume2 } from "lucide-react";
import {
  WishesCakeIcon,
  WishesCandleIcon,
  WishesCherryIcon,
  WishesForkIcon,
  WishesHouseBoxIcon,
  WishesHouseStarIcon,
  WishesRibbonBowIcon,
  WishesStarIcon,
} from "@/components/icons/WishesIcons";

if (typeof window !== "undefined") {
  gsap.registerPlugin(ScrollTrigger);
}

const MASCOT_MODELS = [
  {
    id: "cat",
    name: "Mèo Ngầu Y2K",
    role: "The Cool Trendsetter",
    color: "#ED3995",
    url: "/models/v2/mascot-cat-y2k.glb",
    pos: [-1.18, 0.15, 0.22] as [number, number, number],
    rotY: 0.34,
  },
  {
    id: "puppy",
    name: "Cún Nơ Xanh",
    role: "The Loyal Bestie",
    color: "#5ECAE7",
    url: "/models/v2/mascot-puppy-bow.glb",
    pos: [-0.38, 0.15, 0.56] as [number, number, number],
    rotY: 0.12,
  },
  {
    id: "bunny",
    name: "Thỏ Kem Dâu",
    role: "The Sweet Dreamer",
    color: "#E188B7",
    url: "/models/v2/mascot-bunny-cream.glb",
    pos: [0.42, 0.15, 0.54] as [number, number, number],
    rotY: -0.14,
  },
  {
    id: "bear",
    name: "Gấu Chăn Ấm",
    role: "The Cozy Hugger",
    color: "#CBDB2C",
    url: "/models/v2/mascot-bear-blanket.glb",
    pos: [1.18, 0.15, 0.2] as [number, number, number],
    rotY: -0.34,
  },
];

function NormalizedGLBMesh({
  url,
  targetSize = 1.2,
  position = [0, 0, 0],
  rotation = [0, 0, 0],
  highlighted = false,
}: {
  url: string;
  targetSize?: number;
  position?: [number, number, number];
  rotation?: [number, number, number];
  highlighted?: boolean;
}) {
  const { scene } = useGLTF(url);
  const groupRef = useRef<THREE.Group>(null);

  const normalized = useMemo(() => {
    const clone = scene.clone(true);
    const box = new THREE.Box3().setFromObject(clone);
    const size = new THREE.Vector3();
    const center = new THREE.Vector3();
    box.getSize(size);
    box.getCenter(center);
    const maxDim = Math.max(size.x, size.y, size.z, 0.001);
    const scale = targetSize / maxDim;
    clone.position.set(-center.x * scale, -box.min.y * scale, -center.z * scale);
    clone.scale.setScalar(scale);
    clone.traverse((child) => {
      if ((child as THREE.Mesh).isMesh) {
        const mesh = child as THREE.Mesh;
        mesh.castShadow = true;
        mesh.receiveShadow = true;
      }
    });
    return clone;
  }, [scene, targetSize]);

  useFrame((_, delta) => {
    if (groupRef.current && highlighted) {
      groupRef.current.rotation.y += delta * 0.65;
    }
  });

  return (
    <group ref={groupRef} position={position} rotation={rotation}>
      <primitive object={normalized} />
    </group>
  );
}

/**
 * Procedural Gingham Table + 4 Hunyuan 3D Animal Party Mascots (Chapter 01)
 */
function AnimalPartyStage({
  visibleWeight,
  selectedMascot,
}: {
  visibleWeight: number;
  selectedMascot: string;
}) {
  const groupRef = useRef<THREE.Group>(null);

  const ginghamTex = useMemo(() => {
    if (typeof document === "undefined") return null;
    const c = document.createElement("canvas");
    c.width = 256;
    c.height = 256;
    const ctx = c.getContext("2d");
    if (ctx) {
      ctx.fillStyle = "#FFFFFF";
      ctx.fillRect(0, 0, 256, 256);
      ctx.fillStyle = "rgba(237, 57, 149, 0.22)";
      for (let i = 0; i < 8; i++) {
        if (i % 2 === 0) {
          ctx.fillRect(i * 32, 0, 32, 256);
          ctx.fillRect(0, i * 32, 256, 32);
        }
      }
    }
    const t = new THREE.CanvasTexture(c);
    t.wrapS = THREE.RepeatWrapping;
    t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(4, 4);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, []);

  useFrame(() => {
    if (!groupRef.current) return;
    groupRef.current.visible = visibleWeight > 0.02;
    const s = THREE.MathUtils.lerp(0.75, 1, visibleWeight);
    groupRef.current.scale.setScalar(s);
    groupRef.current.position.y = (1 - visibleWeight) * 1.4 - 0.55;
  });

  return (
    <group ref={groupRef}>
      {/* Pastel Gingham Picnic Table Disc */}
      <mesh position={[0, -0.06, 0.35]} receiveShadow>
        <cylinderGeometry args={[2.55, 2.68, 0.12, 64]} />
        <meshStandardMaterial map={ginghamTex || undefined} roughness={0.68} />
      </mesh>
      <mesh position={[0, -0.15, 0.35]}>
        <cylinderGeometry args={[2.62, 2.45, 0.08, 64]} />
        <meshStandardMaterial color="#FFF3E8" roughness={0.5} />
      </mesh>

      {/* Miniature Toyhouse Backdrop Arch */}
      <group position={[0, 0.92, -0.85]}>
        <mesh castShadow receiveShadow>
          <boxGeometry args={[2.2, 1.75, 0.22]} />
          <meshStandardMaterial color="#FFF9F5" roughness={0.45} />
        </mesh>
        {/* Star-shaped Roof */}
        <mesh position={[0, 1.05, 0.02]} rotation={[0, 0, 0]} castShadow>
          <coneGeometry args={[1.55, 0.82, 4]} />
          <meshStandardMaterial color="#ED3995" roughness={0.35} />
        </mesh>
        {/* Sky Blue Toyhouse Arched Door */}
        <mesh position={[0, -0.22, 0.12]}>
          <boxGeometry args={[0.72, 1.05, 0.04]} />
          <meshStandardMaterial color="#5ECAE7" roughness={0.35} />
        </mesh>
      </group>

      {/* 4 Hunyuan 3D PBR Animal Party Mascots */}
      {MASCOT_MODELS.map((m) => {
        const isFocus = selectedMascot === m.id;
        return (
          <Float
            key={m.id}
            speed={isFocus ? 2.4 : 1.4}
            rotationIntensity={0.08}
            floatIntensity={isFocus ? 0.18 : 0.08}
          >
            <NormalizedGLBMesh
              url={m.url}
              targetSize={isFocus ? 1.18 : 0.96}
              position={[m.pos[0], isFocus ? m.pos[1] + 0.12 : m.pos[1], isFocus ? m.pos[2] + 0.25 : m.pos[2]]}
              rotation={[0, m.rotY, 0]}
              highlighted={isFocus}
            />
          </Float>
        );
      })}
    </group>
  );
}

/**
 * Hero Celebration Cake (.glb) + Candle Wish Ritual + Zero-Gravity Ingredient Ballet + Toyhouse Box (Chapters 02 - 04)
 */
function PastryBalletStage({
  scrollProgressRef,
  candleLit,
  forkBiteActive,
}: {
  scrollProgressRef: React.MutableRefObject<number>;
  candleLit: boolean;
  forkBiteActive: boolean;
}) {
  const rootRef = useRef<THREE.Group>(null);
  const heroCakeRef = useRef<THREE.Group>(null);
  const anatomyRef = useRef<THREE.Group>(null);
  const layerRefs = useRef<(THREE.Group | null)[]>([]);
  const forkRef = useRef<THREE.Group>(null);
  const boxGroupRef = useRef<THREE.Group>(null);
  const roofFlapRef = useRef<THREE.Group>(null);
  const flameRef = useRef<THREE.Mesh>(null);

  useFrame((state, delta) => {
    const p = scrollProgressRef.current; // 0..1 across entire 4-chapter track
    // Chapter windows:
    // Ch1: 0.00 - 0.24
    // Ch2 (Make A Wish): 0.22 - 0.50
    // Ch3 (Ingredient Ballet): 0.48 - 0.76
    // Ch4 (Take The Wish Home Box): 0.74 - 1.00

    if (!rootRef.current) return;
    const active = p > 0.18;
    rootRef.current.visible = active;
    if (!active) return;

    // 1. Hero Hunyuan 3D Signature Cake (Visible in Ch2 and glides into Box in Ch4)
    if (heroCakeRef.current) {
      const ch2Weight = THREE.MathUtils.smoothstep(p, 0.18, 0.28) * (1 - THREE.MathUtils.smoothstep(p, 0.46, 0.54));
      const ch4Weight = THREE.MathUtils.smoothstep(p, 0.74, 0.83);
      const vis = Math.max(ch2Weight, ch4Weight);
      heroCakeRef.current.visible = vis > 0.02;
      const scale = ch4Weight > 0.1 ? THREE.MathUtils.lerp(1.0, 0.68, ch4Weight) : THREE.MathUtils.lerp(0.6, 1.05, ch2Weight);
      heroCakeRef.current.scale.setScalar(scale);
      heroCakeRef.current.rotation.y += delta * 0.45;
      heroCakeRef.current.position.y = ch4Weight > 0.1 ? THREE.MathUtils.lerp(0.45, -0.35, ch4Weight) : -0.45;
    }

    // Candle Flame pulse
    if (flameRef.current) {
      flameRef.current.visible = candleLit && p >= 0.18 && p <= 0.52;
      const pulse = 1 + Math.sin(state.clock.elapsedTime * 10) * 0.12;
      flameRef.current.scale.set(pulse, pulse * 1.15, pulse);
    }

    // 2. Chapter 03: Zero-Gravity 5-Layer Separated Pastry Ballet
    if (anatomyRef.current) {
      const ch3Weight =
        THREE.MathUtils.smoothstep(p, 0.46, 0.56) * (1 - THREE.MathUtils.smoothstep(p, 0.73, 0.81));
      anatomyRef.current.visible = ch3Weight > 0.02;
      anatomyRef.current.rotation.y = state.clock.elapsedTime * 0.28;

      const baseHeights = [-0.95, -0.48, 0.0, 0.48, 0.98];
      layerRefs.current.forEach((layer, idx) => {
        if (!layer) return;
        const targetY = baseHeights[idx] * ch3Weight;
        layer.position.y = THREE.MathUtils.lerp(layer.position.y, targetY, 0.12);
      });

      if (forkRef.current) {
        const targetX = forkBiteActive ? 0.82 : 1.75;
        const targetY = forkBiteActive ? 0.42 : 0.68;
        forkRef.current.position.x = THREE.MathUtils.lerp(forkRef.current.position.x, targetX, 0.1);
        forkRef.current.position.y = THREE.MathUtils.lerp(forkRef.current.position.y, targetY, 0.1);
        forkRef.current.rotation.z = THREE.MathUtils.lerp(
          forkRef.current.rotation.z,
          forkBiteActive ? 0.32 : 0.55,
          0.1
        );
      }
    }

    // 3. Chapter 04: Toyhouse (L) Box Unfolding -> Closing around the Cake
    if (boxGroupRef.current) {
      const ch4 = THREE.MathUtils.smoothstep(p, 0.73, 0.84);
      boxGroupRef.current.visible = ch4 > 0.02;
      boxGroupRef.current.position.y = THREE.MathUtils.lerp(-1.8, -0.55, ch4);
      boxGroupRef.current.rotation.y = THREE.MathUtils.lerp(-0.5, 0.38, THREE.MathUtils.smoothstep(p, 0.75, 0.96));

      if (roofFlapRef.current) {
        // Closes roof smoothly as user finishes Chapter 04
        const closeProgress = THREE.MathUtils.smoothstep(p, 0.84, 0.96);
        roofFlapRef.current.rotation.x = THREE.MathUtils.lerp(-1.25, 0, closeProgress);
      }
    }
  });

  return (
    <group ref={rootRef}>
      {/* Hero Signature Celebration Cake (.glb) */}
      <group ref={heroCakeRef} position={[0, -0.45, 0]}>
        <mesh position={[0, -0.06, 0]} receiveShadow>
          <cylinderGeometry args={[1.45, 1.55, 0.1, 64]} />
          <meshStandardMaterial color="#FFFDF9" roughness={0.25} metalness={0.05} />
        </mesh>
        <NormalizedGLBMesh url="/models/v2/hero-signature-cake.glb" targetSize={2.05} position={[0, 0, 0]} />

        {/* Birthday Wish Candle on Top */}
        <group position={[0, 1.38, 0]}>
          <mesh castShadow>
            <cylinderGeometry args={[0.04, 0.04, 0.42, 20]} />
            <meshStandardMaterial color="#5ECAE7" roughness={0.3} />
          </mesh>
          <mesh ref={flameRef} position={[0, 0.28, 0]}>
            <coneGeometry args={[0.065, 0.18, 16]} />
            <meshBasicMaterial color="#FAF076" />
          </mesh>
        </group>
      </group>

      {/* Chapter 03: Separated 5-Layer Haute Patisserie Anatomy */}
      <group ref={anatomyRef} visible={false}>
        {/* L1: Almond Feuilletine Praline Base */}
        <group ref={(el) => { layerRefs.current[0] = el; }}>
          <mesh castShadow receiveShadow>
            <cylinderGeometry args={[1.25, 1.25, 0.14, 64]} />
            <meshStandardMaterial color="#B67B43" roughness={0.78} />
          </mesh>
        </group>

        {/* L2: Madagascar Vanilla Genoise Sponge */}
        <group ref={(el) => { layerRefs.current[1] = el; }}>
          <mesh castShadow receiveShadow>
            <cylinderGeometry args={[1.24, 1.24, 0.28, 64]} />
            <meshStandardMaterial color="#F7E4AE" roughness={0.72} />
          </mesh>
        </group>

        {/* L3: Wild Da Lat Strawberry Compote Gelee */}
        <group ref={(el) => { layerRefs.current[2] = el; }}>
          <mesh castShadow receiveShadow>
            <cylinderGeometry args={[1.18, 1.18, 0.16, 64]} />
            <meshPhysicalMaterial
              color="#D91E5B"
              roughness={0.08}
              clearcoat={1}
              transmission={0.25}
              thickness={0.8}
            />
          </mesh>
        </group>

        {/* L4: Echire AOP Mascarpone Whipped Cream */}
        <group ref={(el) => { layerRefs.current[3] = el; }}>
          <mesh castShadow receiveShadow>
            <cylinderGeometry args={[1.25, 1.25, 0.26, 64]} />
            <meshStandardMaterial color="#FFFDF7" roughness={0.32} />
          </mesh>
        </group>

        {/* L5: Pink Lambeth Piping Ring & Ruby Cherries */}
        <group ref={(el) => { layerRefs.current[4] = el; }}>
          <mesh castShadow>
            <torusGeometry args={[1.12, 0.11, 24, 64]} />
            <meshStandardMaterial color="#ED3995" roughness={0.35} />
          </mesh>
          {[0, 1, 2, 3, 4, 5].map((i) => {
            const ang = (i / 6) * Math.PI * 2;
            return (
              <mesh key={i} position={[Math.cos(ang) * 0.85, 0.14, Math.sin(ang) * 0.85]} castShadow>
                <sphereGeometry args={[0.11, 24, 24]} />
                <meshPhysicalMaterial color="#B8002E" roughness={0.06} clearcoat={1} />
              </mesh>
            );
          })}
        </group>

        {/* Playful Pastel Dessert Fork ("Cu an di, dung ngai lam hong no") */}
        <group ref={forkRef} position={[1.75, 0.68, 0.2]} rotation={[0, 0, 0.55]}>
          <mesh castShadow>
            <boxGeometry args={[0.95, 0.04, 0.1]} />
            <meshStandardMaterial color="#5ECAE7" roughness={0.25} metalness={0.15} />
          </mesh>
          {[-0.035, 0, 0.035].map((zOff, idx) => (
            <mesh key={idx} position={[-0.56, 0, zOff]} castShadow>
              <boxGeometry args={[0.24, 0.03, 0.018]} />
              <meshStandardMaterial color="#FAF076" roughness={0.2} metalness={0.3} />
            </mesh>
          ))}
        </group>
      </group>

      {/* Chapter 04: Toyhouse (L) Signature Box */}
      <group ref={boxGroupRef} visible={false}>
        {/* Base & 4 Toyhouse Walls */}
        <mesh position={[0, -0.02, 0]} receiveShadow>
          <boxGeometry args={[1.9, 0.06, 1.9]} />
          <meshStandardMaterial color="#EFB7E4" roughness={0.5} />
        </mesh>
        {/* Back, Left, Right White Toyhouse Walls */}
        <mesh position={[0, 0.72, -0.93]} castShadow>
          <boxGeometry args={[1.9, 1.45, 0.04]} />
          <meshStandardMaterial color="#FFFFFF" roughness={0.42} />
        </mesh>
        <mesh position={[-0.93, 0.72, 0]} castShadow>
          <boxGeometry args={[0.04, 1.45, 1.9]} />
          <meshStandardMaterial color="#FFFFFF" roughness={0.42} />
        </mesh>
        <mesh position={[0.93, 0.72, 0]} castShadow>
          <boxGeometry args={[0.04, 1.45, 1.9]} />
          <meshStandardMaterial color="#FFFFFF" roughness={0.42} />
        </mesh>
        {/* Front Semi-Translucent Display Window Wall with Sky Blue Trim */}
        <mesh position={[0, 0.72, 0.93]}>
          <boxGeometry args={[1.9, 1.45, 0.03]} />
          <meshPhysicalMaterial color="#5ECAE7" transparent opacity={0.28} roughness={0.1} />
        </mesh>
        {/* Articulated Hot Magenta #ED3995 Gable Roof */}
        <group ref={roofFlapRef} position={[0, 1.45, -0.93]}>
          <mesh position={[0, 0.36, 0.93]} rotation={[0, Math.PI / 4, 0]} castShadow>
            <coneGeometry args={[1.42, 0.74, 4]} />
            <meshStandardMaterial color="#ED3995" roughness={0.36} />
          </mesh>
        </group>
      </group>
    </group>
  );
}

export default function ToyhouseScrollytelling() {
  const containerRef = useRef<HTMLDivElement>(null);
  const scrollProgressRef = useRef<number>(0);
  const [activeChapter, setActiveChapter] = useState<number>(1);
  const [railVisible, setRailVisible] = useState<boolean>(true);
  const [chapter1Weight, setChapter1Weight] = useState<number>(1);
  const [selectedMascot, setSelectedMascot] = useState<string>("cat");
  const [candleLit, setCandleLit] = useState<boolean>(true);
  const [wishMessage, setWishMessage] = useState<string>("");
  const [wishGranted, setWishGranted] = useState<boolean>(false);
  const [micListening, setMicListening] = useState<boolean>(false);
  const [forkBiteActive, setForkBiteActive] = useState<boolean>(false);

  // GSAP ScrollTrigger Scrubbing with prefers-reduced-motion safety
  useEffect(() => {
    if (!containerRef.current) return;

    const ctx = gsap.context(() => {
      const mm = gsap.matchMedia();

      mm.add("(prefers-reduced-motion: no-preference)", () => {
        ScrollTrigger.create({
          trigger: containerRef.current,
          start: "top top",
          end: "bottom bottom",
          scrub: 0.6,
          onToggle: (self) => {
            setRailVisible(self.isActive);
          },
          onLeave: () => setRailVisible(false),
          onEnterBack: () => setRailVisible(true),
          onUpdate: (self) => {
            const p = self.progress;
            scrollProgressRef.current = p;
            const ch1 = 1 - THREE.MathUtils.smoothstep(p, 0.16, 0.26);
            setChapter1Weight(ch1);

            if (p < 0.25) setActiveChapter(1);
            else if (p < 0.52) setActiveChapter(2);
            else if (p < 0.77) setActiveChapter(3);
            else setActiveChapter(4);
          },
        });

        // Subtle kinetic scrub on chapter headings
        gsap.utils.toArray<HTMLElement>("[data-chapter-reveal]").forEach((el) => {
          gsap.fromTo(
            el,
            { y: 36, opacity: 0.25 },
            {
              y: 0,
              opacity: 1,
              ease: "power2.out",
              scrollTrigger: {
                trigger: el,
                start: "top 82%",
                end: "top 38%",
                scrub: true,
              },
            }
          );
        });
      });

      mm.add("(prefers-reduced-motion: reduce)", () => {
        scrollProgressRef.current = 0;
        setChapter1Weight(1);
      });
    }, containerRef);

    return () => ctx.revert();
  }, []);

  const extinguishAndGrantWish = () => {
    setCandleLit(false);
    setWishGranted(true);
    confetti({
      particleCount: 65,
      spread: 68,
      origin: { y: 0.58 },
      colors: ["#ED3995", "#5ECAE7", "#FAF076", "#CBDB2C", "#FFFFFF"],
    });
  };

  // Optional Web Audio Microphone Blow Detection for Chapter 02
  const startMicBlowListener = async () => {
    if (micListening || typeof navigator === "undefined" || !navigator.mediaDevices) return;
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      setMicListening(true);
      const audioCtx = new AudioContext();
      const source = audioCtx.createMediaStreamSource(stream);
      const analyser = audioCtx.createAnalyser();
      analyser.fftSize = 256;
      source.connect(analyser);
      const data = new Uint8Array(analyser.frequencyBinCount);

      let frames = 0;
      const checkBlow = () => {
        analyser.getByteFrequencyData(data);
        const avg = data.slice(0, 24).reduce((a, b) => a + b, 0) / 24;
        frames += 1;
        if (avg > 88) {
          stream.getTracks().forEach((t) => t.stop());
          audioCtx.close();
          setMicListening(false);
          extinguishAndGrantWish();
          return;
        }
        if (frames < 360) {
          requestAnimationFrame(checkBlow);
        } else {
          stream.getTracks().forEach((t) => t.stop());
          audioCtx.close();
          setMicListening(false);
        }
      };
      requestAnimationFrame(checkBlow);
    } catch {
      extinguishAndGrantWish();
    }
  };

  const chapters = [
    { num: "01", label: "Ngôi Nhà Nhỏ", id: "story" },
    { num: "02", label: "Gửi Điều Ước", id: "wish" },
    { num: "03", label: "Vũ Điệu Vị Giác", id: "ballet" },
    { num: "04", label: "Gói Trọn Mang Về", id: "unbox" },
  ];

  return (
    <div ref={containerRef} className="relative bg-[#FFF9F5] text-[#544013]">
      {/* Right-Edge Minimalist Architectural Chapter Rail (01 - 04) */}
      <aside
        aria-label="Điều hướng chương"
        className={`hidden xl:flex fixed right-5 top-1/2 -translate-y-1/2 z-30 flex-col items-end gap-2.5 p-2.5 rounded-2xl bg-[#FFF9F5]/85 backdrop-blur-xs border border-[#544013]/10 transition-opacity duration-300 ${
          railVisible ? "opacity-100" : "opacity-0 pointer-events-none"
        }`}
      >
        {chapters.map((ch, idx) => {
          const isAct = activeChapter === idx + 1;
          return (
            <a
              key={ch.num}
              href={`#${ch.id}`}
              className="group flex items-center gap-2.5 text-right py-1"
            >
              <span
                className={`text-[10px] uppercase tracking-[0.18em] font-bold transition-all ${
                  isAct
                    ? "text-[#ED3995] opacity-100 translate-x-0"
                    : "text-[#544013]/45 opacity-0 group-hover:opacity-100 translate-x-1"
                }`}
              >
                {ch.label}
              </span>
              <span
                className={`font-mono text-[11px] font-black transition-colors ${
                  isAct ? "text-[#ED3995]" : "text-[#544013]/40 group-hover:text-[#544013]"
                }`}
              >
                {ch.num}
              </span>
              <span
                className={`h-[1.5px] transition-all duration-300 ${
                  isAct ? "w-7 bg-[#ED3995]" : "w-3 bg-[#544013]/20 group-hover:w-5"
                }`}
              />
            </a>
          );
        })}
      </aside>

      {/* Persistent Spatial 3D Stage (Sticky Viewport Canvas — 65% Clean Negative Space) */}
      <div className="sticky top-0 h-screen w-full pointer-events-none z-10 overflow-hidden">
        <div className="w-full h-full lg:w-[58%] lg:ml-auto pointer-events-auto">
          <Canvas
            shadows
            dpr={[1, 1.75]}
            camera={{ position: [0, 1.15, 5.85], fov: 36 }}
            gl={{ antialias: true, alpha: true }}
          >
            <ambientLight intensity={0.95} color="#FFF9F5" />
            <directionalLight
              position={[4, 7, 5]}
              intensity={1.55}
              color="#FFFDF8"
              castShadow
              shadow-mapSize-width={1024}
              shadow-mapSize-height={1024}
            />
            <directionalLight position={[-4, 3, -2]} intensity={0.55} color="#E188B7" />
            <pointLight position={[0, 2.5, 2.5]} intensity={0.45} color="#5ECAE7" />

            <Suspense
              fallback={
                <Html center>
                  <div className="px-4 py-2 rounded-full bg-white/90 border border-[#ED3995]/20 text-[11px] font-bold text-[#544013] whitespace-nowrap">
                    Đang mở Ngôi Nhà Bánh 3D...
                  </div>
                </Html>
              }
            >
              <Environment preset="studio" />
              <AnimalPartyStage visibleWeight={chapter1Weight} selectedMascot={selectedMascot} />
              <PastryBalletStage
                scrollProgressRef={scrollProgressRef}
                candleLit={candleLit}
                forkBiteActive={forkBiteActive}
              />
              <ContactShadows
                position={[0, -0.72, 0]}
                opacity={0.26}
                scale={8.5}
                blur={2.4}
                far={4}
                color="#544013"
              />
            </Suspense>

            <OrbitControls
              enableZoom={false}
              enablePan={false}
              minPolarAngle={Math.PI / 3.2}
              maxPolarAngle={Math.PI / 2.05}
            />
          </Canvas>
        </div>
      </div>

      {/* Scrolling Editorial Narrative Overlay (-mt-[100vh] aligns cleanly with sticky 3D stage) */}
      <div className="relative z-20 -mt-[100vh] pointer-events-none">
        {/* ═══════════════════════════════════════════════════════════════
            CHAPTER 01: WELCOME HOME — THE LITTLE TOY HOUSE & ANIMAL PARTY
           ═══════════════════════════════════════════════════════════════ */}
        <section
          id="story"
          className="min-h-screen max-w-7xl mx-auto px-4 sm:px-6 lg:px-10 pt-32 sm:pt-36 pb-20 flex flex-col justify-center"
        >
          <div className="max-w-xl pointer-events-auto" data-chapter-reveal>
            {/* Safe Margin Below Fixed Navbar (Zero Collision Guarantee) */}
            <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white border border-[#ED3995]/20 shadow-xs mb-6">
              <WishesHouseStarIcon size={15} className="text-[#ED3995]" />
              <span className="text-[10.5px] font-black uppercase tracking-[0.18em] text-[#544013]">
                01 • THE LITTLE TOY HOUSE
              </span>
              <span className="px-2 py-0.5 rounded-full bg-[#ED3995] text-white text-[9.5px] font-black tracking-wider">
                EST. 2026 • SÀI GÒN
              </span>
            </div>

            <h1 className="text-4xl sm:text-5xl lg:text-[58px] font-black text-[#544013] font-display leading-[1.06] tracking-tight">
              Ngôi Nhà Nhỏ
              <span className="block text-[#ED3995] font-serif-swash font-normal mt-1">
                Nơi Điều Ước Hóa Vị Ngọt.
              </span>
            </h1>

            <p className="mt-5 text-sm sm:text-base text-[#544013]/75 leading-relaxed max-w-lg font-sans">
              Chào mừng bạn bước vào <strong>The Little Toy House</strong> tại 28 Thảo Điền — nơi 4 người bạn linh thú <strong>Animal Party</strong> quây quần bên bàn tiệc kẻ caro Gingham, nâng niu từng mẻ bánh bơ Pháp Échiré nướng tươi mỗi sớm.
            </p>

            {/* Interactive 4-Mascot Hunyuan 3D Selector */}
            <div className="mt-7">
              <p className="text-[10px] font-black uppercase tracking-[0.2em] text-[#544013]/50 mb-2.5">
                CHẠM CHỌN NHÂN VẬT 3D TRÊN BÀN TIỆC (HUNYUAN PBR)
              </p>
              <div className="flex flex-wrap gap-2">
                {MASCOT_MODELS.map((m) => {
                  const active = selectedMascot === m.id;
                  return (
                    <button
                      key={m.id}
                      type="button"
                      onClick={() => setSelectedMascot(m.id)}
                      className={`px-3.5 py-2 rounded-full text-xs font-bold transition-all flex items-center gap-1.5 border ${
                        active
                          ? "bg-[#544013] text-[#FFF9F5] border-[#544013] shadow-sm"
                          : "bg-white/90 text-[#544013]/80 border-[#544013]/12 hover:border-[#ED3995]"
                      }`}
                    >
                      <span
                        className="w-2 h-2 rounded-full shrink-0"
                        style={{ backgroundColor: m.color }}
                      />
                      <span>{m.name}</span>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Clean Editorial Primary Actions */}
            <div className="mt-8 flex flex-wrap items-center gap-3.5">
              <a
                href="#menu"
                className="px-6 py-3.5 rounded-full bg-[#ED3995] hover:bg-[#d62880] text-white text-xs sm:text-sm font-black inline-flex items-center gap-2 shadow-[0_10px_28px_rgba(237,57,149,0.28)] transition-all hover:-translate-y-0.5"
              >
                <WishesStarIcon size={15} className="text-[#FAF076]" />
                <span>Khám Phá 42 Tuyệt Tác</span>
                <ArrowRight className="w-4 h-4" />
              </a>

              <Link
                href="/cake-lab"
                prefetch={false}
                className="px-6 py-3.5 rounded-full bg-white hover:bg-[#5ECAE7] text-[#544013] hover:text-white border border-[#544013]/15 hover:border-[#5ECAE7] text-xs sm:text-sm font-bold inline-flex items-center gap-2 transition-all"
              >
                <WishesCakeIcon size={16} />
                <span>Tự Thiết Kế Bánh 3D</span>
              </Link>
            </div>

            {/* LCP High-Priority Boutique Miniature Card (Mobile & Editorial Anchor) */}
            <div className="mt-9 flex items-center gap-4 p-3 rounded-2xl bg-white/85 border border-[#544013]/10 max-w-md backdrop-blur-xs">
              <div className="relative w-16 h-16 rounded-xl overflow-hidden shrink-0 border border-[#544013]/10">
                <Image
                  src="/assets/v2-studio/toyhouse-storefront.png"
                  alt="Wishes Toyhouse Patisserie Storefront"
                  fill
                  priority
                  fetchPriority="high"
                  sizes="64px"
                  className="object-cover"
                />
              </div>
              <div className="min-w-0">
                <p className="text-[10px] font-black uppercase tracking-[0.16em] text-[#ED3995]">
                  70% PRODUCT • 20% WORLD • 10% MAGIC
                </p>
                <p className="text-xs font-bold text-[#544013] leading-snug mt-0.5">
                  Cuộn nhẹ xuống để thắp nến điều ước &amp; khám phá giải phẫu 5 tầng bánh không trọng lực.
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* ═══════════════════════════════════════════════════════════════
            CHAPTER 02: MAKE A WISH — KINETIC POSTER & CANDLE RITUAL
           ═══════════════════════════════════════════════════════════════ */}
        <section
          id="wish"
          className="min-h-screen max-w-7xl mx-auto px-4 sm:px-6 lg:px-10 py-24 flex flex-col justify-center relative"
        >
          {/* Giant Kinetic Editorial Watermark Typography (Inspired by POUR / PLAY) */}
          <div
            aria-hidden="true"
            className="hidden lg:block absolute left-8 top-1/2 -translate-y-1/2 text-[120px] xl:text-[152px] font-black font-display leading-[0.86] tracking-tighter text-[#ED3995]/[0.055] select-none pointer-events-none"
          >
            MAKE A
            <br />
            WISH.
          </div>

          <div className="max-w-lg pointer-events-auto relative z-10" data-chapter-reveal>
            <div className="inline-flex items-center gap-2 text-[11px] font-black uppercase tracking-[0.22em] text-[#ED3995] mb-3">
              <WishesCandleIcon size={16} className="text-[#ED3995]" />
              <span>02 • NGHI THỨC ĐIỀU ƯỚC</span>
            </div>

            <h2 className="text-3xl sm:text-4xl lg:text-5xl font-black text-[#544013] font-display leading-[1.1]">
              Mỗi Chiếc Bánh Là Một Lời Chúc Được Thắp Sáng.
            </h2>

            <p className="mt-4 text-sm sm:text-base text-[#544013]/75 leading-relaxed font-sans">
              Trước khi cắt bánh, hãy gửi một điều ước nhỏ. Bạn có thể nhập lời ước nguyện và chạm thổi tắt ngọn nến 3D — hoặc thổi nhẹ trực tiếp vào micro để pháo giấy ngôi sao bung nở.
            </p>

            {/* Minimalist Wish Input & Dual-Action Trigger (No nested card clutter) */}
            <div className="mt-6 space-y-3">
              <input
                type="text"
                maxLength={60}
                value={wishMessage}
                onChange={(e) => setWishMessage(e.target.value)}
                placeholder="Nhập điều ước của bạn hôm nay..."
                className="w-full px-4 py-3 rounded-2xl bg-white border border-[#544013]/15 text-xs sm:text-sm font-bold text-[#544013] placeholder:text-[#544013]/35 focus:border-[#ED3995] focus:outline-none"
              />

              <div className="flex flex-wrap items-center gap-2.5">
                {candleLit ? (
                  <>
                    <button
                      type="button"
                      onClick={extinguishAndGrantWish}
                      className="px-5 py-3 rounded-full bg-[#ED3995] hover:bg-[#d62880] text-white text-xs font-black inline-flex items-center gap-2 shadow-sm transition-all"
                    >
                      <WishesStarIcon size={14} className="text-[#FAF076]" />
                      <span>Thổi Nến &amp; Gửi Điều Ước</span>
                    </button>
                    <button
                      type="button"
                      onClick={startMicBlowListener}
                      className="px-4 py-3 rounded-full bg-white border border-[#5ECAE7]/60 hover:bg-[#5ECAE7] text-[#544013] hover:text-white text-xs font-bold inline-flex items-center gap-1.5 transition-all"
                    >
                      <Mic className="w-3.5 h-3.5" />
                      <span>{micListening ? "Đang lắng nghe hơi thổi..." : "Thổi qua Micro"}</span>
                    </button>
                  </>
                ) : (
                  <button
                    type="button"
                    onClick={() => {
                      setCandleLit(true);
                      setWishGranted(false);
                    }}
                    className="px-5 py-3 rounded-full bg-[#FAF076] text-[#544013] text-xs font-black inline-flex items-center gap-2 transition-all"
                  >
                    <WishesCandleIcon size={15} className="text-[#ED3995]" />
                    <span>Thắp sáng lại ngọn nến 3D</span>
                  </button>
                )}
              </div>

              {wishGranted && (
                <p className="text-xs font-bold text-[#ED3995] pt-1">
                  Điều ước {wishMessage ? `“${wishMessage}”` : "ngọt ngào của bạn"} đã được cất giữ trong Ngôi Nhà Nhỏ Wishes!
                </p>
              )}
            </div>

            {/* Three Clean Architectural Flavor Callout Pills */}
            <div className="mt-8 pt-6 border-t border-[#544013]/10 grid grid-cols-3 gap-4">
              <div>
                <span className="text-[10px] font-mono font-bold text-[#ED3995] block">01 / FRUIT</span>
                <span className="text-xs font-bold text-[#544013] mt-0.5 block">Dâu Đà Lạt Hái Sớm</span>
              </div>
              <div>
                <span className="text-[10px] font-mono font-bold text-[#5ECAE7] block">02 / BUTTER</span>
                <span className="text-xs font-bold text-[#544013] mt-0.5 block">Bơ Pháp Échiré AOP</span>
              </div>
              <div>
                <span className="text-[10px] font-mono font-bold text-[#8FA312] block">03 / VANILLA</span>
                <span className="text-xs font-bold text-[#544013] mt-0.5 block">Vani Quả Madagascar</span>
              </div>
            </div>
          </div>
        </section>

        {/* ═══════════════════════════════════════════════════════════════
            CHAPTER 03: TAKE A BITE — ZERO-GRAVITY INGREDIENT BALLET (ROSSO)
           ═══════════════════════════════════════════════════════════════ */}
        <section
          id="ballet"
          className="min-h-screen max-w-7xl mx-auto px-4 sm:px-6 lg:px-10 py-24 flex flex-col justify-center relative"
        >
          <div className="max-w-lg pointer-events-auto relative z-10" data-chapter-reveal>
            <div className="inline-flex items-center gap-2 text-[11px] font-black uppercase tracking-[0.22em] text-[#5ECAE7] mb-3">
              <WishesCherryIcon size={16} className="text-[#ED3995]" />
              <span>03 • THE INGREDIENT BALLET</span>
            </div>

            <h2 className="text-3xl sm:text-4xl lg:text-5xl font-black text-[#544013] font-display leading-[1.1]">
              Cứ Ăn Đi, Đừng Ngại Làm Hỏng Nó.
            </h2>

            <p className="mt-4 text-sm sm:text-base text-[#544013]/75 leading-relaxed font-sans">
              Một chiếc bánh đẹp đến mấy cũng chỉ trọn vẹn sứ mệnh khi được chạm nĩa sẻ chia. Khi bạn cuộn trang, 5 tầng nguyên liệu tách mở giữa không trung để lộ tỷ lệ chuẩn xác tới từng milimet của xưởng bánh Pháp.
            </p>

            {/* Razor-Thin 1px Hairline Layer Anatomy Callout List */}
            <div className="mt-7 space-y-3.5">
              {[
                {
                  code: "L5 • CROWN",
                  title: "Ren Sò Wilton #21 & Cherry Ruby Đọng Sương",
                  spec: "15mm • Kem bơ đánh bông lạnh",
                  accent: "#ED3995",
                },
                {
                  code: "L4 • CHANTILLY",
                  title: "Mascarpone Ý & Kem Tươi 38% Béo Nguyên Bản",
                  spec: "25mm • Tan ngay ở 37°C",
                  accent: "#5ECAE7",
                },
                {
                  code: "L3 • COMPOTE",
                  title: "Mứt Dâu Tây Đà Lạt Nấu Chậm Đường Phèn",
                  spec: "12mm • Cân bằng vị chua thanh pH 3.4",
                  accent: "#D91E5B",
                },
                {
                  code: "L2 • GÉNOISE",
                  title: "Cốt Bông Lan Vani Madagascar Nướng 165°C",
                  spec: "35mm • Đàn hồi mềm mọng như mây",
                  accent: "#C59B27",
                },
                {
                  code: "L1 • CRUNCH",
                  title: "Đế Bánh Quy Bơ Nâu & Hạnh Nhân Feuilletine",
                  spec: "10mm • Giòn rụm tương phản xúc giác",
                  accent: "#544013",
                },
              ].map((layer) => (
                <div key={layer.code} className="flex items-center gap-3 group">
                  <span
                    className="font-mono text-[10px] font-black w-28 shrink-0"
                    style={{ color: layer.accent }}
                  >
                    {layer.code}
                  </span>
                  {/* 1px Architectural Hairline Callout */}
                  <svg className="w-10 h-3 shrink-0 overflow-visible" aria-hidden="true">
                    <line
                      x1="0"
                      y1="6"
                      x2="36"
                      y2="6"
                      stroke="#544013"
                      strokeOpacity="0.28"
                      strokeWidth="1"
                    />
                    <circle cx="37" cy="6" r="2" fill={layer.accent} />
                  </svg>
                  <div className="min-w-0">
                    <p className="text-xs font-bold text-[#544013] leading-snug">{layer.title}</p>
                    <p className="text-[10.5px] text-[#544013]/55">{layer.spec}</p>
                  </div>
                </div>
              ))}
            </div>

            {/* Interactive Pastel Fork Trigger */}
            <div className="mt-7">
              <button
                type="button"
                onClick={() => setForkBiteActive((v) => !v)}
                className={`px-5 py-3 rounded-full text-xs font-black inline-flex items-center gap-2 transition-all border ${
                  forkBiteActive
                    ? "bg-[#544013] text-[#FFF9F5] border-[#544013]"
                    : "bg-white text-[#544013] border-[#544013]/20 hover:border-[#ED3995] hover:text-[#ED3995]"
                }`}
              >
                <WishesForkIcon size={15} />
                <span>
                  {forkBiteActive
                    ? "Rút nĩa ra xem lại cấu trúc 5 tầng"
                    : "Chạm Nĩa Pastel Thử Lớp Kem Bơ 3D"}
                </span>
              </button>
            </div>
          </div>
        </section>

        {/* ═══════════════════════════════════════════════════════════════
            CHAPTER 04: TAKE THE WISH HOME — PACKAGING & 3D ATELIER GATEWAY
           ═══════════════════════════════════════════════════════════════ */}
        <section
          id="unbox"
          className="min-h-screen max-w-7xl mx-auto px-4 sm:px-6 lg:px-10 py-24 flex flex-col justify-center"
        >
          <div className="max-w-xl pointer-events-auto" data-chapter-reveal>
            <div className="inline-flex items-center gap-2 text-[11px] font-black uppercase tracking-[0.22em] text-[#ED3995] mb-3">
              <WishesHouseBoxIcon size={16} className="text-[#ED3995]" />
              <span>04 • TAKE THE WISH HOME</span>
            </div>

            <h2 className="text-3xl sm:text-4xl lg:text-5xl font-black text-[#544013] font-display leading-[1.1]">
              Gói Trọn Điều Ước Trong Ngôi Nhà Nhỏ Mang Về.
            </h2>

            <p className="mt-4 text-sm sm:text-base text-[#544013]/75 leading-relaxed font-sans">
              Chiếc bánh lướt nhẹ vào hộp <strong>Toyhouse Size (L)</strong> với mái ngói hồng <code>#ED3995</code>, ô cửa sổ mắt nháy tinh nghịch và 5 món quà lưu niệm thủ công (khăn trải bàn Gingham, muỗng linh thú, nến sao, dĩa sứ &amp; brochure gấp zíc-zắc).
            </p>

            {/* Clean Architectural Gateway Links to Standalone /cake-lab and /packaging */}
            <div className="mt-8 grid grid-cols-1 sm:grid-cols-2 gap-4">
              <Link
                href="/cake-lab"
                prefetch={false}
                className="group p-5 rounded-3xl bg-white border border-[#544013]/12 hover:border-[#ED3995] transition-all shadow-xs hover:shadow-md flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between text-[#ED3995] mb-3">
                    <WishesCakeIcon size={22} />
                    <span className="font-mono text-[10px] font-black uppercase tracking-wider">
                      ROUTE /CAKE-LAB
                    </span>
                  </div>
                  <h3 className="text-base font-black text-[#544013] font-display group-hover:text-[#ED3995] transition-colors">
                    Xưởng Tạo Bánh 3D
                  </h3>
                  <p className="mt-1 text-xs text-[#544013]/65 leading-relaxed">
                    Tùy biến cốt bánh, đui kem Lambeth, viết chữ tay &amp; xuất bản vẽ kỹ thuật 1:1 cho thợ bánh.
                  </p>
                </div>
                <span className="mt-4 inline-flex items-center gap-1.5 text-xs font-black text-[#ED3995]">
                  <span>Mở Xưởng 3D</span>
                  <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-1 transition-transform" />
                </span>
              </Link>

              <Link
                href="/packaging"
                prefetch={false}
                className="group p-5 rounded-3xl bg-white border border-[#544013]/12 hover:border-[#5ECAE7] transition-all shadow-xs hover:shadow-md flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between text-[#5ECAE7] mb-3">
                    <WishesHouseBoxIcon size={22} />
                    <span className="font-mono text-[10px] font-black uppercase tracking-wider text-[#544013]/60">
                      ROUTE /PACKAGING
                    </span>
                  </div>
                  <h3 className="text-base font-black text-[#544013] font-display group-hover:text-[#5ECAE7] transition-colors">
                    Thế Giới Bao Bì 3D
                  </h3>
                  <p className="mt-1 text-xs text-[#544013]/65 leading-relaxed">
                    Mở hộp tương tác 360° trọn bộ Size L, M, S, túi XS, túi trong quai xanh cốm &amp; 5 quà tặng.
                  </p>
                </div>
                <span className="mt-4 inline-flex items-center gap-1.5 text-xs font-black text-[#544013] group-hover:text-[#5ECAE7] transition-colors">
                  <span>Trải Nghiệm Mở Hộp</span>
                  <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-1 transition-transform" />
                </span>
              </Link>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}

// Preload primary Hunyuan 3D models in background
useGLTF.preload("/models/v2/hero-signature-cake.glb");
useGLTF.preload("/models/v2/mascot-cat-y2k.glb");
useGLTF.preload("/models/v2/mascot-puppy-bow.glb");
useGLTF.preload("/models/v2/mascot-bunny-cream.glb");
useGLTF.preload("/models/v2/mascot-bear-blanket.glb");
