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
import { ArrowRight, Mic } from "lucide-react";
import {
  WishesCakeIcon,
  WishesCandleIcon,
  WishesCherryIcon,
  WishesForkIcon,
  WishesHouseBoxIcon,
  WishesHouseStarIcon,
  WishesStarIcon,
} from "@/components/icons/WishesIcons";

if (typeof window !== "undefined") {
  gsap.registerPlugin(ScrollTrigger);
}

const MASCOT_MODELS = [
  {
    id: "cat",
    name: "Mèo Ngầu Y2K",
    cakeTitle: "Bánh Mèo Ngầu Kính Sao",
    story: "Chủ nhân dòng bánh điêu khắc kính ngôi sao Y2K & sắc hồng airbrush.",
    presetId: "preset-cat-y2k",
    color: "#ED3995",
    url: "/models/v2/mascot-cat-y2k.glb",
    pos: [-1.52, 0.02, -0.28] as [number, number, number],
    rotY: 0.42,
  },
  {
    id: "puppy",
    name: "Cún Nơ Xanh",
    cakeTitle: "Bánh Cún Tai Cụp Nơ Lụa",
    story: "Đại diện dòng bánh sinh nhật kem bơ xù thắt nơ satin xanh baby.",
    presetId: "preset-puppy-bow",
    color: "#5ECAE7",
    url: "/models/v2/mascot-puppy-bow.glb",
    pos: [-0.82, 0.02, -0.78] as [number, number, number],
    rotY: 0.16,
  },
  {
    id: "bunny",
    name: "Thỏ Kem Dâu",
    cakeTitle: "Bánh Thỏ Harajuku",
    story: "Cảm hứng cho mẫu bánh thỏ tai dài phủ nhung dâu & cốm ngọc trai.",
    presetId: "preset-bunny-harajuku",
    color: "#E188B7",
    url: "/models/v2/mascot-bunny-cream.glb",
    pos: [0.84, 0.02, -0.76] as [number, number, number],
    rotY: -0.18,
  },
  {
    id: "bear",
    name: "Gấu Chăn Ấm",
    cakeTitle: "Bánh Quy Gấu & Bento",
    story: "Linh hồn của dòng bánh quy gấu đắp chăn kem và bento Seoul ấm áp.",
    presetId: "preset-cookie-bear",
    color: "#CBDB2C",
    url: "/models/v2/mascot-bear-blanket.glb",
    pos: [1.52, 0.02, -0.25] as [number, number, number],
    rotY: -0.42,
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
      groupRef.current.rotation.y += delta * 0.55;
    }
  });

  return (
    <group ref={groupRef} position={position} rotation={rotation}>
      <primitive object={normalized} />
    </group>
  );
}

/**
 * Refined Scalloped Porcelain Cake Pedestal Stand (Foot base sits flush at y=0)
 */
function PorcelainPedestal({
  position = [0, 0, 0],
  radius = 0.92,
}: {
  position?: [number, number, number];
  radius?: number;
}) {
  return (
    <group position={position}>
      {/* Foot Base (y: 0.00 -> 0.05) */}
      <mesh position={[0, 0.025, 0]} receiveShadow>
        <cylinderGeometry args={[radius * 0.42, radius * 0.48, 0.05, 48]} />
        <meshPhysicalMaterial color="#EFE0D2" roughness={0.32} clearcoat={0.4} />
      </mesh>
      {/* Pedestal Stem (y: 0.05 -> 0.27) */}
      <mesh position={[0, 0.16, 0]} castShadow>
        <cylinderGeometry args={[radius * 0.22, radius * 0.32, 0.22, 32]} />
        <meshPhysicalMaterial color="#F7EFE7" roughness={0.28} clearcoat={0.5} />
      </mesh>
      {/* Top Plate (y: 0.26 -> 0.32) */}
      <mesh position={[0, 0.29, 0]} receiveShadow castShadow>
        <cylinderGeometry args={[radius, radius * 0.96, 0.06, 64]} />
        <meshPhysicalMaterial color="#FFFDF9" roughness={0.22} clearcoat={0.65} />
      </mesh>
      {/* Gold Rim Accent */}
      <mesh position={[0, 0.322, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <ringGeometry args={[radius * 0.91, radius * 0.97, 64]} />
        <meshStandardMaterial color="#DFB848" metalness={0.65} roughness={0.25} />
      </mesh>
    </group>
  );
}

/**
 * Chapter 01 Stage: Authentic Gingham Picnic Bakery Table
 * 70% Hero Cake & Fresh Pastries at Center + 4 Animal Party Hosts gathered around the feast.
 */
function AnimalPartyStage({
  visibleWeight,
  selectedMascot,
}: {
  visibleWeight: number;
  selectedMascot: string;
}) {
  const groupRef = useRef<THREE.Group>(null);
  const centerCakeRef = useRef<THREE.Group>(null);

  const ginghamTex = useMemo(() => {
    if (typeof document === "undefined") return null;
    const c = document.createElement("canvas");
    c.width = 256;
    c.height = 256;
    const ctx = c.getContext("2d");
    if (ctx) {
      ctx.fillStyle = "#FFF7F0";
      ctx.fillRect(0, 0, 256, 256);
      ctx.fillStyle = "rgba(237, 57, 149, 0.26)";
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
    t.repeat.set(6, 6);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, []);

  useFrame((_, delta) => {
    if (!groupRef.current) return;
    groupRef.current.visible = visibleWeight > 0.02;
    const s = THREE.MathUtils.lerp(0.84, 1, visibleWeight);
    groupRef.current.scale.setScalar(s);
    groupRef.current.position.y = (1 - visibleWeight) * 0.9 - 0.62;
    if (centerCakeRef.current) {
      centerCakeRef.current.rotation.y += delta * 0.24;
    }
  });

  return (
    <group ref={groupRef}>
      {/* Warm Pastel Gingham Bakery Picnic Table (top surface at y = 0) */}
      <mesh position={[0, -0.05, 0.05]} receiveShadow>
        <cylinderGeometry args={[2.55, 2.68, 0.1, 64]} />
        <meshStandardMaterial map={ginghamTex || undefined} roughness={0.82} />
      </mesh>
      <mesh position={[0, -0.13, 0.05]}>
        <cylinderGeometry args={[2.62, 2.48, 0.07, 64]} />
        <meshStandardMaterial color="#F2DFD0" roughness={0.6} />
      </mesh>

      {/* HERO PRODUCT AT CENTER: Signature Lambeth Cherry Cake seated firmly on Porcelain Stand */}
      <group position={[0, 0, 0.26]}>
        <PorcelainPedestal position={[0, 0, 0]} radius={0.78} />
        <group ref={centerCakeRef} position={[0, 0.32, 0]}>
          <NormalizedGLBMesh url="/models/v2/hero-signature-cake.glb" targetSize={1.14} />
        </group>
      </group>

      {/* Daily Baked Artisan Pastries on Ceramic Plates resting on the Table */}
      <group position={[-0.98, 0.02, 0.78]}>
        <mesh receiveShadow castShadow>
          <cylinderGeometry args={[0.34, 0.28, 0.04, 32]} />
          <meshPhysicalMaterial color="#FFFDF9" roughness={0.22} clearcoat={0.65} />
        </mesh>
        <NormalizedGLBMesh url="/models/v2/pastry-croissant-bow.glb" targetSize={0.52} position={[0, 0.02, 0]} />
      </group>

      <group position={[0.98, 0.02, 0.76]}>
        <mesh receiveShadow castShadow>
          <cylinderGeometry args={[0.34, 0.28, 0.04, 32]} />
          <meshPhysicalMaterial color="#FFFDF9" roughness={0.22} clearcoat={0.65} />
        </mesh>
        <NormalizedGLBMesh url="/models/v2/pastry-cinnamon-roll.glb" targetSize={0.5} position={[0, 0.02, 0]} />
      </group>

      <group position={[0.02, 0.02, 1.18]}>
        <mesh receiveShadow castShadow>
          <cylinderGeometry args={[0.3, 0.24, 0.04, 32]} />
          <meshPhysicalMaterial color="#FFFDF9" roughness={0.22} clearcoat={0.65} />
        </mesh>
        <NormalizedGLBMesh url="/models/v2/pastry-egg-tart.glb" targetSize={0.44} position={[0, 0.025, 0]} />
      </group>

      {/* 4 Animal Party Hosts gathered around the Bakery Table */}
      {MASCOT_MODELS.map((m) => {
        const isFocus = selectedMascot === m.id;
        return (
          <Float
            key={m.id}
            speed={isFocus ? 2.0 : 0.9}
            rotationIntensity={0.03}
            floatIntensity={isFocus ? 0.08 : 0.02}
          >
            <NormalizedGLBMesh
              url={m.url}
              targetSize={isFocus ? 0.94 : 0.8}
              position={[m.pos[0], isFocus ? m.pos[1] + 0.04 : m.pos[1], m.pos[2]]}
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
 * Chapters 02 - 04 Stage: Wish Candle Ritual -> 5-Layer Pastry Ballet -> Toyhouse Box (L)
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
  const candleLightRef = useRef<THREE.PointLight>(null);

  // Authentic Toyhouse Box (L) Front Storefront Texture (matches Slide 30 & image35.png)
  const boxFrontTex = useMemo(() => {
    if (typeof document === "undefined") return null;
    const drawStar = (
      ctx: CanvasRenderingContext2D,
      cx: number,
      cy: number,
      outerR: number,
      innerR: number,
      fill: string
    ) => {
      ctx.save();
      ctx.beginPath();
      for (let i = 0; i < 10; i++) {
        const angle = -Math.PI / 2 + (i * Math.PI) / 5;
        const r = i % 2 === 0 ? outerR : innerR;
        const x = cx + Math.cos(angle) * r;
        const y = cy + Math.sin(angle) * r;
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.closePath();
      ctx.fillStyle = fill;
      ctx.fill();
      ctx.restore();
    };

    const c = document.createElement("canvas");
    c.width = 512;
    c.height = 440;
    const ctx = c.getContext("2d")!;
    ctx.fillStyle = "#FFFDFB";
    ctx.fillRect(0, 0, 512, 440);
    // Border hairline for crisp edge definition
    ctx.strokeStyle = "rgba(84, 64, 19, 0.14)";
    ctx.lineWidth = 4;
    ctx.strokeRect(2, 2, 508, 436);

    ctx.fillStyle = "#ED3995";
    ctx.font = "900 24px Montserrat, sans-serif";
    ctx.fillText("WISHES", 376, 50);
    drawStar(ctx, 356, 42, 13, 5.5, "#ED3995");
    // Eyebrows
    ctx.fillStyle = "#3E3A39";
    ctx.fillRect(92, 138, 86, 22);
    ctx.fillRect(334, 138, 86, 22);
    // Left winking window eye
    ctx.fillStyle = "#5ECAE7";
    ctx.beginPath();
    ctx.arc(135, 290, 46, Math.PI, 0);
    ctx.lineTo(181, 315);
    ctx.lineTo(89, 315);
    ctx.closePath();
    ctx.fill();
    ctx.strokeStyle = "#3E3A39";
    ctx.lineWidth = 8;
    ctx.beginPath();
    ctx.moveTo(80, 316);
    ctx.lineTo(190, 316);
    ctx.stroke();
    // Center arched sky-blue door
    ctx.fillStyle = "#5ECAE7";
    ctx.beginPath();
    ctx.arc(256, 305, 44, Math.PI, 0);
    ctx.lineTo(300, 385);
    ctx.lineTo(212, 385);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = "#ED3995";
    ctx.beginPath();
    ctx.arc(278, 336, 11, 0, Math.PI * 2);
    ctx.fill();
    // Right star-glasses window eye + Pink & Lime stars (from image35.png)
    ctx.fillStyle = "#5ECAE7";
    ctx.beginPath();
    ctx.arc(377, 290, 44, Math.PI, 0);
    ctx.closePath();
    ctx.fill();
    ctx.strokeStyle = "#3E3A39";
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.arc(377, 292, 38, 0, Math.PI * 2);
    ctx.stroke();
    drawStar(ctx, 377, 298, 22, 10, "#FE82DE");
    drawStar(ctx, 428, 286, 32, 14, "#CBDB2C");

    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    return t;
  }, []);

  // Side Wall Texture with Starry Bottom Border & Window Outline (from image35.png)
  const boxSideTex = useMemo(() => {
    if (typeof document === "undefined") return null;
    const drawStar = (
      ctx: CanvasRenderingContext2D,
      cx: number,
      cy: number,
      outerR: number,
      innerR: number,
      fill: string
    ) => {
      ctx.save();
      ctx.beginPath();
      for (let i = 0; i < 10; i++) {
        const angle = -Math.PI / 2 + (i * Math.PI) / 5;
        const r = i % 2 === 0 ? outerR : innerR;
        const x = cx + Math.cos(angle) * r;
        const y = cy + Math.sin(angle) * r;
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.closePath();
      ctx.fillStyle = fill;
      ctx.fill();
      ctx.restore();
    };
    const c = document.createElement("canvas");
    c.width = 512;
    c.height = 440;
    const ctx = c.getContext("2d")!;
    ctx.fillStyle = "#FFFDFB";
    ctx.fillRect(0, 0, 512, 440);
    ctx.strokeStyle = "rgba(84, 64, 19, 0.14)";
    ctx.lineWidth = 4;
    ctx.strokeRect(2, 2, 508, 436);
    // Star cutout window frame
    ctx.strokeStyle = "#5ECAE7";
    ctx.lineWidth = 4;
    ctx.beginPath();
    for (let i = 0; i < 10; i++) {
      const a = -Math.PI / 2 + (i * Math.PI) / 5;
      const r = i % 2 === 0 ? 74 : 36;
      const x = 256 + Math.cos(a) * r;
      const y = 175 + Math.sin(a) * r;
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.closePath();
    ctx.stroke();
    // Colorful pastel stars along bottom border
    drawStar(ctx, 72, 392, 28, 13, "#CBDB2C");
    drawStar(ctx, 160, 382, 22, 10, "#FE82DE");
    drawStar(ctx, 256, 390, 30, 14, "#5ECAE7");
    drawStar(ctx, 355, 384, 24, 11, "#FAF076");
    drawStar(ctx, 442, 394, 26, 12, "#75C7A1");

    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    return t;
  }, []);

  useFrame((state, delta) => {
    const p = scrollProgressRef.current;
    if (!rootRef.current) return;
    const active = p > 0.16;
    rootRef.current.visible = active;
    if (!active) return;

    // 1. Hero Cake (Chapter 02 Make A Wish -> Chapter 04 Glides cleanly INSIDE Box)
    if (heroCakeRef.current) {
      const ch2Weight =
        THREE.MathUtils.smoothstep(p, 0.16, 0.25) * (1 - THREE.MathUtils.smoothstep(p, 0.42, 0.5));
      const ch4Weight = THREE.MathUtils.smoothstep(p, 0.72, 0.82);
      const closeProgress = THREE.MathUtils.smoothstep(p, 0.84, 0.96);
      // Hide cake smoothly as the Toyhouse lid shuts so cherries never clip through roof
      const vis = Math.max(ch2Weight, ch4Weight * (1 - closeProgress * 0.95));
      heroCakeRef.current.visible = vis > 0.04;
      const scale =
        ch4Weight > 0.08 ? THREE.MathUtils.lerp(0.92, 0.44, ch4Weight) : THREE.MathUtils.lerp(0.7, 0.94, ch2Weight);
      heroCakeRef.current.scale.setScalar(scale);
      heroCakeRef.current.rotation.y += delta * 0.35;
      heroCakeRef.current.position.y =
        ch4Weight > 0.08 ? THREE.MathUtils.lerp(-0.35, -0.78, ch4Weight) : -0.96;
    }

    // Candle Flame + Warm Point Light
    const showCandle = candleLit && p >= 0.16 && p <= 0.50;
    if (flameRef.current) {
      flameRef.current.visible = showCandle;
      const pulse = 1 + Math.sin(state.clock.elapsedTime * 11) * 0.12;
      flameRef.current.scale.set(pulse, pulse * 1.18, pulse);
    }
    if (candleLightRef.current) {
      candleLightRef.current.intensity = showCandle
        ? 1.45 + Math.sin(state.clock.elapsedTime * 12) * 0.25
        : 0;
    }

    // 2. Chapter 03: Zero-Gravity 5-Layer Separated Pastry Ballet
    if (anatomyRef.current) {
      const ch3Weight =
        THREE.MathUtils.smoothstep(p, 0.42, 0.5) * (1 - THREE.MathUtils.smoothstep(p, 0.7, 0.79));
      anatomyRef.current.visible = ch3Weight > 0.02;
      anatomyRef.current.rotation.y = state.clock.elapsedTime * 0.22;

      const baseHeights = [-1.1, -0.55, 0.0, 0.55, 1.1];
      layerRefs.current.forEach((layer, idx) => {
        if (!layer) return;
        const floatBob = Math.sin(state.clock.elapsedTime * 1.8 + idx * 0.9) * 0.025 * ch3Weight;
        const targetY = baseHeights[idx] * Math.max(0.6, ch3Weight) + floatBob;
        layer.position.y = THREE.MathUtils.lerp(layer.position.y, targetY, 0.18);
      });

      if (forkRef.current) {
        forkRef.current.visible = ch3Weight > 0.05;
        const targetX = forkBiteActive ? 1.05 : 1.72;
        const targetY = forkBiteActive ? 0.18 : 0.34;
        forkRef.current.position.x = THREE.MathUtils.lerp(forkRef.current.position.x, targetX, 0.1);
        forkRef.current.position.y = THREE.MathUtils.lerp(forkRef.current.position.y, targetY, 0.1);
        forkRef.current.rotation.z = THREE.MathUtils.lerp(
          forkRef.current.rotation.z,
          forkBiteActive ? 0.42 : 0.78,
          0.1
        );
      }
    } else if (forkRef.current) {
      forkRef.current.visible = false;
    }

    // 3. Chapter 04: Toyhouse (L) Box Unfolding -> Closing around the Cake
    if (boxGroupRef.current) {
      const ch4 = THREE.MathUtils.smoothstep(p, 0.72, 0.83);
      boxGroupRef.current.visible = ch4 > 0.02;
      boxGroupRef.current.position.y = THREE.MathUtils.lerp(-1.5, -0.84, ch4);
      boxGroupRef.current.rotation.y = THREE.MathUtils.lerp(
        -0.42,
        0.28,
        THREE.MathUtils.smoothstep(p, 0.74, 0.96)
      );

      if (roofFlapRef.current) {
        const closeProgress = THREE.MathUtils.smoothstep(p, 0.84, 0.98);
        roofFlapRef.current.rotation.x = THREE.MathUtils.lerp(-0.92, -0.02, closeProgress);
      }
    }
  });

  return (
    <group ref={rootRef}>
      {/* Hero Signature Celebration Cake (.glb) firmly seated on Porcelain Stand */}
      <group ref={heroCakeRef} position={[0, -0.96, 0]}>
        <PorcelainPedestal position={[0, 0, 0]} radius={1.28} />
        <NormalizedGLBMesh
          url="/models/v2/hero-signature-cake.glb"
          targetSize={2.02}
          position={[0, 0.32, 0]}
        />

        {/* Birthday Wish Candle visibly crowning the Cake Top (above cake surface y~1.88) */}
        <group position={[0, 2.02, 0]}>
          <mesh castShadow>
            <cylinderGeometry args={[0.055, 0.055, 0.46, 24]} />
            <meshPhysicalMaterial color="#5ECAE7" roughness={0.25} clearcoat={0.55} />
          </mesh>
          <mesh position={[0, 0.25, 0]}>
            <cylinderGeometry args={[0.01, 0.01, 0.06, 8]} />
            <meshBasicMaterial color="#3A2A09" />
          </mesh>
          <mesh ref={flameRef} position={[0, 0.35, 0]}>
            <coneGeometry args={[0.075, 0.22, 16]} />
            <meshBasicMaterial color="#FAF076" />
          </mesh>
          <pointLight ref={candleLightRef} position={[0, 0.45, 0]} color="#FFE787" distance={4.5} decay={2} />
        </group>
      </group>

      {/* Chapter 03: Separated 5-Layer Haute Patisserie Anatomy */}
      <group ref={anatomyRef} visible={false}>
        {/* Porcelain Plate Base */}
        <mesh position={[0, -1.36, 0]} receiveShadow>
          <cylinderGeometry args={[1.45, 1.32, 0.07, 64]} />
          <meshPhysicalMaterial color="#FFFDF9" roughness={0.2} clearcoat={0.7} />
        </mesh>

        {/* L1: Almond Feuilletine Praline Base */}
        <group ref={(el) => { layerRefs.current[0] = el; }}>
          <mesh castShadow receiveShadow>
            <cylinderGeometry args={[1.24, 1.26, 0.14, 64]} />
            <meshStandardMaterial color="#B67B43" roughness={0.82} />
          </mesh>
        </group>

        {/* L2: Madagascar Vanilla Genoise Sponge */}
        <group ref={(el) => { layerRefs.current[1] = el; }}>
          <mesh castShadow receiveShadow>
            <cylinderGeometry args={[1.22, 1.22, 0.26, 64]} />
            <meshStandardMaterial color="#F7E4AE" roughness={0.78} />
          </mesh>
        </group>

        {/* L3: Wild Da Lat Strawberry Compote Gelee */}
        <group ref={(el) => { layerRefs.current[2] = el; }}>
          <mesh castShadow receiveShadow>
            <cylinderGeometry args={[1.18, 1.18, 0.15, 64]} />
            <meshPhysicalMaterial
              color="#D91E5B"
              roughness={0.08}
              clearcoat={1}
              transmission={0.28}
              thickness={0.8}
            />
          </mesh>
        </group>

        {/* L4: Echire AOP Mascarpone Whipped Cream */}
        <group ref={(el) => { layerRefs.current[3] = el; }}>
          <mesh castShadow receiveShadow>
            <cylinderGeometry args={[1.25, 1.25, 0.24, 64]} />
            <meshPhysicalMaterial color="#FFF6EE" roughness={0.34} clearcoat={0.18} />
          </mesh>
        </group>

        {/* L5: Pink Lambeth Piping Ring & Glossy Stemmed Ruby Cherries */}
        <group ref={(el) => { layerRefs.current[4] = el; }}>
          <mesh rotation={[Math.PI / 2, 0, 0]} castShadow>
            <torusGeometry args={[1.12, 0.11, 24, 64]} />
            <meshPhysicalMaterial color="#ED3995" roughness={0.32} clearcoat={0.25} />
          </mesh>
          <mesh position={[0, -0.02, 0]} castShadow>
            <cylinderGeometry args={[1.12, 1.12, 0.08, 48]} />
            <meshPhysicalMaterial color="#FFF6EE" roughness={0.32} />
          </mesh>
          {[0, 1, 2, 3, 4, 5].map((i) => {
            const ang = (i / 6) * Math.PI * 2;
            const cx = Math.cos(ang) * 0.86;
            const cz = Math.sin(ang) * 0.86;
            return (
              <group key={i} position={[cx, 0.13, cz]}>
                <mesh castShadow>
                  <sphereGeometry args={[0.115, 24, 24]} />
                  <meshPhysicalMaterial
                    color="#B8002E"
                    roughness={0.04}
                    clearcoat={1}
                    clearcoatRoughness={0.02}
                  />
                </mesh>
                {/* Angled Curved Green Stem */}
                <mesh position={[0.03, 0.14, 0.01]} rotation={[0.12, 0, -0.32]}>
                  <cylinderGeometry args={[0.009, 0.013, 0.2, 8]} />
                  <meshStandardMaterial color="#4A6B22" roughness={0.45} />
                </mesh>
              </group>
            );
          })}
        </group>
      </group>

      {/* Sculpted Gold & Pastel Porcelain Dessert Fork (stays stationary on the right, never spins behind cake) */}
      <group ref={forkRef} visible={false} position={[1.72, 0.34, 0.45]} rotation={[0.25, 0.18, 0.78]} scale={1.38}>
        {/* Handle */}
        <mesh position={[0.35, 0, 0]} castShadow rotation={[0, 0, Math.PI / 2]}>
          <cylinderGeometry args={[0.036, 0.046, 0.72, 16]} />
          <meshPhysicalMaterial color="#5ECAE7" roughness={0.22} clearcoat={0.8} />
        </mesh>
        {/* Gold Neck */}
        <mesh position={[-0.12, 0, 0]} castShadow rotation={[0, 0, Math.PI / 2]}>
          <cylinderGeometry args={[0.024, 0.03, 0.28, 16]} />
          <meshStandardMaterial color="#DFB848" roughness={0.2} metalness={0.75} />
        </mesh>
        {/* Fork Tines */}
        {[-0.04, 0, 0.04].map((zOff, idx) => (
          <mesh key={idx} position={[-0.36, 0, zOff]} castShadow>
            <boxGeometry args={[0.26, 0.018, 0.016]} />
            <meshStandardMaterial color="#DFB848" roughness={0.2} metalness={0.75} />
          </mesh>
        ))}
      </group>

      {/* Chapter 04: Authentic Toyhouse (L) Signature Box */}
      <group ref={boxGroupRef} visible={false} scale={0.86}>
        <mesh position={[0, -0.02, 0]} receiveShadow>
          <boxGeometry args={[1.95, 0.05, 1.95]} />
          <meshStandardMaterial color="#A8E8F7" roughness={0.68} />
        </mesh>
        {/* Back, Left, Right Toyhouse Walls with Starry Artwork */}
        <mesh position={[0, 0.8, -0.96]} castShadow>
          <boxGeometry args={[1.95, 1.6, 0.04]} />
          <meshStandardMaterial color="#FFFDFB" roughness={0.68} />
        </mesh>
        <mesh position={[-0.96, 0.8, 0]} castShadow>
          <boxGeometry args={[0.04, 1.6, 1.92]} />
          <meshStandardMaterial map={boxSideTex || undefined} roughness={0.68} />
        </mesh>
        <mesh position={[0.96, 0.8, 0]} castShadow>
          <boxGeometry args={[0.04, 1.6, 1.92]} />
          <meshStandardMaterial map={boxSideTex || undefined} roughness={0.68} />
        </mesh>
        {/* Front Storefront Wall with Winking Window Eyes & Stars */}
        <mesh position={[0, 0.8, 0.96]} castShadow>
          <boxGeometry args={[1.95, 1.6, 0.04]} />
          <meshStandardMaterial map={boxFrontTex || undefined} roughness={0.68} />
        </mesh>
        {/* Articulated Hot Magenta #ED3995 Hinged Roof Lid (matte cardstock) */}
        <group ref={roofFlapRef} position={[0, 1.6, -0.96]}>
          <mesh position={[0, 0.03, 0.98]} castShadow>
            <boxGeometry args={[2.04, 0.05, 2.02]} />
            <meshStandardMaterial color="#ED3995" roughness={0.76} metalness={0.0} />
          </mesh>
          <mesh position={[0, -0.18, 1.98]} castShadow>
            <boxGeometry args={[2.04, 0.42, 0.045]} />
            <meshStandardMaterial color="#ED3995" roughness={0.76} metalness={0.0} />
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
  const [isDesktop, setIsDesktop] = useState<boolean>(false);

  const activeMascotInfo = MASCOT_MODELS.find((m) => m.id === selectedMascot) || MASCOT_MODELS[0];

  useEffect(() => {
    if (typeof window === "undefined") return;
    const mq = window.matchMedia("(min-width: 1024px)");
    const preloadDesktopModels = () => {
      useGLTF.preload("/models/v2/hero-signature-cake.glb");
      useGLTF.preload("/models/v2/mascot-cat-y2k.glb");
      useGLTF.preload("/models/v2/mascot-puppy-bow.glb");
      useGLTF.preload("/models/v2/mascot-bunny-cream.glb");
      useGLTF.preload("/models/v2/mascot-bear-blanket.glb");
      useGLTF.preload("/models/v2/pastry-croissant-bow.glb");
      useGLTF.preload("/models/v2/pastry-cinnamon-roll.glb");
      useGLTF.preload("/models/v2/pastry-egg-tart.glb");
    };
    setIsDesktop(mq.matches);
    if (mq.matches) preloadDesktopModels();
    const onChange = (e: MediaQueryListEvent) => {
      setIsDesktop(e.matches);
      if (e.matches) preloadDesktopModels();
    };
    mq.addEventListener("change", onChange);
    return () => mq.removeEventListener("change", onChange);
  }, []);

  // GSAP ScrollTrigger Scrubbing (re-initializes cleanly once desktop sticky canvas mounts)
  useEffect(() => {
    if (!containerRef.current || !isDesktop) return;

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
            const ch1 = 1 - THREE.MathUtils.smoothstep(p, 0.15, 0.25);
            setChapter1Weight(ch1);

            if (p < 0.25) setActiveChapter(1);
            else if (p < 0.52) setActiveChapter(2);
            else if (p < 0.77) setActiveChapter(3);
            else setActiveChapter(4);
          },
        });
      });

      mm.add("(prefers-reduced-motion: reduce)", () => {
        scrollProgressRef.current = 0;
        setChapter1Weight(1);
      });
    }, containerRef);

    const rafId = requestAnimationFrame(() => ScrollTrigger.refresh());
    return () => {
      cancelAnimationFrame(rafId);
      ctx.revert();
    };
  }, [isDesktop]);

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
      {/* Right-Edge Minimalist Architectural Chapter Rail (2XL only to keep 1440px 3D stage unobstructed) */}
      <aside
        aria-label="Điều hướng chương"
        className={`hidden 2xl:flex fixed right-4 top-1/2 -translate-y-1/2 z-30 flex-col items-end gap-2.5 p-2.5 rounded-2xl bg-[#FFF9F5]/90 backdrop-blur-xs border border-[#544013]/10 transition-opacity duration-300 ${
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

      {/* DESKTOP Persistent Sticky Spatial 3D Stage (mounted only on lg+ to avoid hidden WebGL on mobile) */}
      {isDesktop && (
      <div className="hidden lg:block sticky top-0 h-screen w-full pointer-events-none z-10 overflow-hidden">
        <div className="w-[56%] h-full ml-auto pointer-events-auto">
          <Canvas
            shadows
            dpr={[1, 1.75]}
            camera={{ position: [0, 1.55, 6.1], fov: 36 }}
            gl={{ antialias: true, alpha: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 0.92 }}
          >
            <ambientLight intensity={0.48} color="#FFF9F5" />
            <directionalLight
              position={[4, 7, 5]}
              intensity={1.15}
              color="#FFF8F0"
              castShadow
              shadow-mapSize-width={1024}
              shadow-mapSize-height={1024}
            />
            <directionalLight position={[-4, 3, -2]} intensity={0.45} color="#E188B7" />
            <pointLight position={[0, 2.5, 2.5]} intensity={0.25} color="#5ECAE7" />

            <Suspense
              fallback={
                <Html center>
                  <div className="px-4 py-2 rounded-full bg-white/90 border border-[#ED3995]/20 text-[11px] font-bold text-[#544013] whitespace-nowrap">
                    Đang bày bàn tiệc bánh 3D...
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
                opacity={0.24}
                scale={8.5}
                blur={2.4}
                far={4}
                color="#544013"
              />
            </Suspense>

            <OrbitControls
              enableZoom={false}
              enablePan={false}
              minPolarAngle={Math.PI / 3.4}
              maxPolarAngle={Math.PI / 2.05}
            />
          </Canvas>
        </div>
      </div>
      )}

      {/* Scrolling Editorial Narrative Overlay */}
      <div className={`relative z-20 pointer-events-none ${isDesktop ? "lg:-mt-[100vh]" : ""}`}>
        {/* ═══════════════════════════════════════════════════════════════
            CHAPTER 01: WELCOME HOME — THE LITTLE TOY HOUSE & ANIMAL PARTY
           ═══════════════════════════════════════════════════════════════ */}
        <section
          id="story"
          className="min-h-screen max-w-7xl mx-auto px-4 sm:px-6 lg:px-10 pt-28 sm:pt-32 lg:pt-36 pb-24 lg:pb-20 flex flex-col justify-center"
        >
          <div className="max-w-xl pointer-events-auto" data-chapter-reveal>
            <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white border border-[#ED3995]/20 shadow-xs mb-5">
              <WishesHouseStarIcon size={15} className="text-[#ED3995]" />
              <span className="text-[10.5px] font-black uppercase tracking-[0.18em] text-[#544013]">
                01 • THE LITTLE TOY HOUSE
              </span>
              <span className="px-2 py-0.5 rounded-full bg-[#ED3995] text-white text-[9.5px] font-black tracking-wider">
                28 THẢO ĐIỀN
              </span>
            </div>

            <h1 className="text-4xl sm:text-5xl lg:text-[56px] font-black text-[#544013] font-display leading-[1.06] tracking-tight">
              Ngôi Nhà Nhỏ
              <span className="block text-[#ED3995] font-serif-swash font-normal mt-1">
                Nơi Điều Ước Hóa Vị Ngọt.
              </span>
            </h1>

            <p className="mt-4 text-sm sm:text-base text-[#544013]/80 leading-relaxed max-w-lg font-sans">
              Chào mừng bạn bước vào <strong>WISHES</strong> — tiệm bánh ngọt thủ công bơ Pháp Échiré kết hợp nghệ thuật điêu khắc bánh sinh nhật. Bốn nhân vật <strong>Animal Party</strong> là 4 chủ tiệc đại diện cho 4 dòng bánh tạo hình biểu tượng trên bàn tiệc kẻ caro Gingham mỗi sớm.
            </p>

            {/* Mobile/Tablet Rich Storefront + Animal Party Visual (never blank on < lg) */}
            <div className="lg:hidden mt-6 grid grid-cols-2 gap-3">
              <div className="relative aspect-square rounded-3xl overflow-hidden border border-[#544013]/10 bg-white shadow-sm">
                <Image
                  src="/assets/v2-studio/toyhouse-storefront.png"
                  alt="Tiệm bánh Wishes Ngôi Nhà Nhỏ Thảo Điền"
                  fill
                  priority
                  sizes="(max-width: 1024px) 48vw, 320px"
                  className="object-cover"
                />
              </div>
              <div className="relative aspect-square rounded-3xl overflow-hidden border border-[#544013]/10 bg-white shadow-sm">
                <Image
                  src="/assets/v2-studio/animal-party-table.png"
                  alt="Bàn tiệc bánh ngọt Animal Party trên khăn caro Gingham"
                  fill
                  priority
                  sizes="(max-width: 1024px) 48vw, 320px"
                  className="object-cover"
                />
              </div>
            </div>

            {/* Interactive Animal Party Story Selector */}
            <div className="mt-6">
              <p className="text-[10.5px] font-black uppercase tracking-[0.16em] text-[#544013]/60 mb-2.5">
                CHẠM CHỌN CHỦ TIỆC ĐỂ XEM MẪU BÁNH TẠO HÌNH TƯƠNG ỨNG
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
                          : "bg-white/95 text-[#544013]/85 border-[#544013]/15 hover:border-[#ED3995]"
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

              {/* Active Character Bakery Story Strip */}
              <div className="mt-3 p-3.5 rounded-2xl bg-white/95 border border-[#544013]/10 flex items-center justify-between gap-3">
                <div className="min-w-0">
                  <p className="text-xs font-black text-[#ED3995]">{activeMascotInfo.cakeTitle}</p>
                  <p className="text-xs text-[#544013]/75 mt-0.5 leading-snug">{activeMascotInfo.story}</p>
                </div>
                <Link
                  href={`/cake-lab/?preset=${encodeURIComponent(activeMascotInfo.presetId)}`}
                  prefetch={false}
                  className="shrink-0 px-3 py-1.5 rounded-full bg-[#FFF9F5] hover:bg-[#ED3995] text-[#544013] hover:text-white border border-[#544013]/15 text-[11px] font-bold transition-colors"
                >
                  Xem Bánh 3D
                </Link>
              </div>
            </div>

            {/* Clean Editorial Primary Actions */}
            <div className="mt-7 flex flex-wrap items-center gap-3.5">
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

            {/* Boutique Storefront Miniature Anchor */}
            <div className="hidden lg:flex mt-8 items-center gap-4 p-3 rounded-2xl bg-white/90 border border-[#544013]/10 max-w-md shadow-xs">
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
                  BÚT TÍCH THỦ CÔNG • NƯỚNG TƯƠI MỖI SÁNG
                </p>
                <p className="text-xs font-bold text-[#544013] leading-snug mt-0.5">
                  Cuộn nhẹ xuống để thắp nến điều ước &amp; khám phá cấu trúc 5 tầng bánh bơ Pháp.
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
          className="scroll-mt-24 min-h-screen max-w-7xl mx-auto px-4 sm:px-6 lg:px-10 pt-28 pb-16 lg:py-24 flex flex-col justify-center relative"
        >
          <div className="grid grid-cols-1 md:grid-cols-12 lg:block gap-8 items-center">
          {/* Mobile/Tablet Hero Cake Visual */}
          <div className="lg:hidden md:col-span-5 md:order-2 pointer-events-auto">
            <div className="relative max-w-md mx-auto aspect-square rounded-3xl overflow-hidden border border-[#544013]/10 bg-white shadow-sm">
              <Image
                src="/assets/v2-studio/hero-signature-cake.png"
                alt="Bánh kem Wishes Signature Lambeth Cherry"
                fill
                sizes="(max-width: 1024px) 92vw, 440px"
                className="object-cover"
              />
              <div className="absolute top-3 left-3 px-3 py-1 rounded-full bg-white/95 border border-[#ED3995]/25 text-[10px] font-black uppercase tracking-wider text-[#ED3995] flex items-center gap-1.5">
                <WishesCandleIcon size={13} accentColor={candleLit ? "#FAF076" : "#E5E7EB"} />
                <span>{candleLit ? "Ngọn nến đang thắp sáng" : "Đã gửi điều ước"}</span>
              </div>
            </div>
          </div>

          <div
            aria-hidden="true"
            className="hidden lg:block absolute left-8 top-1/2 -translate-y-1/2 text-[120px] xl:text-[152px] font-black font-display leading-[0.86] tracking-tighter text-[#ED3995]/[0.055] select-none pointer-events-none"
          >
            MAKE A
            <br />
            WISH.
          </div>

          <div className="max-w-lg md:col-span-7 md:order-1 pointer-events-auto relative z-10" data-chapter-reveal>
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

            <div className="mt-6 space-y-3">
              <input
                type="text"
                maxLength={60}
                value={wishMessage}
                onChange={(e) => setWishMessage(e.target.value)}
                placeholder="Nhập điều ước của bạn hôm nay..."
                className="w-full px-4 py-3 rounded-2xl bg-white border border-[#544013]/15 text-xs sm:text-sm font-bold text-[#544013] placeholder:text-[#544013]/40 focus:border-[#ED3995] focus:outline-none"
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
          </div>
        </section>

        {/* ═══════════════════════════════════════════════════════════════
            CHAPTER 03: TAKE A BITE — ZERO-GRAVITY INGREDIENT BALLET
           ═══════════════════════════════════════════════════════════════ */}
        <section
          id="ballet"
          className="scroll-mt-24 min-h-screen max-w-7xl mx-auto px-4 sm:px-6 lg:px-10 pt-28 pb-16 lg:py-24 flex flex-col justify-center relative"
        >
          <div className="grid grid-cols-1 md:grid-cols-12 lg:block gap-8 items-center">
          {/* Mobile/Tablet Ingredient Ballet Visual */}
          <div className="lg:hidden md:col-span-5 md:order-2 pointer-events-auto">
            <div className="relative max-w-md mx-auto aspect-square rounded-3xl overflow-hidden border border-[#544013]/10 bg-white shadow-sm">
              <Image
                src="/assets/v2-studio/ingredient-ballet-anatomy.png"
                alt="Giải phẫu 5 tầng bánh kem Wishes"
                fill
                sizes="(max-width: 1024px) 92vw, 440px"
                className="object-cover"
              />
            </div>
          </div>

          <div className="max-w-lg md:col-span-7 md:order-1 pointer-events-auto relative z-10" data-chapter-reveal>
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
                    <p className="text-[10.5px] text-[#544013]/60">{layer.spec}</p>
                  </div>
                </div>
              ))}
            </div>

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
          </div>
        </section>

        {/* ═══════════════════════════════════════════════════════════════
            CHAPTER 04: TAKE THE WISH HOME — PACKAGING & 3D ATELIER GATEWAY
           ═══════════════════════════════════════════════════════════════ */}
        <section
          id="unbox"
          className="scroll-mt-24 min-h-screen max-w-7xl mx-auto px-4 sm:px-6 lg:px-10 pt-28 pb-16 lg:py-24 flex flex-col justify-center"
        >
          <div className="grid grid-cols-1 md:grid-cols-12 lg:block gap-8 items-center">
          {/* Mobile/Tablet Toyhouse Packaging Hero Visual */}
          <div className="lg:hidden md:col-span-5 md:order-2 pointer-events-auto">
            <div className="relative max-w-md mx-auto aspect-square rounded-3xl overflow-hidden border border-[#544013]/10 bg-white shadow-sm">
              <Image
                src="/assets/v2-studio/toyhouse-packaging-hero.png"
                alt="Hộp bánh Ngôi Nhà Nhỏ Wishes và bộ quà tặng"
                fill
                sizes="(max-width: 1024px) 92vw, 440px"
                className="object-cover"
              />
            </div>
          </div>

          <div className="max-w-xl md:col-span-7 md:order-1 pointer-events-auto" data-chapter-reveal>
            <div className="inline-flex items-center gap-2 text-[11px] font-black uppercase tracking-[0.22em] text-[#ED3995] mb-3">
              <WishesHouseBoxIcon size={16} className="text-[#ED3995]" />
              <span>04 • TAKE THE WISH HOME</span>
            </div>

            <h2 className="text-3xl sm:text-4xl lg:text-5xl font-black text-[#544013] font-display leading-[1.1]">
              Gói Trọn Điều Ước Trong Ngôi Nhà Nhỏ Mang Về.
            </h2>

            <p className="mt-4 text-sm sm:text-base text-[#544013]/75 leading-relaxed font-sans">
              Chiếc bánh lướt nhẹ vào hộp <strong>Ngôi Nhà Size (L)</strong> với mái ngói hồng <code>#ED3995</code>, ô cửa sổ mắt nháy tinh nghịch và 5 món quà lưu niệm thủ công (khăn trải bàn Gingham, muỗng linh thú, nến sao, dĩa sứ &amp; brochure gấp zíc-zắc).
            </p>

            <div className="mt-8 grid grid-cols-1 sm:grid-cols-2 gap-4">
              <Link
                href="/cake-lab"
                prefetch={false}
                className="group p-5 rounded-3xl bg-white border border-[#544013]/12 hover:border-[#ED3995] transition-all shadow-xs hover:shadow-md flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between text-[#ED3995] mb-3">
                    <WishesCakeIcon size={22} />
                    <span className="text-[10px] font-black uppercase tracking-wider text-[#ED3995]/80">
                      Tùy Biến 3D
                    </span>
                  </div>
                  <h3 className="text-base font-black text-[#544013] font-display group-hover:text-[#ED3995] transition-colors">
                    Xưởng Tạo Bánh 3D
                  </h3>
                  <p className="mt-1 text-xs text-[#544013]/70 leading-relaxed">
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
                    <span className="text-[10px] font-black uppercase tracking-wider text-[#544013]/60">
                      Bao Bì &amp; Quà Tặng
                    </span>
                  </div>
                  <h3 className="text-base font-black text-[#544013] font-display group-hover:text-[#5ECAE7] transition-colors">
                    Thế Giới Bao Bì 3D
                  </h3>
                  <p className="mt-1 text-xs text-[#544013]/70 leading-relaxed">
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
          </div>
        </section>
      </div>
    </div>
  );
}
