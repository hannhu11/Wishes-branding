"use client";

import React, { Suspense, useEffect, useMemo, useRef, useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { Canvas, useFrame } from "@react-three/fiber";
import { ContactShadows, OrbitControls, useGLTF } from "@react-three/drei";
import StudioLightEnvironment from "@/components/common/StudioLightEnvironment";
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
import {
  RealisticCherry,
  createArtisanalCakeGeometry,
  createCrumbBumpMap,
  createFrostingBumpMap,
  createLambethShellGeometry,
} from "@/components/cake-lab/PastryGeometries";

if (typeof window !== "undefined") {
  gsap.registerPlugin(ScrollTrigger);
}

const SIGNATURE_CAKE_COLLECTIONS = [
  {
    id: "cat",
    name: "Mèo Kính Sao",
    cakeTitle: "Bánh Kem Mèo Ngầu Kính Sao",
    story: "Bánh kem tạo hình chú mèo kính ngôi sao Y2K phủ kem bơ mộc & cốt vani dâu tây.",
    presetId: "preset-cat-y2k",
    color: "#ED3995",
    image: "/assets/lookbook-v2/cake_02.png?v=25",
    price: "485.000đ",
  },
  {
    id: "puppy",
    name: "Cún Nơ Xanh",
    cakeTitle: "Bánh Kem Cún Bông Nơ Lụa",
    story: "Bánh điêu khắc cún lông xù thủ công từng sợi kem bơ Échiré, điểm cherry ruby tươi.",
    presetId: "preset-puppy-bow",
    color: "#5ECAE7",
    image: "/assets/lookbook-v2/cake_04.png?v=25",
    price: "495.000đ",
  },
  {
    id: "bunny",
    name: "Thỏ Kem Dâu",
    cakeTitle: "Bánh Kem Thỏ Tai Dài Coquette",
    story: "Cốt nhung dâu tây dịu nhẹ phủ ruy-băng hồng phấn ngọt ngào cho tiệc sinh nhật.",
    presetId: "preset-bunny-harajuku",
    color: "#E188B7",
    image: "/assets/lookbook-v2/cake_13.png?v=25",
    price: "485.000đ",
  },
  {
    id: "bear",
    name: "Gấu Chăn Ấm",
    cakeTitle: "Bánh Quy Gấu Ngủ Đắp Chăn",
    story: "Bánh quy bơ Pháp giòn thơm với chú gấu nhỏ đắp chăn kem đường cốm sao pastel.",
    presetId: "preset-cookie-bear",
    color: "#CBDB2C",
    image: "/assets/lookbook-v2/cake_05.png?v=25",
    price: "245.000đ",
  },
];

function NormalizedGLBMesh({
  url,
  targetSize = 1.2,
  position = [0, 0, 0],
  rotation = [0, 0, 0],
  onReady,
}: {
  url: string;
  targetSize?: number;
  position?: [number, number, number];
  rotation?: [number, number, number];
  onReady?: () => void;
}) {
  const { scene } = useGLTF(url);

  useEffect(() => {
    onReady?.();
  }, [onReady]);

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

  return (
    <group position={position} rotation={rotation}>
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
 * Continuous 4-Chapter Spatial Bakery Stage (Single Hero GLB + 5-Layer Ballet + Toyhouse Box L)
 * Zero scroll-triggered React re-renders: all interpolation reads scrollProgressRef inside useFrame.
 */
function ContinuousBakeryStage({
  scrollProgressRef,
  candleLit,
  forkBiteActive,
  onCakeReady,
}: {
  scrollProgressRef: React.MutableRefObject<number>;
  candleLit: boolean;
  forkBiteActive: boolean;
  onCakeReady: () => void;
}) {
  const heroCakeRef = useRef<THREE.Group>(null);
  const pedestalRef = useRef<THREE.Group>(null);
  const candleGroupRef = useRef<THREE.Group>(null);
  const flameRef = useRef<THREE.Mesh>(null);
  const candleLightRef = useRef<THREE.PointLight>(null);
  const ginghamTableRef = useRef<THREE.Mesh>(null);
  const anatomyRef = useRef<THREE.Group>(null);
  const layerRefs = useRef<(THREE.Group | null)[]>([]);
  const forkRef = useRef<THREE.Group>(null);
  const boxGroupRef = useRef<THREE.Group>(null);
  const roofFlapRef = useRef<THREE.Group>(null);

  const ginghamTex = useMemo(() => {
    if (typeof document === "undefined") return null;
    const c = document.createElement("canvas");
    c.width = 256;
    c.height = 256;
    const ctx = c.getContext("2d");
    if (ctx) {
      ctx.fillStyle = "#FFF8F2";
      ctx.fillRect(0, 0, 256, 256);
      ctx.fillStyle = "rgba(237, 57, 149, 0.16)";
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
    t.repeat.set(5, 5);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, []);

  // Authentic Toyhouse Box (L) Front Storefront Texture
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
    ctx.strokeStyle = "rgba(84, 64, 19, 0.14)";
    ctx.lineWidth = 4;
    ctx.strokeRect(2, 2, 508, 436);

    ctx.fillStyle = "#ED3995";
    ctx.font = "900 24px Montserrat, sans-serif";
    ctx.fillText("WISHES", 376, 50);
    drawStar(ctx, 356, 42, 13, 5.5, "#ED3995");
    ctx.fillStyle = "#3E3A39";
    ctx.fillRect(92, 138, 86, 22);
    ctx.fillRect(334, 138, 86, 22);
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
    t.anisotropy = 4;
    return t;
  }, []);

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
    drawStar(ctx, 72, 392, 28, 13, "#CBDB2C");
    drawStar(ctx, 160, 382, 22, 10, "#FE82DE");
    drawStar(ctx, 256, 390, 30, 14, "#5ECAE7");
    drawStar(ctx, 355, 384, 24, 11, "#FAF076");
    drawStar(ctx, 442, 394, 26, 12, "#75C7A1");

    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 4;
    return t;
  }, []);

  // --- Chapter 03 Haute Patisserie Procedural Materials & Geometries (No heavy transmission passes) ---
  const frostingBumpMap = useMemo(() => createFrostingBumpMap(), []);
  const crumbBumpMap = useMemo(() => createCrumbBumpMap(), []);

  const layerGeoms = useMemo(() => {
    const withPlanarCapUVs = (srcGeom: THREE.BufferGeometry) => {
      const g = srcGeom.clone();
      const pos = g.attributes.position;
      const norm = g.attributes.normal;
      const uv = g.attributes.uv;
      if (pos && norm && uv) {
        for (let i = 0; i < pos.count; i++) {
          if (Math.abs(norm.getY(i)) > 0.65) {
            uv.setXY(i, pos.getX(i) * 0.42 + 0.5, pos.getZ(i) * 0.42 + 0.5);
          }
        }
        uv.needsUpdate = true;
      }
      return g;
    };
    return {
      feuilletine: withPlanarCapUVs(createArtisanalCakeGeometry(1.24, 0.14, 0.032)),
      sponge: withPlanarCapUVs(createArtisanalCakeGeometry(1.22, 0.26, 0.022)),
      compote: withPlanarCapUVs(createArtisanalCakeGeometry(1.18, 0.14, 0.036)),
      cream: withPlanarCapUVs(createArtisanalCakeGeometry(1.24, 0.22, 0.048)),
      crownBase: withPlanarCapUVs(createArtisanalCakeGeometry(1.14, 0.16, 0.038)),
      lambethShell: createLambethShellGeometry(0.068, 0.28),
      innerShell: createLambethShellGeometry(0.044, 0.19),
    };
  }, []);

  const { feuilletineTex, feuilletineBumpTex } = useMemo(() => {
    if (typeof document === "undefined") {
      return { feuilletineTex: null, feuilletineBumpTex: null };
    }
    const c = document.createElement("canvas");
    c.width = 512;
    c.height = 512;
    const ctx = c.getContext("2d")!;
    const bc = document.createElement("canvas");
    bc.width = 512;
    bc.height = 512;
    const bctx = bc.getContext("2d")!;

    ctx.fillStyle = "#B3743A";
    ctx.fillRect(0, 0, 512, 512);
    bctx.fillStyle = "#707070";
    bctx.fillRect(0, 0, 512, 512);

    let seed = 4219;
    const rand = () => {
      seed = (seed * 1664525 + 1013904223) % 4294967296;
      return seed / 4294967296;
    };

    const waferPalette = ["#D99E5B", "#C68344", "#8E5120", "#E7BC7C", "#A6652E"];
    for (let i = 0; i < 1400; i++) {
      const x = rand() * 512;
      const y = rand() * 512;
      const w = 4 + rand() * 14;
      const h = 2 + rand() * 7;
      const rot = rand() * Math.PI;
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(rot);
      ctx.fillStyle = waferPalette[Math.floor(rand() * waferPalette.length)];
      ctx.fillRect(-w / 2, -h / 2, w, h);
      ctx.restore();

      const bv = Math.floor(110 + rand() * 135);
      bctx.save();
      bctx.translate(x, y);
      bctx.rotate(rot);
      bctx.fillStyle = `rgb(${bv},${bv},${bv})`;
      bctx.fillRect(-w / 2, -h / 2, w, h);
      bctx.restore();
    }

    for (let i = 0; i < 200; i++) {
      const x = rand() * 512;
      const y = rand() * 512;
      const r = 2 + rand() * 3.5;
      ctx.fillStyle = rand() > 0.4 ? "#F1D4A7" : "#6B3A16";
      ctx.beginPath();
      ctx.ellipse(x, y, r * 1.4, r * 0.85, rand() * Math.PI, 0, Math.PI * 2);
      ctx.fill();
      bctx.fillStyle = "#ECECEC";
      bctx.beginPath();
      bctx.arc(x, y, r, 0, Math.PI * 2);
      bctx.fill();
    }

    const tex = new THREE.CanvasTexture(c);
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(2, 2);
    tex.colorSpace = THREE.SRGBColorSpace;

    const btex = new THREE.CanvasTexture(bc);
    btex.wrapS = THREE.RepeatWrapping;
    btex.wrapT = THREE.RepeatWrapping;
    btex.repeat.set(2, 2);

    return { feuilletineTex: tex, feuilletineBumpTex: btex };
  }, []);

  const spongeTex = useMemo(() => {
    if (typeof document === "undefined") return null;
    const c = document.createElement("canvas");
    c.width = 512;
    c.height = 512;
    const ctx = c.getContext("2d")!;
    ctx.fillStyle = "#F5DF9E";
    ctx.fillRect(0, 0, 512, 512);

    const grad = ctx.createLinearGradient(0, 0, 0, 512);
    grad.addColorStop(0, "rgba(210, 145, 68, 0.36)");
    grad.addColorStop(0.18, "rgba(245, 223, 158, 0)");
    grad.addColorStop(0.82, "rgba(245, 223, 158, 0)");
    grad.addColorStop(1, "rgba(205, 138, 60, 0.42)");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 512, 512);

    let seed = 8821;
    const rand = () => {
      seed = (seed * 1664525 + 1013904223) % 4294967296;
      return seed / 4294967296;
    };

    for (let i = 0; i < 850; i++) {
      const x = rand() * 512;
      const y = rand() * 512;
      const r = 0.8 + rand() * 2.8;
      ctx.fillStyle = rand() > 0.35 ? "rgba(182, 132, 62, 0.32)" : "rgba(255, 249, 226, 0.45)";
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    }

    for (let i = 0; i < 280; i++) {
      const x = rand() * 512;
      const y = rand() * 512;
      ctx.fillStyle = "rgba(62, 38, 16, 0.72)";
      ctx.fillRect(x, y, 1.4, 1.4);
    }

    const t = new THREE.CanvasTexture(c);
    t.wrapS = THREE.RepeatWrapping;
    t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(2, 1);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, []);

  const compoteBumpTex = useMemo(() => {
    if (typeof document === "undefined") return null;
    const c = document.createElement("canvas");
    c.width = 256;
    c.height = 256;
    const ctx = c.getContext("2d")!;
    ctx.fillStyle = "#808080";
    ctx.fillRect(0, 0, 256, 256);

    let seed = 1337;
    const rand = () => {
      seed = (seed * 1664525 + 1013904223) % 4294967296;
      return seed / 4294967296;
    };

    for (let i = 0; i < 140; i++) {
      const x = rand() * 256;
      const y = rand() * 256;
      const r = 4 + rand() * 14;
      const g = ctx.createRadialGradient(x, y, 0, x, y, r);
      g.addColorStop(0, "rgba(240,240,240,0.65)");
      g.addColorStop(1, "rgba(128,128,128,0)");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    }
    const t = new THREE.CanvasTexture(c);
    t.wrapS = THREE.RepeatWrapping;
    t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(2, 2);
    return t;
  }, []);

  const anatomyDetails = useMemo(() => {
    let seed = 9001;
    const rand = () => {
      seed = (seed * 1664525 + 1013904223) % 4294967296;
      return seed / 4294967296;
    };

    const crunchNibs = Array.from({ length: 30 }, (_, i) => {
      const ang = (i / 30) * Math.PI * 2 + rand() * 0.14;
      const r = 0.25 + Math.sqrt(rand()) * 0.96;
      return {
        pos: [Math.cos(ang) * r, 0.068 + rand() * 0.014, Math.sin(ang) * r] as [number, number, number],
        rot: [rand() * 0.6, rand() * Math.PI, rand() * 0.6] as [number, number, number],
        scale: [0.055 + rand() * 0.04, 0.022 + rand() * 0.015, 0.04 + rand() * 0.03] as [number, number, number],
        color: i % 3 === 0 ? "#E8C082" : i % 3 === 1 ? "#C98545" : "#9E5B24",
      };
    });

    const strawberryChunks = Array.from({ length: 20 }, (_, i) => {
      const ang = (i / 20) * Math.PI * 2 + rand() * 0.25;
      const r = i < 6 ? 0.28 + rand() * 0.35 : 0.66 + rand() * 0.44;
      return {
        pos: [Math.cos(ang) * r, 0.055 + rand() * 0.022, Math.sin(ang) * r] as [number, number, number],
        rot: [rand() * 0.7, rand() * Math.PI * 2, rand() * 0.7] as [number, number, number],
        scale: [0.085 + rand() * 0.045, 0.055 + rand() * 0.025, 0.075 + rand() * 0.04] as [number, number, number],
        color: i % 2 === 0 ? "#9E0B34" : "#DC1D52",
      };
    });

    const makeShellRing = (count: number, radius: number, y: number) =>
      Array.from({ length: count }, (_, i) => {
        const a1 = (i / count) * Math.PI * 2;
        const a2 = ((i + 1) / count) * Math.PI * 2;
        const x = Math.cos(a1) * radius;
        const z = Math.sin(a1) * radius;
        const dx = Math.cos(a2) * radius - x;
        const dz = Math.sin(a2) * radius - z;
        return {
          pos: [x, y, z] as [number, number, number],
          rotY: Math.atan2(-dz, dx),
        };
      });

    const outerLambeth = makeShellRing(26, 1.12, 0.072);
    const innerLambeth = makeShellRing(24, 0.96, 0.088);

    const sprinkles = Array.from({ length: 14 }, (_, i) => {
      const ang = (i / 14) * Math.PI * 2 + 0.2;
      const r = 0.25 + (i % 3) * 0.22;
      return [Math.cos(ang) * r, 0.085, Math.sin(ang) * r] as [number, number, number];
    });

    return { crunchNibs, strawberryChunks, outerLambeth, innerLambeth, sprinkles };
  }, []);

  useFrame((state, delta) => {
    const p = scrollProgressRef.current;

    // Gingham Table visible in Chapter 01 -> smoothly scales away in Chapter 02
    if (ginghamTableRef.current) {
      const tableVis = 1 - THREE.MathUtils.smoothstep(p, 0.14, 0.28);
      ginghamTableRef.current.visible = tableVis > 0.02;
      ginghamTableRef.current.scale.setScalar(THREE.MathUtils.lerp(0.82, 1, tableVis));
    }

    // Continuous Hero Cake across Ch01-02 (0..0.44) and gliding into Ch04 Box (0.72..1.0)
    // Strictly separated from Ch03 Ballet (0.44..0.72) so meshes never intersect.
    if (heroCakeRef.current) {
      const ch12Exit = THREE.MathUtils.smoothstep(p, 0.38, 0.44);
      const ch12Weight = 1 - ch12Exit;
      const ch4Enter = THREE.MathUtils.smoothstep(p, 0.72, 0.84);
      const closeProgress = THREE.MathUtils.smoothstep(p, 0.87, 0.97);

      const inCh12 = p < 0.44;
      const inCh4 = p >= 0.72 && closeProgress < 0.88;
      heroCakeRef.current.visible = inCh12 || inCh4;

      const scale = inCh4
        ? THREE.MathUtils.lerp(0.62, 0.42, ch4Enter)
        : THREE.MathUtils.lerp(0.95, 1.02, THREE.MathUtils.smoothstep(p, 0.14, 0.30)) *
          THREE.MathUtils.lerp(1.0, 0.08, ch12Exit);
      heroCakeRef.current.scale.setScalar(Math.max(0.05, scale));
      heroCakeRef.current.rotation.y += delta * 0.28;
      heroCakeRef.current.position.y = inCh4
        ? THREE.MathUtils.lerp(0.25, -0.58, ch4Enter)
        : THREE.MathUtils.lerp(-0.88, -0.98, THREE.MathUtils.smoothstep(p, 0.12, 0.26));
    }

    // Porcelain Pedestal stays under Cake during Ch01 & Ch02, hides cleanly before Ch03
    if (pedestalRef.current) {
      pedestalRef.current.visible = p < 0.43;
    }

    // Candle & Warm Flame visible during Chapter 01-02
    const showCandleGroup = p < 0.41;
    if (candleGroupRef.current) {
      candleGroupRef.current.visible = showCandleGroup;
    }
    const showFlame = candleLit && showCandleGroup;
    if (flameRef.current) {
      flameRef.current.visible = showFlame;
      const pulse = 1 + Math.sin(state.clock.elapsedTime * 11) * 0.12;
      flameRef.current.scale.set(pulse * 0.75, pulse * 1.45, pulse * 0.75);
    }
    if (candleLightRef.current) {
      candleLightRef.current.intensity = showFlame
        ? 1.25 + Math.sin(state.clock.elapsedTime * 12) * 0.18
        : 0;
    }

    // Chapter 03: Zero-Gravity 5-Layer Separated Pastry Ballet (strictly p=0.44..0.72)
    if (anatomyRef.current) {
      const ch3Weight =
        THREE.MathUtils.smoothstep(p, 0.44, 0.51) * (1 - THREE.MathUtils.smoothstep(p, 0.66, 0.72));
      anatomyRef.current.visible = ch3Weight > 0.02;
      anatomyRef.current.scale.setScalar(THREE.MathUtils.lerp(0.65, 0.96, ch3Weight));
      anatomyRef.current.rotation.y = state.clock.elapsedTime * 0.2;

      const baseHeights = [-1.02, -0.51, 0.0, 0.51, 1.02];
      layerRefs.current.forEach((layer, idx) => {
        if (!layer) return;
        const floatBob = Math.sin(state.clock.elapsedTime * 1.8 + idx * 0.9) * 0.022 * ch3Weight;
        const targetY = baseHeights[idx] * Math.max(0.45, ch3Weight) + floatBob;
        layer.position.y = THREE.MathUtils.lerp(layer.position.y, targetY, 0.2);
      });

      if (forkRef.current) {
        forkRef.current.visible = ch3Weight > 0.12;
        const targetX = forkBiteActive ? 0.92 : 1.38;
        const targetY = forkBiteActive ? 0.16 : 0.30;
        forkRef.current.position.x = THREE.MathUtils.lerp(forkRef.current.position.x, targetX, 0.12);
        forkRef.current.position.y = THREE.MathUtils.lerp(forkRef.current.position.y, targetY, 0.12);
        forkRef.current.rotation.z = THREE.MathUtils.lerp(
          forkRef.current.rotation.z,
          forkBiteActive ? 0.42 : 0.78,
          0.12
        );
      }
    }

    // Chapter 04: Toyhouse (L) Box Unfolding -> Closing around the Cake (p=0.72..1.0)
    if (boxGroupRef.current) {
      const ch4 = THREE.MathUtils.smoothstep(p, 0.72, 0.82);
      boxGroupRef.current.visible = ch4 > 0.02;
      boxGroupRef.current.position.y = THREE.MathUtils.lerp(-1.25, -0.72, ch4);
      boxGroupRef.current.rotation.y = THREE.MathUtils.lerp(
        -0.36,
        0.24,
        THREE.MathUtils.smoothstep(p, 0.75, 0.96)
      );

      if (roofFlapRef.current) {
        const closeProgress = THREE.MathUtils.smoothstep(p, 0.86, 0.98);
        roofFlapRef.current.rotation.x = THREE.MathUtils.lerp(-1.02, -0.02, closeProgress);
      }
    }
  });

  return (
    <group>
      {/* Subtle Bakery Gingham Tabletop Disc for Chapter 01 */}
      <mesh ref={ginghamTableRef} position={[0, -0.93, 0]} receiveShadow>
        <cylinderGeometry args={[2.15, 2.22, 0.09, 64]} />
        <meshStandardMaterial map={ginghamTex || undefined} roughness={0.8} />
      </mesh>

      {/* Hero Signature Celebration Cake (.glb) firmly seated on Porcelain Stand */}
      <group ref={heroCakeRef} position={[0, -0.88, 0]}>
        <group ref={pedestalRef}>
          <PorcelainPedestal position={[0, 0, 0]} radius={1.24} />
        </group>
        <Suspense fallback={null}>
          <NormalizedGLBMesh
            url="/models/v2/hero-signature-cake.glb"
            targetSize={2.05}
            position={[0, 0.32, 0]}
            onReady={onCakeReady}
          />
        </Suspense>

        {/* Birthday Wish Candle crowning the Cake Top */}
        <group ref={candleGroupRef} position={[0, 1.94, 0]}>
          <mesh castShadow>
            <cylinderGeometry args={[0.04, 0.04, 0.34, 24]} />
            <meshPhysicalMaterial color="#5ECAE7" roughness={0.25} clearcoat={0.55} />
          </mesh>
          <mesh position={[0, 0.19, 0]}>
            <cylinderGeometry args={[0.008, 0.008, 0.05, 8]} />
            <meshBasicMaterial color="#3A2A09" />
          </mesh>
          <mesh ref={flameRef} position={[0, 0.27, 0]} scale={[0.75, 1.45, 0.75]}>
            <sphereGeometry args={[0.055, 16, 16]} />
            <meshBasicMaterial color="#FAF076" />
          </mesh>
          <pointLight
            ref={candleLightRef}
            position={[0, 0.34, 0]}
            color="#FFE787"
            distance={4.5}
            decay={2}
          />
        </group>
      </group>

      {/* Chapter 03: Separated 5-Layer Haute Patisserie Anatomy */}
      <group ref={anatomyRef} visible={false}>
        <group position={[0, -1.36, 0]}>
          <mesh receiveShadow>
            <cylinderGeometry args={[1.46, 1.32, 0.07, 64]} />
            <meshPhysicalMaterial color="#FFFDF9" roughness={0.2} clearcoat={0.75} />
          </mesh>
          <mesh position={[0, 0.036, 0]} rotation={[-Math.PI / 2, 0, 0]}>
            <ringGeometry args={[1.38, 1.44, 64]} />
            <meshStandardMaterial color="#DFB848" metalness={0.68} roughness={0.24} />
          </mesh>
        </group>

        {/* L1: Almond Feuilletine Praline Crunch Base */}
        <group ref={(el) => { layerRefs.current[0] = el; }}>
          <mesh geometry={layerGeoms.feuilletine} castShadow receiveShadow>
            <meshStandardMaterial
              map={feuilletineTex || undefined}
              bumpMap={feuilletineBumpTex || undefined}
              bumpScale={0.045}
              color="#E7BA84"
              roughness={0.78}
            />
          </mesh>
          {anatomyDetails.crunchNibs.map((nib, idx) => (
            <mesh key={idx} position={nib.pos} rotation={nib.rot} scale={nib.scale} castShadow>
              <dodecahedronGeometry args={[1, 0]} />
              <meshStandardMaterial color={nib.color} roughness={0.72} />
            </mesh>
          ))}
        </group>

        {/* L2: Madagascar Vanilla Bean Genoise Sponge */}
        <group ref={(el) => { layerRefs.current[1] = el; }}>
          <mesh geometry={layerGeoms.sponge} castShadow receiveShadow>
            <meshStandardMaterial
              map={spongeTex || undefined}
              bumpMap={crumbBumpMap || undefined}
              bumpScale={0.036}
              color="#FFF6DF"
              roughness={0.86}
            />
          </mesh>
        </group>

        {/* L3: Wild Da Lat Strawberry Compote Gelee (Fast glossy clearcoat without transmission pass) */}
        <group ref={(el) => { layerRefs.current[2] = el; }}>
          <mesh geometry={layerGeoms.compote} castShadow receiveShadow>
            <meshPhysicalMaterial
              color="#C81247"
              roughness={0.06}
              clearcoat={1}
              clearcoatRoughness={0.03}
              bumpMap={compoteBumpTex || undefined}
              bumpScale={0.024}
            />
          </mesh>
          {anatomyDetails.strawberryChunks.map((chunk, idx) => (
            <mesh
              key={idx}
              position={chunk.pos}
              rotation={chunk.rot}
              scale={chunk.scale}
              castShadow
            >
              <dodecahedronGeometry args={[1, 1]} />
              <meshPhysicalMaterial
                color={chunk.color}
                roughness={0.08}
                clearcoat={1}
                clearcoatRoughness={0.03}
              />
            </mesh>
          ))}
        </group>

        {/* L4: Echire AOP Mascarpone Whipped Cream */}
        <group ref={(el) => { layerRefs.current[3] = el; }}>
          <mesh geometry={layerGeoms.cream} castShadow receiveShadow>
            <meshPhysicalMaterial
              color="#FFF8F0"
              roughness={0.3}
              clearcoat={0.22}
              clearcoatRoughness={0.35}
              sheen={0.75}
              sheenRoughness={0.45}
              sheenColor="#FFFDF9"
              bumpMap={frostingBumpMap || undefined}
              bumpScale={0.026}
            />
          </mesh>
          {[0.38, 0.72, 1.02].map((ringR, idx) => (
            <mesh
              key={idx}
              position={[0, 0.105, 0]}
              rotation={[Math.PI / 2, 0, 0]}
              scale={[1, 1, 0.42]}
            >
              <torusGeometry args={[ringR, 0.032, 12, 48]} />
              <meshPhysicalMaterial
                color="#FFFDF8"
                roughness={0.28}
                clearcoat={0.25}
                sheen={0.7}
                sheenColor="#FFFFFF"
              />
            </mesh>
          ))}
        </group>

        {/* L5: Wilton #21 Lambeth Shell Piping Crown & Realistic Cherries */}
        <group ref={(el) => { layerRefs.current[4] = el; }}>
          <mesh geometry={layerGeoms.crownBase} castShadow receiveShadow>
            <meshPhysicalMaterial
              color="#FFF9F3"
              roughness={0.3}
              clearcoat={0.22}
              sheen={0.7}
              sheenColor="#FFFFFF"
              bumpMap={frostingBumpMap || undefined}
              bumpScale={0.02}
            />
          </mesh>
          {anatomyDetails.outerLambeth.map((shell, idx) => (
            <mesh
              key={`outer-${idx}`}
              geometry={layerGeoms.lambethShell}
              position={shell.pos}
              rotation={[0.25, shell.rotY, 0]}
              castShadow
            >
              <meshPhysicalMaterial
                color="#ED3995"
                roughness={0.32}
                clearcoat={0.25}
                sheen={0.55}
                sheenColor="#FFE5F3"
              />
            </mesh>
          ))}
          {anatomyDetails.innerLambeth.map((shell, idx) => (
            <mesh
              key={`inner-${idx}`}
              geometry={layerGeoms.innerShell}
              position={shell.pos}
              rotation={[0.18, shell.rotY, 0]}
              castShadow
            >
              <meshPhysicalMaterial
                color="#5ECAE7"
                roughness={0.3}
                clearcoat={0.28}
                sheen={0.5}
                sheenColor="#E8FAFF"
              />
            </mesh>
          ))}
          {anatomyDetails.sprinkles.map((pos, idx) => (
            <mesh key={`sprinkle-${idx}`} position={pos} castShadow>
              <sphereGeometry args={[0.026, 12, 12]} />
              <meshStandardMaterial color="#FAF076" roughness={0.25} metalness={0.15} />
            </mesh>
          ))}
          {[0, 1, 2, 3, 4, 5].map((i) => {
            const ang = (i / 6) * Math.PI * 2;
            const cx = Math.cos(ang) * 0.72;
            const cz = Math.sin(ang) * 0.72;
            return <RealisticCherry key={`cherry-${i}`} position={[cx, 0.085, cz]} scale={0.86} />;
          })}
        </group>
      </group>

      {/* Sculpted Gold & Pastel Porcelain Dessert Fork */}
      <group
        ref={forkRef}
        visible={false}
        position={[1.38, 0.30, 0.45]}
        rotation={[0.25, 0.18, 0.78]}
        scale={1.12}
      >
        <mesh position={[0.35, 0, 0]} castShadow rotation={[0, 0, Math.PI / 2]}>
          <cylinderGeometry args={[0.036, 0.046, 0.72, 16]} />
          <meshPhysicalMaterial color="#5ECAE7" roughness={0.22} clearcoat={0.8} />
        </mesh>
        <mesh position={[-0.12, 0, 0]} castShadow rotation={[0, 0, Math.PI / 2]}>
          <cylinderGeometry args={[0.024, 0.03, 0.28, 16]} />
          <meshStandardMaterial color="#DFB848" roughness={0.2} metalness={0.75} />
        </mesh>
        {[-0.04, 0, 0.04].map((zOff, idx) => (
          <mesh key={idx} position={[-0.36, 0, zOff]} castShadow>
            <boxGeometry args={[0.26, 0.018, 0.016]} />
            <meshStandardMaterial color="#DFB848" roughness={0.2} metalness={0.75} />
          </mesh>
        ))}
      </group>

      {/* Chapter 04: Authentic Toyhouse (L) Signature Box with Pastel Interior */}
      <group ref={boxGroupRef} visible={false} scale={0.72}>
        <mesh position={[0, -0.02, 0]} receiveShadow>
          <boxGeometry args={[1.95, 0.05, 1.95]} />
          <meshStandardMaterial color="#A8E8F7" roughness={0.68} />
        </mesh>
        <mesh position={[0, 0.8, -0.96]} castShadow>
          <boxGeometry args={[1.95, 1.6, 0.04]} />
          <meshStandardMaterial color="#FFFDFB" roughness={0.68} />
        </mesh>
        <mesh position={[0, 0.8, -0.93]}>
          <boxGeometry args={[1.90, 1.56, 0.015]} />
          <meshStandardMaterial color="#EFB7E4" roughness={0.55} />
        </mesh>
        <mesh position={[-0.96, 0.8, 0]} castShadow>
          <boxGeometry args={[0.04, 1.6, 1.92]} />
          <meshStandardMaterial map={boxSideTex || undefined} roughness={0.68} />
        </mesh>
        <mesh position={[-0.93, 0.8, 0]}>
          <boxGeometry args={[0.015, 1.56, 1.88]} />
          <meshStandardMaterial color="#A8E8F7" roughness={0.55} />
        </mesh>
        <mesh position={[0.96, 0.8, 0]} castShadow>
          <boxGeometry args={[0.04, 1.6, 1.92]} />
          <meshStandardMaterial map={boxSideTex || undefined} roughness={0.68} />
        </mesh>
        <mesh position={[0.93, 0.8, 0]}>
          <boxGeometry args={[0.015, 1.56, 1.88]} />
          <meshStandardMaterial color="#A8E8F7" roughness={0.55} />
        </mesh>
        <mesh position={[0, 0.8, 0.96]} castShadow>
          <boxGeometry args={[1.95, 1.6, 0.04]} />
          <meshStandardMaterial map={boxFrontTex || undefined} roughness={0.68} />
        </mesh>
        <group ref={roofFlapRef} position={[0, 1.6, -0.96]}>
          <mesh position={[0, 0.03, 0.98]} castShadow>
            <boxGeometry args={[2.04, 0.05, 2.02]} />
            <meshStandardMaterial color="#ED3995" roughness={0.76} metalness={0.0} />
          </mesh>
          <mesh position={[0, -0.005, 0.98]}>
            <boxGeometry args={[1.98, 0.02, 1.96]} />
            <meshStandardMaterial color="#A8E8F7" roughness={0.6} />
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
  const activeChapterRef = useRef<number>(1);
  const [activeChapter, setActiveChapter] = useState<number>(1);
  const [railVisible, setRailVisible] = useState<boolean>(true);
  const [stageInView, setStageInView] = useState<boolean>(true);
  const [selectedCollection, setSelectedCollection] = useState<string>("cat");
  const [candleLit, setCandleLit] = useState<boolean>(true);
  const [wishMessage, setWishMessage] = useState<string>("");
  const [wishGranted, setWishGranted] = useState<boolean>(false);
  const [micListening, setMicListening] = useState<boolean>(false);
  const [forkBiteActive, setForkBiteActive] = useState<boolean>(false);
  const [isDesktop, setIsDesktop] = useState<boolean>(false);
  const [heroCakeReady, setHeroCakeReady] = useState<boolean>(false);

  const activeCollection =
    SIGNATURE_CAKE_COLLECTIONS.find((m) => m.id === selectedCollection) ||
    SIGNATURE_CAKE_COLLECTIONS[0];

  useEffect(() => {
    if (typeof window === "undefined") return;
    const mq = window.matchMedia("(min-width: 1024px)");
    const preloadHeroModel = () => {
      useGLTF.preload("/models/v2/hero-signature-cake.glb");
    };
    setIsDesktop(mq.matches);
    if (mq.matches) preloadHeroModel();
    const onChange = (e: MediaQueryListEvent) => {
      setIsDesktop(e.matches);
      if (e.matches) preloadHeroModel();
    };
    mq.addEventListener("change", onChange);
    return () => mq.removeEventListener("change", onChange);
  }, []);

  // Pause WebGL render loop completely when scrollytelling container is scrolled off-screen
  useEffect(() => {
    const el = containerRef.current;
    if (!el || typeof IntersectionObserver === "undefined") return;
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries[0]) {
          setStageInView(entries[0].isIntersecting);
        }
      },
      { rootMargin: "150px 0px" }
    );
    observer.observe(el);
    return () => observer.disconnect();
  }, []);

  // GSAP ScrollTrigger Scrubbing — zero continuous React state updates!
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

            const nextChapter = p < 0.25 ? 1 : p < 0.52 ? 2 : p < 0.77 ? 3 : 4;
            if (nextChapter !== activeChapterRef.current) {
              activeChapterRef.current = nextChapter;
              setActiveChapter(nextChapter);
            }
          },
        });
      });

      mm.add("(prefers-reduced-motion: reduce)", () => {
        scrollProgressRef.current = 0;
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
      {/* Right-Edge Minimalist Chapter Rail */}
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

      {/* DESKTOP Persistent Sticky Spatial 3D Stage (Single Lightweight Hero GLB + Pauses Offscreen) */}
      {isDesktop && (
        <div className="hidden lg:block sticky top-0 h-screen w-full pointer-events-none z-10 overflow-hidden">
          <div className="w-[54%] h-full ml-auto pointer-events-auto relative">
            {/* Soft Warm Studio Halo behind the 3D Cake */}
            <div
              aria-hidden="true"
              className="absolute inset-16 rounded-full bg-[radial-gradient(circle_at_50%_48%,rgba(237,57,149,0.08),rgba(94,202,231,0.06)_45%,transparent_72%)] pointer-events-none"
            />
            {/* Instant Warm Studio Fallback while GLB streams in (never blank!) */}
            {!heroCakeReady && (
              <div className="absolute inset-0 flex items-center justify-center p-14 pointer-events-none">
                <div className="relative w-full max-w-[460px] aspect-square rounded-full overflow-hidden shadow-[0_24px_60px_rgba(84,64,19,0.12)] border border-[#544013]/10">
                  <Image
                    src="/assets/v2-studio/hero-signature-cake.png?v=25"
                    alt="Bánh kem Wishes Signature Lambeth Cherry"
                    fill
                    priority
                    sizes="460px"
                    className="object-cover"
                  />
                </div>
              </div>
            )}
            <Canvas
              shadows
              frameloop={stageInView ? "always" : "never"}
              dpr={[1, 1.5]}
              camera={{ position: [0, 1.45, 5.75], fov: 35 }}
              gl={{
                antialias: true,
                alpha: true,
                powerPreference: "high-performance",
                toneMapping: THREE.ACESFilmicToneMapping,
                toneMappingExposure: 0.94,
              }}
            >
              <ambientLight intensity={0.52} color="#FFF9F5" />
              <directionalLight
                position={[4, 7, 5]}
                intensity={1.15}
                color="#FFF8F0"
                castShadow
                shadow-mapSize-width={512}
                shadow-mapSize-height={512}
              />
              <directionalLight position={[-4, 3, -2]} intensity={0.45} color="#E188B7" />
              <pointLight position={[0, 2.5, 2.5]} intensity={0.25} color="#5ECAE7" />

              <StudioLightEnvironment />
              <ContinuousBakeryStage
                scrollProgressRef={scrollProgressRef}
                candleLit={candleLit}
                forkBiteActive={forkBiteActive}
                onCakeReady={() => setHeroCakeReady(true)}
              />
              <ContactShadows
                frames={1}
                resolution={256}
                position={[0, -0.96, 0]}
                opacity={0.22}
                scale={6.5}
                blur={2.2}
                far={3.5}
                color="#544013"
              />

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
            CHAPTER 01: WELCOME HOME — THE LITTLE TOY HOUSE & SIGNATURE CAKES
           ═══════════════════════════════════════════════════════════════ */}
        <section
          id="story"
          className="min-h-screen max-w-7xl mx-auto px-4 sm:px-6 lg:px-10 pt-24 sm:pt-28 lg:pt-28 pb-12 flex flex-col justify-center"
        >
          <div className="max-w-xl pointer-events-auto">
            <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white border border-[#ED3995]/20 shadow-xs mb-3.5">
              <WishesHouseStarIcon size={15} className="text-[#ED3995]" />
              <span className="text-[10.5px] font-black uppercase tracking-[0.18em] text-[#544013]">
                01 • THE LITTLE TOY HOUSE
              </span>
              <span className="px-2 py-0.5 rounded-full bg-[#ED3995] text-white text-[9.5px] font-black tracking-wider">
                28 THẢO ĐIỀN
              </span>
            </div>

            <h1 className="text-4xl sm:text-5xl lg:text-[50px] font-black text-[#544013] font-display leading-[1.06] tracking-tight">
              Ngôi Nhà Nhỏ
              <span className="block text-[#ED3995] font-serif-swash font-normal mt-1">
                Nơi Điều Ước Hóa Vị Ngọt.
              </span>
            </h1>

            <p className="mt-3 text-sm sm:text-[15px] text-[#544013]/80 leading-relaxed max-w-lg font-sans">
              Tiệm bánh ngọt thủ công sử dụng 100% bơ Pháp Échiré AOP &amp; dâu tây Đà Lạt hái sớm. Mỗi chiếc bánh tại <strong>WISHES</strong> được điêu khắc tinh xảo như một món quà nghệ thuật ấm áp để trao gửi lời chúc trọn vẹn.
            </p>

            {/* Warm Bakery Storefront Editorial Frame (Visible across Desktop, Tablet & Mobile) */}
            <div className="mt-4 rounded-3xl bg-white border border-[#544013]/10 p-2.5 shadow-xs flex flex-col sm:flex-row items-center gap-3.5">
              <div className="relative w-full sm:w-36 aspect-[16/10] sm:aspect-square rounded-2xl overflow-hidden shrink-0 bg-[#FFF3E8]">
                <Image
                  src="/assets/v2-studio/toyhouse-storefront.png?v=25"
                  alt="Tiệm bánh Wishes Ngôi Nhà Nhỏ tại 28 Thảo Điền"
                  fill
                  priority
                  fetchPriority="high"
                  sizes="(max-width: 640px) 92vw, 144px"
                  className="object-cover"
                />
              </div>
              <div className="min-w-0 flex-1 px-1">
                <p className="text-[10px] font-black uppercase tracking-[0.16em] text-[#ED3995]">
                  NƯỚNG TƯƠI MỖI SÁNG • KHÔNG CHẤT BẢO QUẢN
                </p>
                <p className="text-sm font-black text-[#544013] font-display mt-0.5">
                  Ghé Ngôi Nhà Hồng Tại Thảo Điền
                </p>
                <p className="text-xs text-[#544013]/75 leading-relaxed mt-0.5">
                  Thưởng thức bánh ngọt nóng hổi trong hộp quà Ngôi Nhà Đồ Chơi hoặc tự phối 3D chiếc bánh kỷ niệm theo ý thích.
                </p>
              </div>
            </div>

            {/* 4 Signature Sculpted Cake Showcase (Real Cake Photography — Zero Cartoon Mascots) */}
            <div className="mt-4">
              <p className="text-[10.5px] font-black uppercase tracking-[0.16em] text-[#544013]/60 mb-2">
                4 DÒNG BÁNH TẠO HÌNH BIỂU TƯỢNG ĐƯỢC YÊU THÍCH NHẤT
              </p>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                {SIGNATURE_CAKE_COLLECTIONS.map((m) => {
                  const active = selectedCollection === m.id;
                  return (
                    <button
                      key={m.id}
                      type="button"
                      onClick={() => setSelectedCollection(m.id)}
                      className={`p-1.5 rounded-2xl text-left transition-colors border flex flex-col gap-1 ${
                        active
                          ? "bg-white border-[#ED3995] shadow-[0_6px_18px_rgba(237,57,149,0.14)]"
                          : "bg-white/80 border-[#544013]/10 hover:border-[#ED3995]/50"
                      }`}
                    >
                      <div className="relative w-full aspect-[4/3] sm:aspect-square rounded-xl overflow-hidden bg-[#FFF3E8]">
                        <img
                          src={m.image}
                          alt={m.cakeTitle}
                          className="w-full h-full object-cover"
                        />
                      </div>
                      <span className="text-[11px] font-black text-[#544013] truncate px-0.5">
                        {m.name}
                      </span>
                    </button>
                  );
                })}
              </div>

              {/* Active Signature Cake Story Strip */}
              <div className="mt-2.5 p-3 rounded-2xl bg-white border border-[#544013]/10 flex items-center justify-between gap-3">
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <p className="text-xs font-black text-[#ED3995] truncate">
                      {activeCollection.cakeTitle}
                    </p>
                    <span className="text-[10px] font-mono font-bold text-[#544013]/65 shrink-0">
                      {activeCollection.price}
                    </span>
                  </div>
                  <p className="text-xs text-[#544013]/75 mt-0.5 leading-snug line-clamp-1">
                    {activeCollection.story}
                  </p>
                </div>
                <Link
                  href={`/cake-lab/?preset=${encodeURIComponent(activeCollection.presetId)}`}
                  prefetch={false}
                  className="shrink-0 px-3.5 py-2 rounded-full bg-[#FFF9F5] hover:bg-[#ED3995] text-[#544013] hover:text-white border border-[#544013]/15 text-[11px] font-bold transition-colors"
                >
                  Tùy Biến 3D
                </Link>
              </div>
            </div>

            {/* Primary Editorial Actions */}
            <div className="mt-5 flex flex-wrap items-center gap-3.5">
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
          </div>
        </section>

        {/* ═══════════════════════════════════════════════════════════════
            CHAPTER 02: MAKE A WISH — KINETIC POSTER & CANDLE RITUAL
           ═══════════════════════════════════════════════════════════════ */}
        <section
          id="wish"
          className="scroll-mt-24 min-h-screen max-w-7xl mx-auto px-4 sm:px-6 lg:px-10 pt-24 pb-16 lg:py-24 flex flex-col justify-center relative"
        >
          <div className="grid grid-cols-1 md:grid-cols-12 lg:block gap-8 items-center">
            {/* Mobile/Tablet Hero Cake Visual */}
            <div className="lg:hidden md:col-span-5 md:order-2 pointer-events-auto">
              <div className="relative max-w-md mx-auto aspect-square rounded-3xl overflow-hidden border border-[#544013]/10 bg-white shadow-sm">
                <Image
                  src="/assets/v2-studio/hero-signature-cake.png?v=25"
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

            <div className="max-w-lg md:col-span-7 md:order-1 pointer-events-auto relative z-10">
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
          className="scroll-mt-24 min-h-screen max-w-7xl mx-auto px-4 sm:px-6 lg:px-10 pt-24 pb-16 lg:py-24 flex flex-col justify-center relative"
        >
          <div className="grid grid-cols-1 md:grid-cols-12 lg:block gap-8 items-center">
            {/* Mobile/Tablet Ingredient Ballet Visual */}
            <div className="lg:hidden md:col-span-5 md:order-2 pointer-events-auto">
              <div className="relative max-w-md mx-auto aspect-square rounded-3xl overflow-hidden border border-[#544013]/10 bg-white shadow-sm">
                <Image
                  src="/assets/v2-studio/ingredient-ballet-anatomy.png?v=25"
                  alt="Giải phẫu 5 tầng bánh kem Wishes"
                  fill
                  sizes="(max-width: 1024px) 92vw, 440px"
                  className="object-cover"
                />
              </div>
            </div>

            <div className="max-w-lg md:col-span-7 md:order-1 pointer-events-auto relative z-10">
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
          className="scroll-mt-24 min-h-screen max-w-7xl mx-auto px-4 sm:px-6 lg:px-10 pt-24 pb-16 lg:py-24 flex flex-col justify-center"
        >
          <div className="grid grid-cols-1 md:grid-cols-12 lg:block gap-8 items-center">
            {/* Mobile/Tablet Toyhouse Packaging Hero Visual */}
            <div className="lg:hidden md:col-span-5 md:order-2 pointer-events-auto">
              <div className="relative max-w-md mx-auto aspect-square rounded-3xl overflow-hidden border border-[#544013]/10 bg-white shadow-sm">
                <Image
                  src="/assets/v2-studio/toyhouse-packaging-hero.png?v=25"
                  alt="Hộp bánh Ngôi Nhà Nhỏ Wishes và bộ quà tặng"
                  fill
                  sizes="(max-width: 1024px) 92vw, 440px"
                  className="object-cover"
                />
              </div>
            </div>

            <div className="max-w-xl md:col-span-7 md:order-1 pointer-events-auto">
              <div className="inline-flex items-center gap-2 text-[11px] font-black uppercase tracking-[0.22em] text-[#ED3995] mb-3">
                <WishesHouseBoxIcon size={16} className="text-[#ED3995]" />
                <span>04 • TAKE THE WISH HOME</span>
              </div>

              <h2 className="text-3xl sm:text-4xl lg:text-5xl font-black text-[#544013] font-display leading-[1.1]">
                Gói Trọn Điều Ước Trong Ngôi Nhà Nhỏ Mang Về.
              </h2>

              <p className="mt-4 text-sm sm:text-base text-[#544013]/75 leading-relaxed font-sans">
                Chiếc bánh lướt nhẹ vào chiếc <strong>Hộp Ngôi Nhà Độc Bản</strong> với mái ngói hồng đặc trưng, ô cửa sổ mắt nháy tinh nghịch cùng 5 món quà lưu niệm thủ công (khăn trải bàn Gingham, muỗng linh thú, nến sao, dĩa sứ &amp; brochure gấp zíc-zắc).
              </p>

              {/* Editorial Packaging Preview Card (Always visible on Desktop too) */}
              <div className="hidden lg:flex mt-6 items-center gap-4 p-3 rounded-2xl bg-white border border-[#544013]/10 shadow-xs">
                <div className="relative w-24 h-20 rounded-xl overflow-hidden shrink-0 bg-[#FFF3E8]">
                  <Image
                    src="/assets/v2-studio/toyhouse-packaging-hero.png?v=25"
                    alt="Hộp bánh Ngôi Nhà Nhỏ Wishes và bộ quà tặng"
                    fill
                    sizes="96px"
                    className="object-cover"
                  />
                </div>
                <div className="min-w-0">
                  <p className="text-[10px] font-black uppercase tracking-wider text-[#ED3995]">
                    TẶNG KÈM MỖI ĐƠN BÁNH SINH NHẬT
                  </p>
                  <p className="text-xs font-bold text-[#544013] mt-0.5 leading-snug">
                    Trọn bộ 4 kích cỡ Hộp Ngôi Nhà (L, M, S, túi XS), túi xách trong suốt quai xanh &amp; 5 món quà tiệc ngọt.
                  </p>
                </div>
              </div>

              <div className="mt-7 grid grid-cols-1 sm:grid-cols-2 gap-4">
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
                        Hộp Quà 3D
                      </span>
                    </div>
                    <h3 className="text-base font-black text-[#544013] font-display group-hover:text-[#5ECAE7] transition-colors">
                      Hộp Nhà 3D &amp; Quà Tặng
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
