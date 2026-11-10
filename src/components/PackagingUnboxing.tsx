"use client";
import React, { useState, useRef, useMemo } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { OrbitControls, Html, ContactShadows } from "@react-three/drei";
import * as THREE from "three";
import {
  Sliders,
  RotateCcw,
  Ruler,
  CheckCircle2,
  Sparkles,
  ExternalLink,
} from "lucide-react";
import { useInView } from "./common/useInView";

// --- 3D HOUSE-SHAPED CAKE BOX IN THREE.JS (BOUTIQUE HOUSE BOX) ---

// Brand Colors from 30%.pptx Guidelines (Slide 25-26 & Slide 74)
const COLOR_SKY_BLUE = "#5ECAE7";      // Wall color (Primary Sky Blue)
const COLOR_MAGENTA = "#ED3995";       // Roof & Ribbon (Primary Magenta)
const COLOR_ROSE_ROOF = "#FFAEC9";     // Soft Pink / Gable Roof Flaps
const COLOR_STAR_YELLOW = "#FAF076";   // Star Yellow / Gold Emblems
const COLOR_GOLD = "#FFD700";          // Luxury Gold Foil Hot Stamping
const COLOR_VELVET_CREAM = "#FFF9F5";  // Interior Velvet Cream
const COLOR_CHOCOLATE = "#544013";     // Foundation Base
const COLOR_WHITE = "#FFFFFF";         // Architectural Arched Window Framing
const COLOR_MINT = "#75C7A1";          // Scalloped Pasture Eaves

function useHouseBoxTextures() {
  return useMemo(() => {
    if (typeof document === "undefined") {
      return { starTexture: null, roofTexture: null };
    }

    // 1. Interior Star Wallpaper Texture (White Velvet with Magenta Stars from dieline hộp_size_s_mặt trong10x12.png)
    const starCanvas = document.createElement("canvas");
    starCanvas.width = 512;
    starCanvas.height = 512;
    const sCtx = starCanvas.getContext("2d");
    if (sCtx) {
      sCtx.fillStyle = "#FFF9F5";
      sCtx.fillRect(0, 0, 512, 512);
      sCtx.fillStyle = "#ED3995";
      const drawStar = (cx: number, cy: number, r: number) => {
        sCtx.beginPath();
        for (let i = 0; i < 5; i++) {
          const a = (i * 4 * Math.PI) / 5 - Math.PI / 2;
          const x = cx + Math.cos(a) * r;
          const y = cy + Math.sin(a) * r;
          if (i === 0) sCtx.moveTo(x, y);
          else sCtx.lineTo(x, y);
        }
        sCtx.closePath();
        sCtx.fill();
      };
      for (let row = 0; row < 6; row++) {
        for (let col = 0; col < 6; col++) {
          const offset = row % 2 === 0 ? 0 : 42;
          drawStar(col * 85 + 42 + offset, row * 85 + 42, 14);
        }
      }
    }
    const starTexture = new THREE.CanvasTexture(starCanvas);
    starTexture.wrapS = THREE.RepeatWrapping;
    starTexture.wrapT = THREE.RepeatWrapping;
    starTexture.repeat.set(2, 2);

    // 2. Scalloped Roof Texture (Soft Pink #FFAEC9 with scalloped white arches and yellow star sparkles)
    const roofCanvas = document.createElement("canvas");
    roofCanvas.width = 512;
    roofCanvas.height = 512;
    const rCtx = roofCanvas.getContext("2d");
    if (rCtx) {
      rCtx.fillStyle = "#FFAEC9";
      rCtx.fillRect(0, 0, 512, 512);
      rCtx.strokeStyle = "#FFFFFF";
      rCtx.lineWidth = 5;
      for (let y = 0; y < 512; y += 48) {
        for (let x = 0; x < 512; x += 64) {
          const shift = (y / 48) % 2 === 0 ? 0 : 32;
          rCtx.beginPath();
          rCtx.arc(x + shift + 32, y + 48, 28, Math.PI, 0);
          rCtx.stroke();
        }
      }
      rCtx.fillStyle = "#FAF076";
      for (let i = 0; i < 20; i++) {
        const sx = (i * 73) % 480 + 16;
        const sy = (i * 97) % 480 + 16;
        rCtx.beginPath();
        rCtx.arc(sx, sy, 5, 0, Math.PI * 2);
        rCtx.fill();
      }
    }
    const roofTexture = new THREE.CanvasTexture(roofCanvas);
    roofTexture.wrapS = THREE.RepeatWrapping;
    roofTexture.wrapT = THREE.RepeatWrapping;
    roofTexture.repeat.set(2, 2);

    return { starTexture, roofTexture };
  }, []);
}

function HouseBox3DMesh({
  progress, // 0 to 100
}: {
  progress: number;
}) {
  const boxGroupRef = useRef<THREE.Group>(null);
  const { starTexture, roofTexture } = useHouseBoxTextures();

  // Unboxing calculations:
  // 1. 0-25%: Ribbon untying & lifting
  const ribbonLift = Math.min(Math.max((progress - 5) / 18, 0), 1);
  const ribbonOpacity = Math.max(1 - ribbonLift * 1.5, 0);

  // 2. 20-65%: Front wall fold-down (acting as an elegant presentation ramp)
  const frontFoldRatio = Math.min(Math.max((progress - 20) / 45, 0), 1);
  const frontFoldAngle = frontFoldRatio * (Math.PI * 0.5); // rotates forward 90 degrees flat onto the table

  // 3. 25-70%: Roof flaps opening outwards like origami wings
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
      {/* 1. MAIN BOX LOWER BASE (Hộp quà theo Dieline thực tế bạn tôi làm) */}
      <group>
        {/* Đáy hộp (Mặt trong in họa tiết Sao Magenta #ED3995) */}
        <mesh position={[0, -0.88, 0]} castShadow receiveShadow>
          <boxGeometry args={[2.0, 0.04, 2.0]} />
          <meshStandardMaterial
            color={COLOR_VELVET_CREAM}
            map={starTexture || undefined}
            roughness={0.4}
            metalness={0.05}
          />
        </mesh>

        {/* Thành sau ngoài: Sky Blue #5ECAE7 */}
        <mesh position={[0, -0.3, -0.98]} castShadow receiveShadow>
          <boxGeometry args={[2.0, 1.2, 0.04]} />
          <meshStandardMaterial color={COLOR_SKY_BLUE} roughness={0.35} metalness={0.05} />
        </mesh>
        {/* Lớp lót mặt trong thành sau: Magenta Star Wallpaper */}
        <mesh position={[0, -0.3, -0.955]}>
          <planeGeometry args={[1.96, 1.16]} />
          <meshStandardMaterial map={starTexture || undefined} roughness={0.4} />
        </mesh>

        {/* Thành trái (Sky Blue #5ECAE7) */}
        <mesh position={[-0.98, -0.3, 0]} castShadow receiveShadow>
          <boxGeometry args={[0.04, 1.2, 1.96]} />
          <meshStandardMaterial color={COLOR_SKY_BLUE} roughness={0.35} metalness={0.05} />
        </mesh>
        {/* Lớp lót mặt trong thành trái */}
        <mesh position={[-0.955, -0.3, 0]} rotation={[0, Math.PI / 2, 0]}>
          <planeGeometry args={[1.92, 1.16]} />
          <meshStandardMaterial map={starTexture || undefined} roughness={0.4} />
        </mesh>

        {/* Khung cửa sổ vòm bên hông trái (White Arched Trim) */}
        <mesh position={[-1.01, -0.25, 0]}>
          <planeGeometry args={[1.1, 0.8]} />
          <meshBasicMaterial color={COLOR_WHITE} />
        </mesh>
        <mesh position={[-1.015, -0.25, 0]}>
          <planeGeometry args={[0.95, 0.65]} />
          <meshBasicMaterial color={COLOR_SKY_BLUE} />
        </mesh>

        {/* Thành phải (Sky Blue #5ECAE7) */}
        <mesh position={[0.98, -0.3, 0]} castShadow receiveShadow>
          <boxGeometry args={[0.04, 1.2, 1.96]} />
          <meshStandardMaterial color={COLOR_SKY_BLUE} roughness={0.35} metalness={0.05} />
        </mesh>
        {/* Lớp lót mặt trong thành phải */}
        <mesh position={[0.955, -0.3, 0]} rotation={[0, -Math.PI / 2, 0]}>
          <planeGeometry args={[1.92, 1.16]} />
          <meshStandardMaterial map={starTexture || undefined} roughness={0.4} />
        </mesh>

        {/* Khung cửa sổ vòm bên hông phải (White Arched Trim) */}
        <mesh position={[1.01, -0.25, 0]} rotation={[0, Math.PI, 0]}>
          <planeGeometry args={[1.1, 0.8]} />
          <meshBasicMaterial color={COLOR_WHITE} />
        </mesh>
        <mesh position={[1.015, -0.25, 0]} rotation={[0, Math.PI, 0]}>
          <planeGeometry args={[0.95, 0.65]} />
          <meshBasicMaterial color={COLOR_SKY_BLUE} />
        </mesh>

        {/* Vách tam giác sau (Back Gable Wall: Sky Blue) */}
        <mesh geometry={gableGeom} position={[0, 0.3, -1.0]} castShadow receiveShadow>
          <meshStandardMaterial color={COLOR_SKY_BLUE} roughness={0.35} />
        </mesh>
        {/* Viền nóc sau Magenta Accent */}
        <mesh position={[0, 0.66, -1.01]}>
          <cylinderGeometry args={[0.02, 0.02, 2.3, 16]} />
          <meshStandardMaterial color={COLOR_MAGENTA} roughness={0.3} />
        </mesh>
      </group>

      {/* 2. FRONT WALL WITH CLEAR ACETATE WINDOW (Hinged at bottom y = -0.88, z = 0.98) */}
      <group position={[0, -0.88, 0.98]} rotation={[frontFoldAngle, 0, 0]}>
        {/* Solid Lower Apron Panel (Sky Blue #5ECAE7) */}
        <mesh position={[0, 0.2, 0]} castShadow receiveShadow>
          <boxGeometry args={[2.0, 0.4, 0.04]} />
          <meshStandardMaterial color={COLOR_SKY_BLUE} roughness={0.35} metalness={0.05} />
        </mesh>

        {/* Grass / Mint Scalloped Base Eaves (như trong dieline bạn tôi làm) */}
        <mesh position={[0, 0.05, 0.025]}>
          <planeGeometry args={[1.96, 0.1]} />
          <meshStandardMaterial color={COLOR_MINT} roughness={0.5} />
        </mesh>

        {/* Gold Foil Logo Stamping on Front Lower Apron */}
        <mesh position={[0, 0.24, 0.025]}>
          <planeGeometry args={[0.85, 0.18]} />
          <meshStandardMaterial
            color={COLOR_GOLD}
            metalness={0.9}
            roughness={0.15}
            emissive="#443300"
          />
        </mesh>

        {/* Left Frame Pillar around Window (Sky Blue) */}
        <mesh position={[-0.82, 0.68, 0]} castShadow receiveShadow>
          <boxGeometry args={[0.36, 0.56, 0.04]} />
          <meshStandardMaterial color={COLOR_SKY_BLUE} roughness={0.35} />
        </mesh>

        {/* Right Frame Pillar around Window (Sky Blue) */}
        <mesh position={[0.82, 0.68, 0]} castShadow receiveShadow>
          <boxGeometry args={[0.36, 0.56, 0.04]} />
          <meshStandardMaterial color={COLOR_SKY_BLUE} roughness={0.35} />
        </mesh>

        {/* Top Header Beam above Window (Sky Blue) */}
        <mesh position={[0, 1.08, 0]} castShadow receiveShadow>
          <boxGeometry args={[2.0, 0.24, 0.04]} />
          <meshStandardMaterial color={COLOR_SKY_BLUE} roughness={0.35} />
        </mesh>

        {/* Boutique Awning Striped Eaves (Wishes White Scalloped Header) */}
        <mesh position={[0, 0.98, 0.05]} castShadow>
          <boxGeometry args={[1.45, 0.08, 0.1]} />
          <meshStandardMaterial color={COLOR_WHITE} roughness={0.4} />
        </mesh>

        {/* CLEAR ACETATE WINDOW (Cửa sổ mica trong suốt nhìn thấu chiếc bánh bên trong) */}
        <mesh position={[0, 0.68, 0]}>
          <boxGeometry args={[1.32, 0.56, 0.01]} />
          <meshPhysicalMaterial
            color={COLOR_WHITE}
            transmission={0.94}
            roughness={0.04}
            ior={1.46}
            transparent
            opacity={0.35}
            clearcoat={1.0}
            clearcoatRoughness={0.03}
          />
        </mesh>

        {/* Window Framing Border Trim (Boutique Pure White Molding) */}
        <mesh position={[0, 0.68, 0.02]}>
          <boxGeometry args={[1.36, 0.60, 0.015]} />
          <meshStandardMaterial color={COLOR_WHITE} roughness={0.3} />
        </mesh>

        {/* Front Gable Triangular Wall (Sky Blue #5ECAE7) */}
        <mesh geometry={gableGeom} position={[0, 1.2, -0.02]} castShadow receiveShadow>
          <meshStandardMaterial color={COLOR_SKY_BLUE} roughness={0.35} />
        </mesh>

        {/* Star Yellow Emblem on Front Gable */}
        <mesh position={[0, 1.48, 0.03]}>
          <planeGeometry args={[0.26, 0.26]} />
          <meshStandardMaterial color={COLOR_STAR_YELLOW} metalness={0.8} roughness={0.2} emissive="#443300" />
        </mesh>
      </group>

      {/* 3. ROOF LEFT FLAP (Soft Pink với Mái Ngói Uốn Lượn & Sao Vàng) */}
      <group position={[-1.0, 0.3, 0]} rotation={[0, 0, leftFlapAngle]}>
        <mesh position={[0.55, 0.38, 0]} rotation={[0, 0, 0.61]} castShadow receiveShadow>
          <boxGeometry args={[1.22, 0.05, 2.0]} />
          <meshStandardMaterial
            map={roofTexture || undefined}
            color={COLOR_ROSE_ROOF}
            roughness={0.32}
          />
        </mesh>
        {/* Scalloped Roof Trim Ridge */}
        <mesh position={[0.55, 0.41, 0.99]} rotation={[0, 0, 0.61]} castShadow>
          <boxGeometry args={[1.24, 0.03, 0.05]} />
          <meshStandardMaterial color={COLOR_WHITE} roughness={0.3} />
        </mesh>
        {/* Arched Die-Cut Carry Handle Half Tab */}
        <mesh position={[1.05, 0.72, 0]} rotation={[0, 0, 0]} castShadow>
          <boxGeometry args={[0.08, 0.32, 0.8]} />
          <meshStandardMaterial color={COLOR_MAGENTA} roughness={0.35} />
        </mesh>
        {/* Star Motif on Carry Tab */}
        <mesh position={[1.09, 0.72, 0]}>
          <planeGeometry args={[0.15, 0.15]} />
          <meshStandardMaterial color={COLOR_STAR_YELLOW} metalness={0.8} />
        </mesh>
      </group>

      {/* 4. ROOF RIGHT FLAP (Soft Pink với Mái Ngói Uốn Lượn & Sao Vàng) */}
      <group position={[1.0, 0.3, 0]} rotation={[0, 0, rightFlapAngle]}>
        <mesh position={[-0.55, 0.38, 0]} rotation={[0, 0, -0.61]} castShadow receiveShadow>
          <boxGeometry args={[1.22, 0.05, 2.0]} />
          <meshStandardMaterial
            map={roofTexture || undefined}
            color={COLOR_ROSE_ROOF}
            roughness={0.32}
          />
        </mesh>
        {/* Scalloped Roof Trim Ridge */}
        <mesh position={[-0.55, 0.41, 0.99]} rotation={[0, 0, -0.61]} castShadow>
          <boxGeometry args={[1.24, 0.03, 0.05]} />
          <meshStandardMaterial color={COLOR_WHITE} roughness={0.3} />
        </mesh>
        {/* Arched Die-Cut Carry Handle Half Tab */}
        <mesh position={[-1.05, 0.72, 0]} rotation={[0, 0, 0]} castShadow>
          <boxGeometry args={[0.08, 0.32, 0.8]} />
          <meshStandardMaterial color={COLOR_MAGENTA} roughness={0.35} />
        </mesh>
        {/* Star Motif on Carry Tab */}
        <mesh position={[-1.09, 0.72, 0]}>
          <planeGeometry args={[0.15, 0.15]} />
          <meshStandardMaterial color={COLOR_STAR_YELLOW} metalness={0.8} />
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

        {/* Signature Artisan Mascot Animal Cake ("FU CAKE" - Cún / Mèo Linh Thú Wishes) */}
        <group position={[0, 0.03, 0]}>
          {/* Main Cake Body (Fluffy Ivory Sponge with Sweetcore Sheen) */}
          <mesh position={[0, 0.28, 0]} castShadow receiveShadow>
            <cylinderGeometry args={[0.55, 0.58, 0.52, 36]} />
            <meshPhysicalMaterial
              color="#FFFDF7"
              roughness={0.28}
              clearcoat={0.35}
              clearcoatRoughness={0.3}
              sheen={0.65}
              sheenRoughness={0.4}
              sheenColor={new THREE.Color("#FFAEC9")}
              transmission={0.04}
              thickness={0.5}
            />
          </mesh>

          {/* Mascot Animal Ears (Tai Nhọn Linh Thú) */}
          <group position={[0, 0.56, 0]}>
            {/* Left Ear */}
            <mesh position={[-0.32, 0.15, -0.1]} rotation={[0.2, 0, 0.3]} castShadow>
              <coneGeometry args={[0.12, 0.26, 16]} />
              <meshStandardMaterial color="#FFFDF7" roughness={0.3} />
            </mesh>
            <mesh position={[-0.30, 0.14, -0.06]} rotation={[0.2, 0, 0.3]}>
              <coneGeometry args={[0.08, 0.18, 16]} />
              <meshBasicMaterial color="#FFAEC9" />
            </mesh>

            {/* Right Ear */}
            <mesh position={[0.32, 0.15, -0.1]} rotation={[0.2, 0, -0.3]} castShadow>
              <coneGeometry args={[0.12, 0.26, 16]} />
              <meshStandardMaterial color="#FFFDF7" roughness={0.3} />
            </mesh>
            <mesh position={[0.30, 0.14, -0.06]} rotation={[0.2, 0, -0.3]}>
              <coneGeometry args={[0.08, 0.18, 16]} />
              <meshBasicMaterial color="#FFAEC9" />
            </mesh>
          </group>

          {/* Sweetcore Airbrush Stars on Cheeks */}
          <mesh position={[-0.34, 0.32, 0.44]} rotation={[0, -0.5, 0]}>
            <planeGeometry args={[0.16, 0.16]} />
            <meshBasicMaterial color="#ED3995" />
          </mesh>
          <mesh position={[0.34, 0.32, 0.44]} rotation={[0, 0.5, 0]}>
            <planeGeometry args={[0.16, 0.16]} />
            <meshBasicMaterial color="#ED3995" />
          </mesh>

          {/* Cyan/Sky Blue Swirl Accents on Sides */}
          <mesh position={[-0.46, 0.24, 0.28]} rotation={[0, -0.8, 0]}>
            <torusGeometry args={[0.08, 0.02, 12, 24]} />
            <meshBasicMaterial color="#5ECAE7" />
          </mesh>
          <mesh position={[0.46, 0.24, 0.28]} rotation={[0, 0.8, 0]}>
            <torusGeometry args={[0.08, 0.02, 12, 24]} />
            <meshBasicMaterial color="#5ECAE7" />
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
                  <meshPhysicalMaterial color="#FFAEC9" roughness={0.22} clearcoat={0.4} />
                </mesh>
              );
            })}
          </group>

          {/* Bottom Rim Cream Border (16 Shell Rosettes in Rainbow Pastel) */}
          <group position={[0, 0.04, 0]}>
            {Array.from({ length: 16 }).map((_, i) => {
              const a = (i / 16) * Math.PI * 2;
              const clr = i % 3 === 0 ? "#FFAEC9" : i % 3 === 1 ? "#5ECAE7" : "#FAF076";
              return (
                <mesh
                  key={`bot-cream-${i}`}
                  position={[Math.cos(a) * 0.56, 0, Math.sin(a) * 0.56]}
                  castShadow
                >
                  <sphereGeometry args={[0.038, 10, 10]} />
                  <meshPhysicalMaterial color={clr} roughness={0.25} />
                </mesh>
              );
            })}
          </group>

          {/* Glossy Ruby Maraschino Cherry on Top Head */}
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
        </group>
      </group>

      {/* 6. SATIN RIBBON BOW ON ROOFTOP (Nơ lụa satin xanh) */}
      {ribbonOpacity > 0.01 && (
        <group position={[0, 1.08 + ribbonLift * 1.5, 0]}>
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
            ? "🎉 Khay bánh trượt ra hoàn toàn: Mascot Bánh Cún/Mèo & Enamel Pin lộ diện!"
            : progress > 50
            ? "📖 Mái vòm & cửa sổ mở góc 90°: Lộ hoa văn sao Magenta mặt trong dieline"
            : progress > 20
            ? "🎀 Dải ruy-băng lụa đã được tháo nút"
            : "📦 Cửa sổ kính mica: Nhìn thấu chiếc bánh bên trong"}
        </div>
      </Html>
    </group>
  );
}

export default function PackagingUnboxing() {
  const [sectionRef, isInView, hasEntered] = useInView<HTMLElement>({ rootMargin: "300px 0px" });
  const [unboxingProgress, setUnboxingProgress] = useState<number>(35); // 0 to 100%
  const [activeTab, setActiveTab] = useState<"3d" | "dieline">("3d");
  const [selectedSize, setSelectedSize] = useState<
    "S" | "FRIEND" | "M" | "L" | "XS" | "SYSTEM" | "GIFTS"
  >("S");

  const dielineAssets = {
    S: {
      title: "Hộp Ngôi Nhà Size S (Bản Vẽ Dieline & Mô Hình Thực Tế Bạn Tôi Làm)",
      dim: "100 × 120 × 140 mm",
      capacity: "Bánh Bento Mini & Bánh Kem Sinh Nhật Linh Thú 10-12cm",
      img: "/assets/packaging/box_S_dieline_and_model.png",
      rawDieline: "/assets/packaging/hộp_size_s_mặt_trong10x12.png",
      specs: [
        "Mặt trong in họa tiết Sao Magenta #ED3995 trên nền Velvet Cream chuẩn đồ án",
        "Mặt ngoài Xanh Da Trời #5ECAE7 kết hợp Mái Hồng Scalloped nơ lụa Satin",
        "Cơ chế nắp gấp Origami mở cánh bung tỏa & khay bánh trượt ra độc đáo",
        "Cửa sổ Mica Acetate 0.25mm nhìn thấu bánh ngọt nghệ thuật",
      ],
    },
    FRIEND: {
      title: "Bản Vẽ Thiết Kế Bạn Tôi Phụ Trách (Dieline Nhà & Cách Mở)",
      dim: "100 × 120 mm (Gấp hộp 3D)",
      capacity: "Bản vẽ triển khai gấp hộp ngôi nhà 3D hoàn chỉnh từ Folder Đồ Án",
      img: "/assets/packaging/friend_house_dieline_3d_folding.png",
      rawDieline: "/assets/packaging/friend_house_dieline_3d_folding.png",
      specs: [
        "Bản vẽ dieline thiết kế bởi bạn tác giả phụ trách phần bao bì đồ án",
        "Phối cảnh 3D gấp hộp mái ngói hồng và cửa sổ vòm trắng",
        "Vách có cửa sổ vòm cho linh thú ngắm nhìn ra thế giới bên ngoài",
        "Khóa gài dieline chuẩn in ấn bao bì thực tế không dùng keo độc hại",
      ],
    },
    M: {
      title: "Hộp Ngôi Nhà Size M (Tiệc Gia Đình & Cinnamon Rolls)",
      dim: "160 × 180 × 200 mm",
      capacity: "Bánh Kỷ Niệm 16cm & Combo 4 Bánh Quế Cuộn Cốm Sao",
      img: "/assets/packaging/box_M_exterior_interior.png",
      rawDieline: "/assets/packaging/slide_30_packaging_full_uhd.png",
      specs: [
        "Giấy Ivory 400gsm gia cường đáy đôi chịu lực bánh ngọt",
        "Họa tiết hình vẽ ngôi nhà line-art cửa sổ và dụng cụ làm bánh",
        "Khay trượt tráng phủ màng kháng dầu bơ thực phẩm cao cấp",
      ],
    },
    L: {
      title: "Hộp Ngôi Nhà Size L (Grand Celebration & Mascot Cake)",
      dim: "220 × 220 × 250 mm",
      capacity: "Bánh 2 Tầng Hoàng Gia & Đại Tiệc Sinh Nhật 20-22cm",
      img: "/assets/packaging/box_L_exterior_interior.png",
      rawDieline: "/assets/packaging/slide_30_packaging_full_uhd.png",
      specs: [
        "Giấy Bristol 450gsm định lượng cao cấp chịu tải trọng lớn",
        "Cửa sổ kính 3 mặt toàn cảnh ngắm nhìn Mascot trọn vẹn",
        "Nơ lụa Satin bản 40mm dập nổi logo vàng gold sang trọng",
      ],
    },
    XS: {
      title: "Túi Ngôi Nhà Size XS (Quà Tặng Cá Nhân & Cookie Gấu)",
      dim: "80 × 80 × 100 mm",
      capacity: "Cinnamon Roll, Cookie Chú Gấu Đắp Chăn & Tart Trứng",
      img: "/assets/packaging/box_XS_exterior_interior.png",
      rawDieline: "/assets/packaging/túi_xs_trước_10x20cm.png",
      specs: [
        "Giấy Kraft Ivory 300gsm phong cách Romi-Unie Nhật Bản",
        "Mặt túi in hoa văn mái nhà và cửa sổ thủ công vẽ tay",
        "Thẻ Wishing Note đính kèm gửi gắm điều ước",
      ],
    },
    SYSTEM: {
      title: "Toàn Bộ Hệ Thống 4 Size Bao Bì (Slide 30 UHD)",
      dim: "Hệ thống 4 Size L, M, S, XS Đầy Đủ",
      capacity: "Toàn bộ dải sản phẩm bánh kem và quà tặng Wishes",
      img: "/assets/packaging/slide_30_packaging_full_uhd.png",
      rawDieline: "/assets/packaging/slide_30_packaging_full_uhd.png",
      specs: [
        "Trích xuất độ phân giải siêu cao 200 DPI từ Slide 30 đồ án",
        "Đối chiếu đầy đủ tương quan kích thước 4 hộp bao bì",
        "Chuẩn hệ màu thương hiệu Sky Blue #5ECAE7 & Magenta #ED3995",
      ],
    },
    GIFTS: {
      title: "Bộ Quà Tặng & Phụ Kiện Đi Kèm (Slide 31 UHD)",
      dim: "Túi trong suốt, Khăn trải bàn, Muỗng thú, Nến sao",
      capacity: "Phụ kiện hoàn thiện trải nghiệm tiệc sinh nhật ngọt ngào",
      img: "/assets/packaging/slide_31_packaging_full_uhd.png",
      rawDieline: "/assets/packaging/slide_31_packaging_full_uhd.png",
      specs: [
        "Túi quai xách nhựa mờ phong cách Holiland quai lime",
        "Khăn trải bàn hình ngôi nhà Placemat độc quyền",
        "Bộ muỗng pastel hình linh thú (Mèo, Thỏ, Gấu, Vịt)",
        "Nến sao pastel trang trí bánh sinh nhật",
      ],
    },
  };

  return (
    <section ref={sectionRef} id="packaging" className="relative w-full py-24 px-6 max-w-7xl mx-auto">
      {/* Section Header */}
      <div className="text-center max-w-3xl mx-auto mb-10">
        <span className="text-xs uppercase font-bold tracking-widest text-wishes-cherry px-3 py-1 rounded-full bg-wishes-pink/30 inline-block mb-3">
          3D Packaging Unboxing & Dieline Engineering
        </span>
        <h2 className="text-4xl sm:text-5xl font-serif-swash font-bold text-wishes-chocolate">
          Bao Bì Ngôi Nhà 3D
        </h2>
        <p className="mt-3 text-xs sm:text-sm text-wishes-chocolate/75 font-sans">
          Trải nghiệm mô hình 3D thực thụ và bản vẽ kỹ thuật Dieline chính xác từ Đồ Án Capstone do bạn tác giả thiết kế
        </p>

        {/* Tab Switcher: 3D vs Dieline */}
        <div className="flex items-center justify-center gap-3 mt-6">
          <button
            onClick={() => setActiveTab("3d")}
            className={`px-5 py-2 rounded-full text-xs font-bold transition-all ${
              activeTab === "3d"
                ? "bg-wishes-magenta text-white shadow-md scale-105"
                : "bg-white/80 text-wishes-chocolate hover:bg-white"
            }`}
          >
            🕹️ Mô Hình 3D Động (Three.js WebGL)
          </button>
          <button
            onClick={() => setActiveTab("dieline")}
            className={`px-5 py-2 rounded-full text-xs font-bold transition-all ${
              activeTab === "dieline"
                ? "bg-wishes-magenta text-white shadow-md scale-105"
                : "bg-white/80 text-wishes-chocolate hover:bg-white"
            }`}
          >
            📐 Bản Vẽ Triển Khai Dieline (Đồ Án Gốc)
          </button>
        </div>
      </div>

      {activeTab === "3d" ? (
        /* --- 3D WEBGL BOX UNBOXING STAGE --- */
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
                  <pointLight position={[0, 4, -4]} intensity={1.2} color="#5ECAE7" />

                  <ContactShadows
                    frames={1}
                    resolution={512}
                    position={[0, -1.22, 0]}
                    opacity={0.45}
                    scale={6.5}
                    blur={2.0}
                    far={4}
                    color="#544013"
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
                <span>100 × 120 × 140 mm | Giấy Ivory 350gsm | Mặt trong sao Magenta #ED3995</span>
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
                  <span className="text-wishes-cherry font-black">{unboxingProgress}%</span>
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

              {/* Milestones */}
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
                    <div className="text-[10px] font-normal opacity-75">Bánh sinh nhật Mascot & Enamel Pin lộ diện hoàn toàn</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      ) : (
        /* --- DIELINE BLUEPRINT SHOWCASE --- */
        <div className="space-y-8">
          {/* Size Pills */}
          <div className="flex flex-wrap items-center justify-center gap-2">
            {[
              { id: "S", label: "Hộp Size S (Bản Gốc Bạn Tôi)" },
              { id: "FRIEND", label: "Dieline Nhà & Cách Mở (Folder Đồ Án)" },
              { id: "M", label: "Hộp Size M (16×18cm)" },
              { id: "L", label: "Hộp Size L (22×25cm)" },
              { id: "XS", label: "Túi Size XS (8×10cm)" },
              { id: "SYSTEM", label: "Hệ Thống 4 Size (Slide 30)" },
              { id: "GIFTS", label: "Bộ Quà Tặng & Merch (Slide 31)" },
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setSelectedSize(tab.id as any)}
                className={`px-3.5 py-1.5 rounded-full text-xs font-bold transition-all ${
                  selectedSize === tab.id
                    ? "bg-wishes-magenta text-white shadow-md scale-105"
                    : "bg-white/80 text-wishes-chocolate hover:bg-white"
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>

          {/* Dieline Details Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
            <div className="lg:col-span-8 p-4 rounded-3xl glass-panel border border-white/80 shadow-dreamy overflow-hidden bg-white/70">
              <img
                src={dielineAssets[selectedSize].img}
                alt={dielineAssets[selectedSize].title}
                className="w-full h-auto rounded-2xl object-contain shadow-sm border border-wishes-pink/20 hover:scale-[1.01] transition-transform"
              />
              <div className="mt-3 flex items-center justify-between text-[11px] text-wishes-chocolate/70 px-2">
                <span>📁 Tệp nguồn: <strong>30%.pptx & đồ án/</strong></span>
                <a
                  href={dielineAssets[selectedSize].rawDieline}
                  target="_blank"
                  rel="noreferrer"
                  className="text-wishes-magenta font-bold hover:underline inline-flex items-center gap-1"
                >
                  <span>Mở ảnh gốc độ phân giải cao</span>
                  <ExternalLink className="w-3 h-3" />
                </a>
              </div>
            </div>

            <div className="lg:col-span-4 flex flex-col gap-4">
              <div className="p-6 rounded-3xl glass-panel border border-white/80 shadow-pastel space-y-4">
                <span className="text-[10px] font-bold text-wishes-magenta uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-wishes-magenta/10 inline-block">
                  Quy Cách Bao Bì Chuẩn Đồ Án
                </span>
                <h3 className="text-xl font-bold font-serif-swash text-wishes-chocolate">
                  {dielineAssets[selectedSize].title}
                </h3>
                <div className="space-y-2 text-xs text-wishes-chocolate/80">
                  <p><strong>📐 Kích thước:</strong> {dielineAssets[selectedSize].dim}</p>
                  <p><strong>🎂 Công năng:</strong> {dielineAssets[selectedSize].capacity}</p>
                </div>
                <div className="border-t border-wishes-chocolate/10 pt-4 space-y-2">
                  <h4 className="text-xs font-bold text-wishes-chocolate uppercase tracking-wider">
                    Tiêu Chuẩn Kỹ Thuật & Gia Công:
                  </h4>
                  <ul className="space-y-1.5 text-xs text-wishes-chocolate/75">
                    {dielineAssets[selectedSize].specs.map((sp, idx) => (
                      <li key={idx} className="flex items-start gap-1.5">
                        <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 shrink-0 mt-0.5" />
                        <span>{sp}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
