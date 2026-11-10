"use client";
import React, { useState, useRef, useMemo } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { OrbitControls, Float, Html, ContactShadows } from "@react-three/drei";
import * as THREE from "three";
import {
  Sliders,
  RotateCcw,
  Ruler,
  CheckCircle2,
} from "lucide-react";

// --- 3D HOUSE-SHAPED CAKE BOX IN THREE.JS (SLIDE 74 PROPOSAL) ---

function HouseBox3DMesh({
  progress, // 0 to 100
}: {
  progress: number;
}) {
  const boxGroupRef = useRef<THREE.Group>(null);

  // Unboxing calculations:
  // 1. 0-25%: Ribbon untying & lifting
  const ribbonLift = Math.min(Math.max((progress - 5) / 18, 0), 1);
  const ribbonOpacity = Math.max(1 - ribbonLift * 1.5, 0);

  // 2. 20-65%: Front wall fold-down (acting as an elegant presentation ramp)
  const frontFoldRatio = Math.min(Math.max((progress - 20) / 45, 0), 1);
  const frontFoldAngle = frontFoldRatio * (Math.PI * 0.5); // rotates forward 90 degrees flat onto the table

  // 3. 25-70%: Roof flaps opening outwards like wings
  const roofOpenRatio = Math.min(Math.max((progress - 25) / 45, 0), 1);
  const leftFlapAngle = -roofOpenRatio * (Math.PI * 0.48); // opens outwards left
  const rightFlapAngle = roofOpenRatio * (Math.PI * 0.48); // opens outwards right

  // 4. 45-100%: Sliding cake tray smoothly glides forward onto the front ramp!
  const traySlideRatio = Math.min(Math.max((progress - 45) / 55, 0), 1);
  const trayZ = -0.05 + traySlideRatio * 0.95; // glides forward from inside to outside
  const trayY = -0.84 + traySlideRatio * 0.16; // elevates slightly onto presentation position

  useFrame((state) => {
    if (!boxGroupRef.current) return;
    const t = state.clock.getElapsedTime();
    boxGroupRef.current.position.y = Math.sin(t * 1.0) * 0.025;
  });

  const gableShape = useMemo(() => {
    const s = new THREE.Shape();
    s.moveTo(-1.0, 0);
    s.lineTo(1.0, 0);
    s.lineTo(0, 0.68);
    s.closePath();
    return s;
  }, []);

  const gableGeom = useMemo(() => {
    return new THREE.ExtrudeGeometry(gableShape, {
      depth: 0.04,
      bevelEnabled: false,
    });
  }, [gableShape]);

  return (
    <group ref={boxGroupRef} position={[0, -0.3, 0]}>
      {/* 1. MAIN BOX LOWER BASE (Hộp quà rỗng cao cấp) */}
      <group>
        {/* Đáy hộp */}
        <mesh position={[0, -0.88, 0]} castShadow receiveShadow>
          <boxGeometry args={[2.0, 0.04, 2.0]} />
          <meshStandardMaterial color="#FFAEC9" roughness={0.35} metalness={0.05} />
        </mesh>
        {/* Thành sau */}
        <mesh position={[0, -0.3, -0.98]} castShadow receiveShadow>
          <boxGeometry args={[2.0, 1.2, 0.04]} />
          <meshStandardMaterial color="#FFAEC9" roughness={0.35} metalness={0.05} />
        </mesh>
        {/* Thành trái */}
        <mesh position={[-0.98, -0.3, 0]} castShadow receiveShadow>
          <boxGeometry args={[0.04, 1.2, 1.96]} />
          <meshStandardMaterial color="#FFAEC9" roughness={0.35} metalness={0.05} />
        </mesh>
        {/* Thành phải */}
        <mesh position={[0.98, -0.3, 0]} castShadow receiveShadow>
          <boxGeometry args={[0.04, 1.2, 1.96]} />
          <meshStandardMaterial color="#FFAEC9" roughness={0.35} metalness={0.05} />
        </mesh>
        {/* Vách tam giác sau (Back Gable Wall) */}
        <mesh geometry={gableGeom} position={[0, 0.3, -1.0]} castShadow receiveShadow>
          <meshStandardMaterial color="#FFAEC9" roughness={0.35} />
        </mesh>
      </group>

      {/* 2. FRONT WALL WITH CLEAR ACETATE WINDOW (Hinged at bottom y = -0.88, z = 0.98) */}
      <group position={[0, -0.88, 0.98]} rotation={[frontFoldAngle, 0, 0]}>
        {/* Solid Lower Apron Panel */}
        <mesh position={[0, 0.2, 0]} castShadow receiveShadow>
          <boxGeometry args={[2.0, 0.4, 0.04]} />
          <meshStandardMaterial color="#FFAEC9" roughness={0.35} metalness={0.05} />
        </mesh>

        {/* Gold Foil Logo Stamping on Front Lower Apron */}
        <mesh position={[0, 0.2, 0.025]}>
          <planeGeometry args={[0.85, 0.22]} />
          <meshStandardMaterial
            color="#FFD700"
            metalness={0.9}
            roughness={0.15}
            emissive="#443300"
          />
        </mesh>

        {/* Left Frame Pillar around Window */}
        <mesh position={[-0.82, 0.68, 0]} castShadow receiveShadow>
          <boxGeometry args={[0.36, 0.56, 0.04]} />
          <meshStandardMaterial color="#FFAEC9" roughness={0.35} />
        </mesh>

        {/* Right Frame Pillar around Window */}
        <mesh position={[0.82, 0.68, 0]} castShadow receiveShadow>
          <boxGeometry args={[0.36, 0.56, 0.04]} />
          <meshStandardMaterial color="#FFAEC9" roughness={0.35} />
        </mesh>

        {/* Top Header Beam above Window */}
        <mesh position={[0, 1.08, 0]} castShadow receiveShadow>
          <boxGeometry args={[2.0, 0.24, 0.04]} />
          <meshStandardMaterial color="#FFAEC9" roughness={0.35} />
        </mesh>

        {/* Boutique Awning Striped Eaves (Slide 74 Style) */}
        <mesh position={[0, 0.98, 0.05]} castShadow>
          <boxGeometry args={[1.45, 0.08, 0.1]} />
          <meshStandardMaterial color="#FFFFFF" roughness={0.4} />
        </mesh>

        {/* CLEAR ACETATE WINDOW (Cửa sổ mica trong suốt nhìn thấu chiếc bánh bên trong) */}
        <mesh position={[0, 0.68, 0]}>
          <boxGeometry args={[1.32, 0.56, 0.01]} />
          <meshPhysicalMaterial
            color="#FFFFFF"
            transmission={0.92}
            roughness={0.05}
            ior={1.46}
            transparent
            opacity={0.35}
            clearcoat={1.0}
            clearcoatRoughness={0.03}
          />
        </mesh>

        {/* Window Framing Border Trim */}
        <mesh position={[0, 0.68, 0.02]}>
          <boxGeometry args={[1.36, 0.60, 0.015]} />
          <meshBasicMaterial color="#FFFFFF" wireframe />
        </mesh>

        {/* Front Gable Triangular Wall (Folds down with front wall for 100% open presentation) */}
        <mesh geometry={gableGeom} position={[0, 1.2, -0.02]} castShadow receiveShadow>
          <meshStandardMaterial color="#FFAEC9" roughness={0.35} />
        </mesh>

        {/* Gold Foil Heart Emblem on Front Gable */}
        <mesh position={[0, 1.48, 0.03]}>
          <planeGeometry args={[0.26, 0.26]} />
          <meshStandardMaterial color="#FFD700" metalness={0.9} roughness={0.15} />
        </mesh>
      </group>

      {/* 3. ROOF LEFT FLAP (Hinged along top-left wall edge x = -1.0, y = 0.3) */}
      <group position={[-1.0, 0.3, 0]} rotation={[0, 0, leftFlapAngle]}>
        {/* Sloped Roof Panel */}
        <mesh position={[0.55, 0.38, 0]} rotation={[0, 0, 0.61]} castShadow receiveShadow>
          <boxGeometry args={[1.22, 0.05, 2.0]} />
          <meshPhysicalMaterial color="#FFAEC9" roughness={0.35} clearcoat={0.15} />
        </mesh>
        {/* Arched Die-Cut Carry Handle Half Tab (Slide 74) */}
        <mesh position={[1.05, 0.72, 0]} rotation={[0, 0, 0]} castShadow>
          <boxGeometry args={[0.08, 0.32, 0.8]} />
          <meshStandardMaterial color="#FFAEC9" roughness={0.35} />
        </mesh>
      </group>

      {/* 4. ROOF RIGHT FLAP (Hinged along top-right wall edge x = 1.0, y = 0.3) */}
      <group position={[1.0, 0.3, 0]} rotation={[0, 0, rightFlapAngle]}>
        {/* Sloped Roof Panel */}
        <mesh position={[-0.55, 0.38, 0]} rotation={[0, 0, -0.61]} castShadow receiveShadow>
          <boxGeometry args={[1.22, 0.05, 2.0]} />
          <meshPhysicalMaterial color="#FFAEC9" roughness={0.35} clearcoat={0.15} />
        </mesh>
        {/* Arched Die-Cut Carry Handle Half Tab (Slide 74) */}
        <mesh position={[-1.05, 0.72, 0]} rotation={[0, 0, 0]} castShadow>
          <boxGeometry args={[0.08, 0.32, 0.8]} />
          <meshStandardMaterial color="#FFAEC9" roughness={0.35} />
        </mesh>
      </group>

      {/* 5. INNER SLIDING TRAY & SURPRISE SIGNATURE ARTISAN CAKE */}
      <group position={[0, trayY, trayZ]}>
        {/* Scalloped Ivory Presentation Tray */}
        <mesh castShadow receiveShadow position={[0, 0, 0]}>
          <boxGeometry args={[1.72, 0.06, 1.72]} />
          <meshStandardMaterial color="#FFFDF7" roughness={0.4} />
        </mesh>
        {/* Gold Tray Edge Rim */}
        <mesh position={[0, 0.035, 0]}>
          <boxGeometry args={[1.74, 0.015, 1.74]} />
          <meshStandardMaterial color="#FFD700" metalness={0.8} roughness={0.2} />
        </mesh>

        {/* Front Satin Ribbon Pull Tag */}
        <mesh position={[0, 0.04, 0.88]}>
          <boxGeometry args={[0.38, 0.03, 0.12]} />
          <meshPhysicalMaterial color="#A0C4FF" roughness={0.3} sheen={1} />
        </mesh>

        {/* Golden Wishes Enamel Pin resting gracefully on front ribbon tag */}
        <group position={[0, 0.08, 0.88]} rotation={[-0.1, 0, 0]}>
          <mesh castShadow>
            <cylinderGeometry args={[0.09, 0.09, 0.015, 24]} />
            <meshStandardMaterial color="#FFDF00" metalness={0.95} roughness={0.15} />
          </mesh>
          <mesh position={[0, 0.01, 0]}>
            <cylinderGeometry args={[0.075, 0.075, 0.006, 24]} />
            <meshPhysicalMaterial color="#FFFDF7" roughness={0.1} clearcoat={0.8} />
          </mesh>
          <mesh position={[0, 0.015, 0]}>
            <boxGeometry args={[0.04, 0.005, 0.04]} />
            <meshPhysicalMaterial color="#FF3366" roughness={0.2} />
          </mesh>
        </group>

        {/* Signature Artisan Celebration Cake */}
        <group position={[0, 0.03, 0]}>
          {/* Main Cake Body (Cotton Candy Pink with SSS) */}
          <mesh position={[0, 0.28, 0]} castShadow receiveShadow>
            <cylinderGeometry args={[0.55, 0.58, 0.52, 36]} />
            <meshPhysicalMaterial
              color="#FFAEC9"
              roughness={0.28}
              clearcoat={0.35}
              clearcoatRoughness={0.3}
              sheen={0.65}
              sheenRoughness={0.4}
              sheenColor={new THREE.Color("#FFF5EA")}
              transmission={0.06}
              thickness={0.5}
            />
          </mesh>

          {/* Top Lambeth Shell Cream Piping Ring (16 Shell Rosettes) */}
          <group position={[0, 0.54, 0]}>
            {Array.from({ length: 16 }).map((_, i) => {
              const a = (i / 16) * Math.PI * 2;
              return (
                <mesh
                  key={`top-cream-${i}`}
                  position={[Math.cos(a) * 0.52, 0, Math.sin(a) * 0.52]}
                  rotation={[0, -a, 0]}
                  castShadow
                >
                  <sphereGeometry args={[0.045, 12, 12]} />
                  <meshPhysicalMaterial color="#FFFDF7" roughness={0.22} clearcoat={0.4} />
                </mesh>
              );
            })}
          </group>

          {/* Bottom Rim Cream Border (16 Shell Rosettes) */}
          <group position={[0, 0.04, 0]}>
            {Array.from({ length: 16 }).map((_, i) => {
              const a = (i / 16) * Math.PI * 2;
              return (
                <mesh
                  key={`bot-cream-${i}`}
                  position={[Math.cos(a) * 0.56, 0, Math.sin(a) * 0.56]}
                  castShadow
                >
                  <sphereGeometry args={[0.038, 10, 10]} />
                  <meshPhysicalMaterial color="#FFFDF7" roughness={0.25} />
                </mesh>
              );
            })}
          </group>

          {/* Glossy Ruby Maraschino Cherry on Top */}
          <group position={[0, 0.62, 0]}>
            <mesh castShadow>
              <sphereGeometry args={[0.13, 24, 24]} />
              <meshPhysicalMaterial
                color="#E6194B"
                roughness={0.05}
                clearcoat={1.0}
                clearcoatRoughness={0.03}
                transmission={0.25}
                ior={1.48}
                attenuationColor={new THREE.Color("#4A0010")}
              />
            </mesh>
            {/* Curved Green Stem */}
            <mesh position={[0.02, 0.12, 0]} rotation={[0, 0, -0.3]}>
              <cylinderGeometry args={[0.007, 0.007, 0.15, 8]} />
              <meshStandardMaterial color="#5C8001" roughness={0.4} />
            </mesh>
          </group>

          {/* Sliced Strawberry Accent on Top */}
          <mesh position={[0.22, 0.56, 0.16]} rotation={[0.4, 0.2, 0]} castShadow>
            <coneGeometry args={[0.09, 0.15, 16]} />
            <meshPhysicalMaterial color="#E6194B" roughness={0.2} clearcoat={0.6} />
          </mesh>
        </group>
      </group>

      {/* 6. SATIN RIBBON BOW ON ROOFTOP (Nơ lụa satin xanh) */}
      {ribbonOpacity > 0.01 && (
        <group position={[0, 1.08 + ribbonLift * 1.5, 0]}>
          {/* Bow loops */}
          <mesh rotation={[0, 0, 0.3]} castShadow>
            <torusGeometry args={[0.26, 0.06, 16, 24]} />
            <meshStandardMaterial
              color="#A0C4FF"
              roughness={0.25}
              transparent
              opacity={ribbonOpacity}
            />
          </mesh>
          <mesh rotation={[0, 0, -0.3]} castShadow>
            <torusGeometry args={[0.26, 0.06, 16, 24]} />
            <meshStandardMaterial
              color="#A0C4FF"
              roughness={0.25}
              transparent
              opacity={ribbonOpacity}
            />
          </mesh>
          {/* Ribbon center knot */}
          <mesh castShadow>
            <sphereGeometry args={[0.09, 16, 16]} />
            <meshStandardMaterial
              color="#FFD700"
              metalness={0.8}
              roughness={0.2}
              transparent
              opacity={ribbonOpacity}
            />
          </mesh>
        </group>
      )}

      {/* Floating 3D State Annotation Callout */}
      <Html position={[0, 1.85, 0]} center>
        <div className="bg-white/95 backdrop-blur-md px-3.5 py-1.5 rounded-full border border-wishes-pink shadow-md text-[10px] font-bold text-wishes-chocolate whitespace-nowrap">
          {progress > 85
            ? "🎉 Khay bánh trượt ra hoàn toàn & Enamel Pin lộ diện!"
            : progress > 50
            ? "📖 Mái vòm & cửa sổ mở góc 90°..."
            : progress > 20
            ? "🎀 Dải ruy-băng lụa đã được tháo nút"
            : "📦 Cửa sổ kính mica: Nhìn thấu chiếc bánh bên trong"}
        </div>
      </Html>
    </group>
  );
}

// --- MAIN PACKAGING UNBOXING COMPONENT ---

import { useInView } from "./common/useInView";

export default function PackagingUnboxing() {
  const [sectionRef, isInView, hasEntered] = useInView<HTMLElement>({ rootMargin: "300px 0px" });
  const [unboxingProgress, setUnboxingProgress] = useState<number>(35); // 0 to 100%

  return (
    <section ref={sectionRef} id="packaging" className="relative w-full py-24 px-6 max-w-7xl mx-auto">
      {/* Section Header */}
      <div className="text-center max-w-3xl mx-auto mb-14">
        <span className="text-xs uppercase font-bold tracking-widest text-wishes-cherry px-3 py-1 rounded-full bg-wishes-pink/30 inline-block mb-3">
          3D Packaging Unboxing
        </span>
        <h2 className="text-4xl sm:text-5xl font-serif-swash font-bold text-wishes-chocolate">
          Bao Bì 3D
        </h2>
        <p className="mt-3 text-xs sm:text-sm text-wishes-chocolate/75 font-sans">
          Mô hình 3D thực thụ của Hộp Bánh Ngôi Nhà
        </p>
      </div>

      {/* --- 3D WEBGL BOX UNBOXING STAGE --- */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
        <div className="lg:col-span-7 relative w-full aspect-square sm:aspect-[4/3] rounded-3xl glass-panel shadow-dreamy border border-white/80 overflow-hidden flex flex-col justify-between p-4">
            {/* Top Indicator */}
            <div className="flex items-center justify-between z-10">
              <span className="px-3 py-1 rounded-full bg-white/80 text-[10px] font-bold text-wishes-chocolate shadow-sm flex items-center gap-1.5">
                <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
                <span>360° Interactive Box Turntable</span>
              </span>
              <button
                onClick={() => setUnboxingProgress(unboxingProgress === 100 ? 0 : 100)}
                className="px-3 py-1 rounded-full bg-white/85 text-[10px] font-bold text-wishes-chocolate shadow-sm hover:bg-white flex items-center gap-1"
              >
                <RotateCcw className="w-3 h-3 text-wishes-cherry" />
                <span>{unboxingProgress === 100 ? "Đóng Hộp Lại" : "Mở Bung Hết"}</span>
              </button>
            </div>

            {/* Three.js Canvas Container */}
            <div className="absolute inset-0 z-0">
              {hasEntered ? (
                <Canvas
                  shadows
                  camera={{ position: [0, 2.5, 4.8], fov: 42 }}
                  frameloop={isInView ? "always" : "never"}
                  dpr={[1, 1.15]}
                  gl={{ antialias: true, alpha: true, powerPreference: "high-performance" }}
                >
                  <ambientLight intensity={0.75} color="#FFFDF5" />
                  <directionalLight
                    position={[4, 8, 5]}
                    intensity={1.8}
                    color="#FFF9F0"
                    castShadow
                    shadow-mapSize-width={512}
                    shadow-mapSize-height={512}
                  />
                  <pointLight position={[-4, 4, 3]} intensity={0.8} color="#FFE5EC" />
                  <pointLight position={[0, 4, -4]} intensity={1.2} color="#FFAEC9" />

                  <ContactShadows
                    frames={1}
                    resolution={512}
                    position={[0, -1.22, 0]}
                    opacity={0.45}
                    scale={6.5}
                    blur={2.0}
                    far={4}
                    color="#4A2E1B"
                  />

                  <HouseBox3DMesh progress={unboxingProgress} />

                  <OrbitControls
                    enableZoom={true}
                    enableDamping={true}
                    dampingFactor={0.06}
                    minDistance={3.2}
                    maxDistance={7}
                    maxPolarAngle={Math.PI / 2 + 0.1}
                  />
                </Canvas>
              ) : (
                <div className="w-full h-full flex flex-col items-center justify-center text-wishes-chocolate/50">
                  <div className="w-10 h-10 border-2 border-wishes-pink border-t-wishes-cherry rounded-full animate-spin mb-3" />
                  <p className="text-xs font-serif-swash">Khởi tạo 3D Bao Bì...</p>
                </div>
              )}
            </div>

            {/* Bottom Spec Tag */}
            <div className="flex items-center justify-between z-10">
              <div className="px-3 py-1 rounded-full bg-white/80 text-[10px] font-bold text-wishes-chocolate shadow-sm flex items-center gap-1.5">
                <Ruler className="w-3 h-3 text-wishes-cherry" />
                <span>220 × 220 × 250 mm | Giấy Ivory 350gsm</span>
              </div>
            </div>
          </div>

          {/* Unboxing Slider & Milestones (5 Cols) */}
          <div className="lg:col-span-5 flex flex-col gap-6">
            <div className="p-6 sm:p-8 rounded-3xl glass-panel border border-white/80 shadow-pastel">
              <h3 className="text-xl font-serif-swash font-bold text-wishes-chocolate mb-2 flex items-center gap-2">
                <Sliders className="w-5 h-5 text-wishes-cherry" />
                <span>Thanh Điều Khiển Mở Hộp</span>
              </h3>
              <p className="text-xs text-wishes-chocolate/75 mb-6">
                Kéo thanh trượt để trải nghiệm từng giai đoạn bóc tách cấu trúc bao bì Origami:
              </p>

              {/* Progress Slider */}
              <div className="space-y-2 mb-8">
                <div className="flex justify-between text-xs font-bold text-wishes-chocolate">
                  <span>Tiến trình Unboxing</span>
                  <span className="text-wishes-cherry">{unboxingProgress}%</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="100"
                  value={unboxingProgress}
                  onChange={(e) => setUnboxingProgress(Number(e.target.value))}
                  className="w-full h-2.5 bg-wishes-pink/30 rounded-lg appearance-none cursor-pointer accent-wishes-cherry"
                />
              </div>

              {/* Step by Step Milestones */}
              <div className="space-y-3">
                <div
                  onClick={() => setUnboxingProgress(25)}
                  className={`p-3 rounded-2xl border transition-all cursor-pointer flex items-center gap-3 ${
                    unboxingProgress >= 25
                      ? "bg-wishes-pink/20 border-wishes-pink text-wishes-chocolate font-bold"
                      : "bg-white/40 border-transparent text-wishes-chocolate/50"
                  }`}
                >
                  <div
                    className={`w-6 h-6 rounded-full flex items-center justify-center text-xs ${
                      unboxingProgress >= 25
                        ? "bg-wishes-cherry text-white"
                        : "bg-black/10 text-black/40"
                    }`}
                  >
                    1
                  </div>
                  <div className="text-xs">
                    <div>Tháo Ruy-băng Lụa Satin</div>
                    <div className="text-[10px] font-normal opacity-75">Nơ lụa xanh tuột nút bay lên</div>
                  </div>
                </div>

                <div
                  onClick={() => setUnboxingProgress(65)}
                  className={`p-3 rounded-2xl border transition-all cursor-pointer flex items-center gap-3 ${
                    unboxingProgress >= 65
                      ? "bg-wishes-pink/20 border-wishes-pink text-wishes-chocolate font-bold"
                      : "bg-white/40 border-transparent text-wishes-chocolate/50"
                  }`}
                >
                  <div
                    className={`w-6 h-6 rounded-full flex items-center justify-center text-xs ${
                      unboxingProgress >= 65
                        ? "bg-wishes-cherry text-white"
                        : "bg-black/10 text-black/40"
                    }`}
                  >
                    2
                  </div>
                  <div className="text-xs">
                    <div>Mở Tung Cửa Vòm & Mái Nhà</div>
                    <div className="text-[10px] font-normal opacity-75">Cửa sổ kính hạ xuống & 2 cánh mái hé mở 90°</div>
                  </div>
                </div>

                <div
                  onClick={() => setUnboxingProgress(100)}
                  className={`p-3 rounded-2xl border transition-all cursor-pointer flex items-center gap-3 ${
                    unboxingProgress >= 100
                      ? "bg-wishes-pink/20 border-wishes-pink text-wishes-chocolate font-bold"
                      : "bg-white/40 border-transparent text-wishes-chocolate/50"
                  }`}
                >
                  <div
                    className={`w-6 h-6 rounded-full flex items-center justify-center text-xs ${
                      unboxingProgress >= 100
                        ? "bg-wishes-cherry text-white"
                        : "bg-black/10 text-black/40"
                    }`}
                  >
                    3
                  </div>
                  <div className="text-xs">
                    <div>Khay Bánh Trượt Ra Sân Khấu</div>
                    <div className="text-[10px] font-normal opacity-75">Bánh sinh nhật & Enamel Pin lộ diện hoàn toàn</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
    </section>
  );
}
