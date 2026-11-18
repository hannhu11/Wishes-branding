"use client";
import React, { useState, useRef, useMemo, Suspense } from "react";
import Image from "next/image";
import Link from "next/link";
import { Canvas, useFrame } from "@react-three/fiber";
import {
  OrbitControls,
  ContactShadows,
  useGLTF,
  useTexture,
  Environment,
  Float,
} from "@react-three/drei";
import * as THREE from "three";
import { RotateCcw, Play, Pause, Eye, ArrowUpRight, Layers } from "lucide-react";
import {
  WishesHouseBoxIcon,
  WishesStarIcon,
  WishesRibbonBowIcon,
  WishesCandleIcon,
  WishesForkIcon,
} from "@/components/icons/WishesIcons";

export type PackagingMode = "L" | "M" | "S" | "XS" | "BAG" | "GIFT";

interface PackagingSpec {
  id: PackagingMode;
  code: string;
  title: string;
  subtitle: string;
  dimensions: string;
  kinematicsLabel: string;
  exteriorColors: string[];
  interiorDesc: string;
  pairedProduct: string;
  dielineImages: { src: string; label: string }[];
}

const PACKAGING_SPECS: PackagingSpec[] = [
  {
    id: "L",
    code: "SIZE (L)",
    title: "Hộp Ngôi Nhà Bánh Kem Lớn",
    subtitle: "Toyhouse Celebration Cake Box • Slide 30 & 42",
    dimensions: "20 × 20 × 17 cm (+ 5 cm mái dốc)",
    kinematicsLabel: "Mở nắp mái bản lề 115° & hạ vách mặt tiền 90°",
    exteriorColors: ["#FFFFFF", "#ED3995", "#5ECAE7", "#CBDB2C"],
    interiorDesc: "Mặt trong phối khối Pastel Pink (#EFB7E4) & Sky Cyan (#A8E8F7) kèm tai gài vàng (#FAF076)",
    pairedProduct: "Celebration Cakes (16cm – 18cm & 2-Tier)",
    dielineImages: [
      { src: "/assets/v2-packaging-reference/from_30_pptx/image35.png", label: "Mặt ngoài (Exterior Dieline — Slide 30)" },
      { src: "/assets/v2-packaging-reference/from_30_pptx/image36.png", label: "Mặt trong (Interior Color-Block — Slide 30)" },
    ],
  },
  {
    id: "M",
    code: "SIZE (M)",
    title: "Hộp Ngăn Kéo Mái Nhà Đôi",
    subtitle: "Architectural Gable Sliding Drawer • Slide 37 & 43",
    dimensions: "22 × 11 × 12 cm",
    kinematicsLabel: "Kéo trượt khay bánh ngang (Horizontal Drawer Slide)",
    exteriorColors: ["#FFFFFF", "#544013", "#ED3995"],
    interiorDesc: "Khay trượt giấy mỹ thuật định lượng 350gsm chống thấm bơ kèm giấy nến trong suốt",
    pairedProduct: "Set 2–3 Cinnamon Rolls / Pastry Combo",
    dielineImages: [
      { src: "/assets/packaging/box_M_exterior_interior.png", label: "Cấu trúc hộp trượt (M) — Slide 37" },
    ],
  },
  {
    id: "S",
    code: "SIZE (S)",
    title: "Hộp Ngôi Nhà Xanh Bầu Trời",
    subtitle: "Sky-Blue Curved Roof Pastry Box • Slide 31 & 44",
    dimensions: "10 × 10 × 12 cm",
    kinematicsLabel: "Mở vòm mái cong & bung 2 cánh sọc vàng",
    exteriorColors: ["#5ECAE7", "#ED3995", "#FAF076"],
    interiorDesc: "Nền trắng tinh khôi phủ họa tiết Ngôi sao 5 cánh hồng Magenta (#ED3995)",
    pairedProduct: "Bento Cake 10cm / Croissant Nơ / Egg Tart",
    dielineImages: [
      { src: "/assets/guidelines/canva_pro_slide_31.png", label: "Bản vẽ trải phẳng (S) & (XS) — Slide 31" },
      { src: "/assets/packaging/hộp_size_s_mặt_trong10x12.png", label: "Bản in mặt trong sao hồng 10×12cm (đồ án)" },
    ],
  },
  {
    id: "XS",
    code: "SIZE (XS)",
    title: "Túi Gập Bánh Quy Ngôi Sao",
    subtitle: "Sweetener Fold-Over Cookie Pouch • Slide 31 & 45",
    dimensions: "10 × 20 cm",
    kinematicsLabel: "Gập mở mép túi đường cấn đứt nét Magenta",
    exteriorColors: ["#5ECAE7", "#ED3995", "#FAF076"],
    interiorDesc: "Nền xanh Sky (#5ECAE7) in họa tiết Ngôi sao vàng (#FAF076) lấp lánh bên trong",
    pairedProduct: "Sleepy Bear Butter Cookies & Mini Sablé",
    dielineImages: [
      { src: "/assets/packaging/túi_xs_trước_10x20cm.png", label: "Mặt trong sao vàng 10×20cm (đồ án)" },
      { src: "/assets/v2-packaging-reference/from_do_an_folder/014_túi xs_ mặt sau_10x20cm.png", label: "Mặt ngoài 'May your day be a little sweeter' (đồ án)" },
    ],
  },
  {
    id: "BAG",
    code: "CARRY BAG",
    title: "Túi Quà Trong Suốt Quai Xanh Lime",
    subtitle: "Frosted Clear Boutique Tote • Slide 38 & 46",
    dimensions: "26 × 22 × 24 cm",
    kinematicsLabel: "Mở miệng túi & nâng hộp bánh trưng bày xuyên thấu",
    exteriorColors: ["#FFFFFF", "#CBDB2C", "#5ECAE7"],
    interiorDesc: "Nhựa mờ cao cấp tái chế nhìn xuyên thấu hộp Ngôi Nhà bên trong, quai dệt màu xanh #CBDB2C",
    pairedProduct: "Đựng vừa Hộp (L), (M) hoặc 2 Hộp (S) + Bộ Gift",
    dielineImages: [
      { src: "/assets/packaging/slide_31_packaging_full_uhd.png", label: "Túi Branded Bag & Bộ phụ kiện — Slide 38" },
    ],
  },
  {
    id: "GIFT",
    code: "5 GIFTS SET",
    title: "Bộ 5 Phụ Kiện Tiệc Ngọt Độc Bản",
    subtitle: "Placemat • Brochure • Spoon • Candle • Plate • Slide 38 & 47",
    dimensions: "Trọn bộ 5 món tặng kèm mỗi đơn bánh",
    kinematicsLabel: "Trải khăn Placemat & bung thiệp Brochure 5 nếp gấp",
    exteriorColors: ["#EFB7E4", "#5ECAE7", "#ED3995", "#CBDB2C", "#FAF076"],
    interiorDesc: "Khăn trải bàn hình ngôi nhà, Brochure xếp ziczac 5 căn nhà, Muỗng đầu thú, Nến sao & Đĩa gốm",
    pairedProduct: "Tặng kèm miễn phí khi đặt bánh sinh nhật",
    dielineImages: [
      { src: "/assets/packaging/slide_31_packaging_full_uhd.png", label: "Hệ sinh thái 5 món Gift — Slide 38" },
    ],
  },
];

/* ─── GLB MODEL HELPER ────────────────────────────────────────────────────── */
function HunyuanProductMesh({
  url,
  scale = 1,
  position = [0, 0, 0],
  rotation = [0, 0, 0],
}: {
  url: string;
  scale?: number;
  position?: [number, number, number];
  rotation?: [number, number, number];
}) {
  const { scene } = useGLTF(url);
  const cloned = useMemo(() => {
    const c = scene.clone(true);
    c.traverse((obj) => {
      if ((obj as THREE.Mesh).isMesh) {
        obj.castShadow = true;
        obj.receiveShadow = true;
      }
    });
    return c;
  }, [scene]);

  return <primitive object={cloned} scale={scale} position={position} rotation={rotation} />;
}

/* ─── PROCEDURAL CANVAS TEXTURES MATCHING TEAMMATE DIELINES 1:1 ──────────── */
function useTeammateDielineTextures() {
  return useMemo(() => {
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
      ctx.lineJoin = "round";
      ctx.fill();
      ctx.restore();
    };

    // 1. Box (L) Front Toyhouse Face (from image35.png: 20cm x 17cm)
    const cLFront = document.createElement("canvas");
    cLFront.width = 512;
    cLFront.height = 440;
    const ctxLF = cLFront.getContext("2d")!;
    ctxLF.fillStyle = "#FFFFFF";
    ctxLF.fillRect(0, 0, 512, 440);
    // WISHES logo top-right
    ctxLF.fillStyle = "#ED3995";
    ctxLF.font = "900 24px Montserrat, sans-serif";
    ctxLF.fillText("WISHES", 380, 48);
    drawStar(ctxLF, 362, 40, 14, 6, "#ED3995");
    // Left & Right eyebrows
    ctxLF.fillStyle = "#3E3A39";
    ctxLF.fillRect(92, 138, 86, 22);
    ctxLF.fillRect(334, 138, 86, 22);
    // Left winking window eye (Sky blue arch + dark eyelashes)
    ctxLF.fillStyle = "#5ECAE7";
    ctxLF.beginPath();
    ctxLF.arc(135, 290, 46, Math.PI, 0);
    ctxLF.lineTo(181, 315);
    ctxLF.lineTo(89, 315);
    ctxLF.closePath();
    ctxLF.fill();
    ctxLF.strokeStyle = "#3E3A39";
    ctxLF.lineWidth = 8;
    ctxLF.beginPath();
    ctxLF.moveTo(80, 316);
    ctxLF.lineTo(190, 316);
    ctxLF.stroke();
    // Center Sky-Blue Arched Door + Pink Doorknob
    ctxLF.fillStyle = "#5ECAE7";
    ctxLF.beginPath();
    ctxLF.arc(256, 305, 44, Math.PI, 0);
    ctxLF.lineTo(300, 385);
    ctxLF.lineTo(212, 385);
    ctxLF.closePath();
    ctxLF.fill();
    ctxLF.fillStyle = "#FE82DE";
    ctxLF.beginPath();
    ctxLF.arc(278, 336, 11, 0, Math.PI * 2);
    ctxLF.fill();
    // Right Star-Glasses Window Eye + Lime Star
    ctxLF.fillStyle = "#5ECAE7";
    ctxLF.beginPath();
    ctxLF.arc(377, 290, 44, Math.PI, 0);
    ctxLF.closePath();
    ctxLF.fill();
    ctxLF.strokeStyle = "#3E3A39";
    ctxLF.lineWidth = 5;
    ctxLF.beginPath();
    ctxLF.arc(377, 292, 38, 0, Math.PI * 2);
    ctxLF.stroke();
    drawStar(ctxLF, 377, 298, 22, 10, "#FE82DE");
    drawStar(ctxLF, 426, 286, 32, 14, "#CBDB2C");

    // 2. Box (S) Front Sky-Blue House Exterior (Slide 31)
    const cSExt = document.createElement("canvas");
    cSExt.width = 512;
    cSExt.height = 512;
    const ctxSE = cSExt.getContext("2d")!;
    ctxSE.fillStyle = "#5ECAE7";
    ctxSE.fillRect(0, 0, 512, 512);
    // 4-pane Magenta Window + Arched Door on upper gable
    ctxSE.fillStyle = "#ED3995";
    ctxSE.fillRect(140, 72, 38, 34);
    ctxSE.fillRect(186, 72, 38, 34);
    ctxSE.fillRect(140, 114, 38, 34);
    ctxSE.fillRect(186, 114, 38, 34);
    ctxSE.beginPath();
    ctxSE.arc(312, 104, 38, Math.PI, 0);
    ctxSE.lineTo(350, 154);
    ctxSE.lineTo(274, 154);
    ctxSE.closePath();
    ctxSE.fill();
    ctxSE.fillStyle = "#5ECAE7";
    ctxSE.beginPath();
    ctxSE.arc(334, 126, 5, 0, Math.PI * 2);
    ctxSE.fill();
    ctxSE.fillStyle = "#ED3995";
    ctxSE.font = "700 18px Montserrat, sans-serif";
    ctxSE.textAlign = "center";
    ctxSE.fillText("Make a wish, take a bite.", 256, 192);
    ctxSE.font = "900 34px Montserrat, sans-serif";
    ctxSE.fillText("WISHES", 256, 355);
    // Magenta vertical stripes along bottom apron
    for (let sx = 96; sx < 416; sx += 24) {
      ctxSE.fillRect(sx, 420, 12, 92);
    }

    // 3. Box (S) White + Magenta Stars Interior (hộp_size_s_mặt_trong10x12.png)
    const cSInt = document.createElement("canvas");
    cSInt.width = 512;
    cSInt.height = 512;
    const ctxSI = cSInt.getContext("2d")!;
    ctxSI.fillStyle = "#FFFFFF";
    ctxSI.fillRect(0, 0, 512, 512);
    for (let row = 0; row < 6; row++) {
      for (let col = 0; col < 6; col++) {
        const ox = col * 90 + (row % 2 === 0 ? 35 : 80);
        const oy = row * 86 + 42;
        drawStar(ctxSI, ox, oy, 22, 9, "#ED3995");
      }
    }

    // 4. Pouch (XS) Sky Blue + Yellow Stars Interior (túi_xs_trước_10x20cm.png)
    const cXSInt = document.createElement("canvas");
    cXSInt.width = 512;
    cXSInt.height = 512;
    const ctxXSI = cXSInt.getContext("2d")!;
    ctxXSI.fillStyle = "#5ECAE7";
    ctxXSI.fillRect(0, 0, 512, 512);
    for (let row = 0; row < 5; row++) {
      for (let col = 0; col < 5; col++) {
        const ox = col * 105 + (row % 2 === 0 ? 45 : 95);
        const oy = row * 95 + 55;
        drawStar(ctxXSI, ox, oy, 26, 11, "#FAF076");
      }
    }

    // 5. Pouch (XS) Exterior Front ("May your day be a little sweeter")
    const cXSExt = document.createElement("canvas");
    cXSExt.width = 512;
    cXSExt.height = 768;
    const ctxXSE = cXSExt.getContext("2d")!;
    ctxXSE.fillStyle = "#5ECAE7";
    ctxXSE.fillRect(0, 0, 512, 768);
    ctxXSE.strokeStyle = "#ED3995";
    ctxXSE.lineWidth = 4;
    ctxXSE.setLineDash([16, 14]);
    ctxXSE.beginPath();
    ctxXSE.moveTo(20, 180);
    ctxXSE.lineTo(492, 180);
    ctxXSE.stroke();
    ctxXSE.setLineDash([]);
    ctxXSE.fillStyle = "#ED3995";
    ctxXSE.textAlign = "center";
    ctxXSE.font = "italic 600 24px Georgia, serif";
    ctxXSE.fillText("May your day be a little sweeter", 256, 460);
    ctxXSE.font = "900 32px Montserrat, sans-serif";
    ctxXSE.fillText("WISHES", 256, 115);

    // 6. Box (M) Minimalist Architectural Line-Art Face
    const cMFace = document.createElement("canvas");
    cMFace.width = 512;
    cMFace.height = 512;
    const ctxMF = cMFace.getContext("2d")!;
    ctxMF.fillStyle = "#FFFFFF";
    ctxMF.fillRect(0, 0, 512, 512);
    ctxMF.strokeStyle = "#231F20";
    ctxMF.lineWidth = 6;
    ctxMF.strokeRect(24, 24, 464, 464);
    // Two cute square house windows + coffee cup line art
    ctxMF.strokeRect(110, 150, 110, 110);
    ctxMF.strokeRect(290, 150, 110, 110);
    ctxMF.fillStyle = "#ED3995";
    ctxMF.font = "900 28px Montserrat, sans-serif";
    ctxMF.textAlign = "center";
    ctxMF.fillText("WISHES • PATISSERIE", 256, 410);

    // 7. Gingham Placemat Texture
    const cGingham = document.createElement("canvas");
    cGingham.width = 512;
    cGingham.height = 512;
    const ctxG = cGingham.getContext("2d")!;
    ctxG.fillStyle = "#FFFFFF";
    ctxG.fillRect(0, 0, 512, 512);
    ctxG.fillStyle = "rgba(94, 202, 231, 0.35)";
    for (let i = 0; i < 512; i += 48) {
      ctxG.fillRect(i, 0, 24, 512);
      ctxG.fillRect(0, i, 512, 24);
    }

    const mkTex = (canvas: HTMLCanvasElement) => {
      const t = new THREE.CanvasTexture(canvas);
      t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = 8;
      t.needsUpdate = true;
      return t;
    };

    return {
      texLFront: mkTex(cLFront),
      texSExt: mkTex(cSExt),
      texSInt: mkTex(cSInt),
      texXSInt: mkTex(cXSInt),
      texXSExt: mkTex(cXSExt),
      texMFace: mkTex(cMFace),
      texGingham: mkTex(cGingham),
    };
  }, []);
}

/* ─── 1. BOX (L): TOYHOUSE CELEBRATION BOX (20×20×17cm + 5cm Roof) ────────── */
function BoxLarge3D({ progress }: { progress: number }) {
  const tex = useTeammateDielineTextures();
  const roofOpen = Math.min(Math.max(progress / 55, 0), 1) * (Math.PI * 0.64);
  const frontFold = Math.min(Math.max((progress - 25) / 55, 0), 1) * (Math.PI * 0.5);
  const cakeSlide = Math.min(Math.max((progress - 45) / 55, 0), 1);

  return (
    <group position={[0, -0.45, 0]}>
      {/* Base Cyan Interior / White Bottom (2.0 x 2.0) */}
      <mesh position={[0, 0, 0]} receiveShadow castShadow>
        <boxGeometry args={[2.0, 0.05, 2.0]} />
        <meshStandardMaterial color="#A8E8F7" roughness={0.45} />
      </mesh>

      {/* Back Wall: Exterior White, Interior Soft Pink #EFB7E4 */}
      <group position={[0, 0.85, -0.98]}>
        <mesh position={[0, 0, -0.015]} castShadow>
          <boxGeometry args={[2.0, 1.7, 0.025]} />
          <meshStandardMaterial color="#FFFFFF" roughness={0.4} />
        </mesh>
        <mesh position={[0, 0, 0.015]}>
          <boxGeometry args={[1.96, 1.68, 0.02]} />
          <meshStandardMaterial color="#EFB7E4" roughness={0.45} />
        </mesh>
      </group>

      {/* Left Wall: Exterior White + Star Window, Interior Sky Cyan #A8E8F7 */}
      <group position={[-0.98, 0.85, 0]}>
        <mesh position={[-0.015, 0, 0]} castShadow>
          <boxGeometry args={[0.025, 1.7, 1.96]} />
          <meshStandardMaterial color="#FFFFFF" roughness={0.4} />
        </mesh>
        <mesh position={[0.015, 0, 0]}>
          <boxGeometry args={[0.02, 1.68, 1.92]} />
          <meshStandardMaterial color="#A8E8F7" roughness={0.45} />
        </mesh>
      </group>

      {/* Right Wall: Exterior White, Interior Sky Cyan #A8E8F7 */}
      <group position={[0.98, 0.85, 0]}>
        <mesh position={[0.015, 0, 0]} castShadow>
          <boxGeometry args={[0.025, 1.7, 1.96]} />
          <meshStandardMaterial color="#FFFFFF" roughness={0.4} />
        </mesh>
        <mesh position={[-0.015, 0, 0]}>
          <boxGeometry args={[0.02, 1.68, 1.92]} />
          <meshStandardMaterial color="#A8E8F7" roughness={0.45} />
        </mesh>
      </group>

      {/* Hinged Front Wall (Toyhouse Winking Face from image35.png) */}
      <group position={[0, 0.02, 0.98]} rotation={[frontFold, 0, 0]}>
        <mesh position={[0, 0.84, 0.015]} castShadow>
          <boxGeometry args={[2.0, 1.68, 0.025]} />
          <meshStandardMaterial map={tex?.texLFront} roughness={0.38} />
        </mesh>
        <mesh position={[0, 0.84, -0.01]}>
          <boxGeometry args={[1.96, 1.66, 0.02]} />
          <meshStandardMaterial color="#EFB7E4" roughness={0.45} />
        </mesh>
      </group>

      {/* Hinged Pitched Magenta Roof (#ED3995 Exterior, #A8E8F7 Interior + #FAF076 Tabs) */}
      <group position={[0, 1.7, -0.98]} rotation={[-roofOpen, 0, 0]}>
        {/* Main Lid */}
        <mesh position={[0, 0.03, 1.0]} castShadow>
          <boxGeometry args={[2.06, 0.04, 2.04]} />
          <meshStandardMaterial color="#ED3995" roughness={0.35} />
        </mesh>
        <mesh position={[0, -0.005, 1.0]}>
          <boxGeometry args={[2.0, 0.02, 1.98]} />
          <meshStandardMaterial color="#A8E8F7" roughness={0.45} />
        </mesh>
        {/* Front Magnetic Locking Lip (5cm) */}
        <mesh position={[0, -0.22, 2.01]} castShadow>
          <boxGeometry args={[2.06, 0.48, 0.035]} />
          <meshStandardMaterial color="#ED3995" roughness={0.35} />
        </mesh>
        {/* Yellow Curved Side Ear Tabs (#FAF076 from image36.png) */}
        <mesh position={[-1.03, -0.18, 1.65]}>
          <boxGeometry args={[0.025, 0.36, 0.42]} />
          <meshStandardMaterial color="#FAF076" roughness={0.4} />
        </mesh>
        <mesh position={[1.03, -0.18, 1.65]}>
          <boxGeometry args={[0.025, 0.36, 0.42]} />
          <meshStandardMaterial color="#FAF076" roughness={0.4} />
        </mesh>
      </group>

      {/* Photorealistic Hunyuan 3D Hero Celebration Cake Inside */}
      <group position={[0, 0.52, cakeSlide * 0.72]}>
        <Suspense fallback={null}>
          <HunyuanProductMesh url="/models/v2/hero-signature-cake.glb" scale={1.18} />
        </Suspense>
      </group>
    </group>
  );
}

/* ─── 2. BOX (M): MINIMALIST GABLE SLIDING DRAWER (22×11×12cm) ───────────── */
function BoxMediumDrawer3D({ progress }: { progress: number }) {
  const tex = useTeammateDielineTextures();
  const slideX = (progress / 100) * 1.45;

  const gableSleeveShape = useMemo(() => {
    const s = new THREE.Shape();
    s.moveTo(-0.62, 0);
    s.lineTo(0.62, 0);
    s.lineTo(0.62, 0.78);
    s.lineTo(0, 1.24);
    s.lineTo(-0.62, 0.78);
    s.closePath();
    const hole = new THREE.Path();
    hole.moveTo(-0.57, 0.04);
    hole.lineTo(0.57, 0.04);
    hole.lineTo(0.57, 0.76);
    hole.lineTo(0, 1.18);
    hole.lineTo(-0.57, 0.76);
    hole.closePath();
    s.holes.push(hole);
    return new THREE.ExtrudeGeometry(s, { depth: 2.2, bevelEnabled: false });
  }, []);

  return (
    <group position={[0, -0.45, 0]} rotation={[0, -Math.PI * 0.25, 0]}>
      {/* Outer White Gable Sleeve */}
      <mesh geometry={gableSleeveShape} position={[0, 0, -1.1]} castShadow receiveShadow>
        <meshStandardMaterial color="#FFFFFF" roughness={0.35} />
      </mesh>
      {/* Black architectural ridge line */}
      <mesh position={[0, 1.245, 0]}>
        <boxGeometry args={[0.03, 0.015, 2.21]} />
        <meshStandardMaterial color="#231F20" />
      </mesh>

      {/* Sliding Inner Pastry Drawer */}
      <group position={[0, 0.05, slideX]}>
        {/* Drawer Bottom & Walls */}
        <mesh position={[0, 0.02, 0]} castShadow receiveShadow>
          <boxGeometry args={[1.1, 0.04, 2.12]} />
          <meshStandardMaterial color="#FFF9F5" roughness={0.45} />
        </mesh>
        <mesh position={[-0.53, 0.34, 0]}>
          <boxGeometry args={[0.035, 0.64, 2.12]} />
          <meshStandardMaterial color="#FFFFFF" roughness={0.4} />
        </mesh>
        <mesh position={[0.53, 0.34, 0]}>
          <boxGeometry args={[0.035, 0.64, 2.12]} />
          <meshStandardMaterial color="#FFFFFF" roughness={0.4} />
        </mesh>
        {/* Front Gable Face with Line-Art Windows */}
        <mesh position={[0, 0.44, 1.06]} castShadow>
          <boxGeometry args={[1.12, 0.88, 0.04]} />
          <meshStandardMaterial map={tex?.texMFace} roughness={0.38} />
        </mesh>

        {/* Two Hunyuan 3D Star Cinnamon Rolls inside the sliding drawer! */}
        <Suspense fallback={null}>
          <HunyuanProductMesh
            url="/models/v2/pastry-cinnamon-roll.glb"
            scale={0.68}
            position={[0, 0.36, -0.42]}
          />
          <HunyuanProductMesh
            url="/models/v2/pastry-cinnamon-roll.glb"
            scale={0.68}
            position={[0, 0.36, 0.42]}
            rotation={[0, Math.PI * 0.4, 0]}
          />
        </Suspense>
      </group>
    </group>
  );
}

/* ─── 3. BOX (S): SKY-BLUE CURVED HOUSE BOX (10×12cm — Slide 31) ─────────── */
function BoxSmallSkyHouse3D({ progress }: { progress: number }) {
  const tex = useTeammateDielineTextures();
  const lidAngle = Math.min(Math.max(progress / 65, 0), 1) * (Math.PI * 0.68);
  const wingAngle = Math.min(Math.max((progress - 15) / 65, 0), 1) * (Math.PI * 0.48);
  const liftY = Math.min(Math.max((progress - 40) / 60, 0), 1) * 0.42;

  return (
    <group position={[0, -0.5, 0]}>
      {/* Base */}
      <mesh position={[0, 0, 0]} castShadow receiveShadow>
        <boxGeometry args={[1.35, 0.04, 1.35]} />
        <meshStandardMaterial map={tex?.texSInt} roughness={0.4} />
      </mesh>

      {/* 4 Walls: Exterior Sky Blue (#5ECAE7 + Magenta Window/Door), Interior White + Magenta Stars */}
      {/* Front Wall */}
      <group position={[0, 0.78, 0.66]}>
        <mesh position={[0, 0, 0.015]} castShadow>
          <boxGeometry args={[1.35, 1.56, 0.025]} />
          <meshStandardMaterial map={tex?.texSExt} roughness={0.36} />
        </mesh>
        <mesh position={[0, 0, -0.01]}>
          <boxGeometry args={[1.31, 1.52, 0.02]} />
          <meshStandardMaterial map={tex?.texSInt} roughness={0.42} />
        </mesh>
      </group>

      {/* Back Wall */}
      <group position={[0, 0.78, -0.66]}>
        <mesh position={[0, 0, -0.015]} castShadow>
          <boxGeometry args={[1.35, 1.56, 0.025]} />
          <meshStandardMaterial color="#5ECAE7" roughness={0.36} />
        </mesh>
        <mesh position={[0, 0, 0.01]}>
          <boxGeometry args={[1.31, 1.52, 0.02]} />
          <meshStandardMaterial map={tex?.texSInt} roughness={0.42} />
        </mesh>
      </group>

      {/* Left & Right Walls */}
      <group position={[-0.66, 0.78, 0]}>
        <mesh position={[-0.015, 0, 0]} castShadow>
          <boxGeometry args={[0.025, 1.56, 1.32]} />
          <meshStandardMaterial color="#5ECAE7" roughness={0.36} />
        </mesh>
        <mesh position={[0.01, 0, 0]}>
          <boxGeometry args={[0.02, 1.52, 1.28]} />
          <meshStandardMaterial map={tex?.texSInt} roughness={0.42} />
        </mesh>
      </group>
      <group position={[0.66, 0.78, 0]}>
        <mesh position={[0.015, 0, 0]} castShadow>
          <boxGeometry args={[0.025, 1.56, 1.32]} />
          <meshStandardMaterial color="#5ECAE7" roughness={0.36} />
        </mesh>
        <mesh position={[-0.01, 0, 0]}>
          <boxGeometry args={[0.02, 1.52, 1.28]} />
          <meshStandardMaterial map={tex?.texSInt} roughness={0.42} />
        </mesh>
      </group>

      {/* Yellow-Striped Side Dust Wings */}
      <group position={[-0.66, 1.56, 0]} rotation={[0, 0, wingAngle]}>
        <mesh position={[0.28, 0.02, 0]}>
          <boxGeometry args={[0.56, 0.03, 1.26]} />
          <meshStandardMaterial color="#FAF076" roughness={0.4} />
        </mesh>
      </group>
      <group position={[0.66, 1.56, 0]} rotation={[0, 0, -wingAngle]}>
        <mesh position={[-0.28, 0.02, 0]}>
          <boxGeometry args={[0.56, 0.03, 1.26]} />
          <meshStandardMaterial color="#FAF076" roughness={0.4} />
        </mesh>
      </group>

      {/* Curved Top Lid (Hinged at back) */}
      <group position={[0, 1.56, -0.66]} rotation={[-lidAngle, 0, 0]}>
        <mesh position={[0, 0.025, 0.68]} castShadow>
          <boxGeometry args={[1.38, 0.03, 1.38]} />
          <meshStandardMaterial color="#5ECAE7" roughness={0.36} />
        </mesh>
        <mesh position={[0, -0.005, 0.68]}>
          <boxGeometry args={[1.32, 0.02, 1.32]} />
          <meshStandardMaterial map={tex?.texSInt} roughness={0.42} />
        </mesh>
      </group>

      {/* Hunyuan 3D Coquette Bow Croissant & Egg Tart inside! */}
      <group position={[0, 0.35 + liftY, 0]}>
        <Suspense fallback={null}>
          <HunyuanProductMesh
            url="/models/v2/pastry-croissant-bow.glb"
            scale={0.85}
            position={[0, 0.25, 0]}
          />
        </Suspense>
      </group>
    </group>
  );
}

/* ─── 4. POUCH (XS): SKY-BLUE COOKIE BAG (10×20cm — Slide 31) ────────────── */
function PouchXSCookieBag3D({ progress }: { progress: number }) {
  const tex = useTeammateDielineTextures();
  const flapFold = (1 - Math.min(Math.max(progress / 65, 0), 1)) * (Math.PI * 0.92);
  const cookieRise = Math.min(Math.max((progress - 35) / 65, 0), 1) * 0.72;

  return (
    <group position={[0, -0.78, 0]} scale={0.86}>
      {/* Main Pouch Body (Sky Blue Exterior + Yellow Star Interior visible inside mouth) */}
      <mesh position={[0, 0.85, 0.06]} castShadow receiveShadow>
        <boxGeometry args={[1.28, 1.7, 0.03]} />
        <meshStandardMaterial map={tex?.texXSExt} roughness={0.42} />
      </mesh>
      <mesh position={[0, 0.85, -0.06]} castShadow receiveShadow>
        <boxGeometry args={[1.28, 1.7, 0.03]} />
        <meshStandardMaterial map={tex?.texXSInt} roughness={0.42} />
      </mesh>
      {/* Side Gussets */}
      <mesh position={[-0.63, 0.85, 0]}>
        <boxGeometry args={[0.03, 1.7, 0.14]} />
        <meshStandardMaterial color="#5ECAE7" roughness={0.42} />
      </mesh>
      <mesh position={[0.63, 0.85, 0]}>
        <boxGeometry args={[0.03, 1.7, 0.14]} />
        <meshStandardMaterial color="#5ECAE7" roughness={0.42} />
      </mesh>

      {/* Top Fold-Over Flap along Magenta Dashed Line */}
      <group position={[0, 1.7, 0.06]} rotation={[flapFold, 0, 0]}>
        <mesh position={[0, 0.24, 0.01]} castShadow>
          <boxGeometry args={[1.28, 0.48, 0.025]} />
          <meshStandardMaterial color="#5ECAE7" roughness={0.4} />
        </mesh>
        <mesh position={[0, 0.24, -0.01]}>
          <boxGeometry args={[1.25, 0.46, 0.02]} />
          <meshStandardMaterial map={tex?.texXSInt} roughness={0.42} />
        </mesh>
      </group>

      {/* Bear Mascot Cookie rising out when unsealed */}
      <group position={[0, 1.05 + cookieRise, 0]}>
        <Suspense fallback={null}>
          <HunyuanProductMesh url="/models/v2/mascot-bear-blanket.glb" scale={0.72} />
        </Suspense>
      </group>
    </group>
  );
}

/* ─── 5. BRANDED CLEAR TOTE BAG WITH LIME #CBDB2C RIBBON STRAPS ──────────── */
function BrandedClearBag3D({ progress }: { progress: number }) {
  const liftBox = (progress / 100) * 0.65;

  const handleCurve = useMemo(() => {
    return new THREE.CatmullRomCurve3([
      new THREE.Vector3(-0.48, 0.95, 0),
      new THREE.Vector3(-0.38, 1.68, 0),
      new THREE.Vector3(0, 1.85, 0),
      new THREE.Vector3(0.38, 1.68, 0),
      new THREE.Vector3(0.48, 0.95, 0),
    ]);
  }, []);

  return (
    <group position={[0, -0.78, 0]} scale={0.86}>
      {/* Frosted Clear Outer Bag Walls */}
      <mesh position={[0, 0.5, 0]}>
        <boxGeometry args={[2.15, 1.9, 1.65]} />
        <meshPhysicalMaterial
          color="#FFFFFF"
          transmission={0.86}
          roughness={0.14}
          ior={1.45}
          thickness={0.08}
          transparent
          opacity={0.42}
          side={THREE.DoubleSide}
        />
      </mesh>
      {/* Reinforced White Bottom Insert */}
      <mesh position={[0, -0.43, 0]} receiveShadow>
        <boxGeometry args={[2.1, 0.04, 1.6]} />
        <meshStandardMaterial color="#FFFFFF" roughness={0.4} />
      </mesh>

      {/* Signature Lime #CBDB2C Vertical Woven Straps (Slide 38/46) */}
      {[-0.48, 0.48].map((xPos, i) => (
        <group key={i}>
          <mesh position={[xPos, 0.5, 0.835]}>
            <boxGeometry args={[0.14, 1.9, 0.015]} />
            <meshStandardMaterial color="#CBDB2C" roughness={0.45} />
          </mesh>
          <mesh position={[xPos, 0.5, -0.835]}>
            <boxGeometry args={[0.14, 1.9, 0.015]} />
            <meshStandardMaterial color="#CBDB2C" roughness={0.45} />
          </mesh>
        </group>
      ))}
      <mesh position={[0, 0.95, 0.82]}>
        <tubeGeometry args={[handleCurve, 32, 0.045, 8, false]} />
        <meshStandardMaterial color="#CBDB2C" roughness={0.4} />
      </mesh>
      <mesh position={[0, 0.95, -0.82]}>
        <tubeGeometry args={[handleCurve, 32, 0.045, 8, false]} />
        <meshStandardMaterial color="#CBDB2C" roughness={0.4} />
      </mesh>

      {/* Sky-Blue House Box (S) visible inside the translucent tote! */}
      <group position={[0, -0.22 + liftBox, 0]} scale={0.78}>
        <BoxSmallSkyHouse3D progress={progress * 0.6} />
      </group>
    </group>
  );
}

/* ─── 6. COMPLETE 5-PIECE SIGNATURE GIFT SET (Slide 38 & 47) ─────────────── */
function FivePieceGiftSet3D({ progress }: { progress: number }) {
  const tex = useTeammateDielineTextures();
  const unfold = progress / 100;

  return (
    <group position={[0, -0.4, 0]}>
      {/* 1. House-Shaped Gingham Fabric Placemat */}
      <group position={[0, 0, 0]}>
        <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
          <planeGeometry args={[2.8, 2.0]} />
          <meshStandardMaterial map={tex?.texGingham} roughness={0.75} />
        </mesh>
        {/* Soft Pink Roof Triangle of the Placemat */}
        <mesh position={[0, 0.005, -1.28]} rotation={[-Math.PI / 2, 0, Math.PI / 4]}>
          <planeGeometry args={[1.45, 1.45]} />
          <meshStandardMaterial color="#EFB7E4" roughness={0.75} />
        </mesh>
      </group>

      {/* 2. Scalloped Ivory Ceramic Dessert Plate + Egg Tart */}
      <group position={[-0.45, 0.06, 0.15]}>
        <mesh castShadow receiveShadow>
          <cylinderGeometry args={[0.68, 0.56, 0.07, 48]} />
          <meshPhysicalMaterial color="#FFF9F5" roughness={0.12} clearcoat={0.9} />
        </mesh>
        <mesh position={[0, 0.04, 0]} rotation={[-Math.PI / 2, 0, 0]}>
          <ringGeometry args={[0.6, 0.64, 48]} />
          <meshBasicMaterial color="#ED3995" />
        </mesh>
        <Suspense fallback={null}>
          <HunyuanProductMesh
            url="/models/v2/pastry-egg-tart.glb"
            scale={0.72}
            position={[0, 0.22, 0]}
          />
        </Suspense>
      </group>

      {/* 3. 5-Panel Accordion House Brochure (unfolds with slider!) */}
      <group position={[-0.75, 0.28, -0.58]}>
        {[0, 1, 2, 3, 4].map((idx) => {
          const spread = 0.12 + unfold * 0.24;
          const angle = (idx % 2 === 0 ? 1 : -1) * (0.85 - unfold * 0.58);
          return (
            <group key={idx} position={[idx * spread, 0, 0]} rotation={[0, angle, 0]}>
              <mesh castShadow>
                <boxGeometry args={[0.26, 0.44, 0.012]} />
                <meshStandardMaterial
                  color={idx % 2 === 0 ? "#EFB7E4" : "#FFFFFF"}
                  roughness={0.45}
                />
              </mesh>
              {/* Tiny house roof peak on each accordion panel */}
              <mesh position={[0, 0.28, 0]} rotation={[0, 0, Math.PI / 4]}>
                <boxGeometry args={[0.18, 0.18, 0.012]} />
                <meshStandardMaterial color="#ED3995" roughness={0.4} />
              </mesh>
            </group>
          );
        })}
      </group>

      {/* 4. Sculpted Mascot-Head Dessert Spoons (Pink, Sky, Blush, Lime — Slide 38) */}
      {[
        { color: "#ED3995", x: 0.55 },
        { color: "#5ECAE7", x: 0.75 },
        { color: "#E188B7", x: 0.95 },
        { color: "#CBDB2C", x: 1.15 },
      ].map((sp, idx) => (
        <group key={idx} position={[sp.x, 0.05, 0.25]} rotation={[0, -0.15 + idx * 0.08, 0]}>
          {/* Spoon bowl */}
          <mesh position={[0, 0, 0.35]} scale={[1, 0.35, 1.35]} castShadow>
            <sphereGeometry args={[0.09, 24, 16]} />
            <meshPhysicalMaterial color={sp.color} roughness={0.18} clearcoat={0.85} />
          </mesh>
          {/* Handle */}
          <mesh position={[0, 0, -0.05]} castShadow>
            <boxGeometry args={[0.045, 0.025, 0.65]} />
            <meshPhysicalMaterial color={sp.color} roughness={0.18} clearcoat={0.85} />
          </mesh>
          {/* Cute Mascot Finial Head */}
          <mesh position={[0, 0.01, -0.4]} castShadow>
            <cylinderGeometry args={[0.085, 0.085, 0.03, 24]} />
            <meshPhysicalMaterial color={sp.color} roughness={0.18} clearcoat={0.85} />
          </mesh>
        </group>
      ))}

      {/* 5. Star-Tipped Pastel Birthday Candles */}
      {[
        { color: "#FAF076", z: -0.45, x: 0.65 },
        { color: "#ED3995", z: -0.55, x: 0.85 },
        { color: "#5ECAE7", z: -0.42, x: 1.05 },
      ].map((cd, idx) => (
        <Float key={idx} speed={2} floatIntensity={0.18}>
          <group position={[cd.x, 0.34, cd.z]}>
            <mesh castShadow>
              <cylinderGeometry args={[0.025, 0.025, 0.52, 16]} />
              <meshStandardMaterial color="#FFFFFF" roughness={0.3} />
            </mesh>
            <mesh position={[0, 0.3, 0]} castShadow>
              <octahedronGeometry args={[0.085, 0]} />
              <meshStandardMaterial color={cd.color} roughness={0.25} />
            </mesh>
          </group>
        </Float>
      ))}
    </group>
  );
}

/* ─── MAIN PACKAGING UNIVERSE COMPONENT ──────────────────────────────────── */
export default function PackagingUnboxing() {
  const [activeMode, setActiveMode] = useState<PackagingMode>("L");
  const [progress, setProgress] = useState<number>(52);
  const [autoPlay, setAutoPlay] = useState<boolean>(false);
  const [showDielineCompare, setShowDielineCompare] = useState<boolean>(true);

  const activeSpec = PACKAGING_SPECS.find((s) => s.id === activeMode) || PACKAGING_SPECS[0];

  React.useEffect(() => {
    if (!autoPlay) return;
    let raf: number;
    let start: number | null = null;
    const step = (ts: number) => {
      if (!start) start = ts;
      const elapsed = (ts - start) / 1000;
      const val = ((Math.sin(elapsed * 1.1 - Math.PI / 2) + 1) / 2) * 100;
      setProgress(Math.round(val));
      raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
    return () => cancelAnimationFrame(raf);
  }, [autoPlay]);

  return (
    <section className="w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Clean Editorial Header (65% Breathable Space Philosophy) */}
      <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-6 mb-10 pb-8 border-b border-wishes-brown/10">
        <div className="max-w-2xl">
          <div className="inline-flex items-center gap-2 text-xs font-bold uppercase tracking-[0.2em] text-wishes-magenta mb-3">
            <WishesHouseBoxIcon size={16} />
            <span>3D Packaging & Gift Universe • Đồng Bộ 100% Slide 30–47</span>
          </div>
          <h1 className="text-3xl sm:text-5xl font-black font-display tracking-tight text-wishes-brown leading-[1.08]">
            Take The Wish Home.
          </h1>
          <p className="mt-3 text-sm sm:text-base text-wishes-brown/70 leading-relaxed">
             Tái dựng nguyên bản hệ sinh thái bao bì 4 kích cỡ <strong>(L), (M), (S), (XS)</strong>,{" "}
            <strong>Túi xách trong suốt quai xanh Lime</strong> và <strong>5 món quà tặng kèm</strong> đúng từng mảng màu ngoại thất, họa tiết sao mặt trong và khớp mở vật lý ngoài đời thực.
          </p>
        </div>

        {/* Mode Selector Pills */}
        <div className="flex flex-wrap gap-2">
          {PACKAGING_SPECS.map((spec) => {
            const active = spec.id === activeMode;
            return (
              <button
                key={spec.id}
                onClick={() => {
                  setActiveMode(spec.id);
                  setAutoPlay(false);
                }}
                className={`px-4 py-2.5 rounded-full text-xs font-bold transition-colors duration-150 ${
                  active
                    ? "bg-wishes-magenta text-white shadow-magenta"
                    : "bg-white text-wishes-brown/80 border border-wishes-brown/10 hover:border-wishes-magenta/40"
                }`}
              >
                {spec.code}
              </button>
            );
          })}
        </div>
      </div>

      {/* Main Interactive 3D Viewport + Clean Spec Column */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* Left 8 Cols: 3D Kinematic Stage */}
        <div className="lg:col-span-8 rounded-[32px] bg-white border border-wishes-brown/10 overflow-hidden relative">
          <div className="h-[480px] sm:h-[560px] w-full relative bg-gradient-to-b from-[#FFF9F5] via-[#FFFFFF] to-[#F4FBFE]">
            <Canvas
              shadows
              camera={{ position: [3.1, 2.35, 3.85], fov: 38 }}
              dpr={[1, 2]}
              gl={{ toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 0.90 }}
            >
              <ambientLight intensity={0.55} />
              <directionalLight
                position={[5, 8, 5]}
                intensity={1.1}
                castShadow
                shadow-mapSize-width={1024}
                shadow-mapSize-height={1024}
              />
              <directionalLight position={[-4, 4, -3]} intensity={0.5} color="#BDE0FE" />
              <Environment preset="studio" />

              {activeMode === "L" && <BoxLarge3D progress={progress} />}
              {activeMode === "M" && <BoxMediumDrawer3D progress={progress} />}
              {activeMode === "S" && <BoxSmallSkyHouse3D progress={progress} />}
              {activeMode === "XS" && <PouchXSCookieBag3D progress={progress} />}
              {activeMode === "BAG" && <BrandedClearBag3D progress={progress} />}
              {activeMode === "GIFT" && <FivePieceGiftSet3D progress={progress} />}

              <ContactShadows
                position={[0, -0.58, 0]}
                opacity={0.28}
                scale={8}
                blur={2.4}
                far={4}
                frames={1}
                key={activeMode}
              />
              <OrbitControls
                enablePan={false}
                enableDamping
                dampingFactor={0.06}
                minDistance={2.2}
                maxDistance={6.5}
                maxPolarAngle={Math.PI * 0.49}
              />
            </Canvas>

            {/* Minimal Top-Left Spec Overlay */}
            <div className="absolute top-5 left-5 pointer-events-none">
              <span className="text-[11px] font-black uppercase tracking-[0.18em] text-wishes-magenta">
                {activeSpec.code}
              </span>
              <h2 className="text-lg sm:text-xl font-black text-wishes-brown font-display">
                {activeSpec.title}
              </h2>
            </div>

            {/* Minimal Top-Right Reset/Auto Buttons */}
            <div className="absolute top-5 right-5 flex items-center gap-2">
              <button
                onClick={() => setAutoPlay((v) => !v)}
                className="px-3.5 py-2 rounded-full bg-white/90 backdrop-blur border border-wishes-brown/10 text-xs font-bold text-wishes-brown hover:border-wishes-magenta flex items-center gap-1.5 transition-colors"
              >
                {autoPlay ? <Pause className="w-3.5 h-3.5 text-wishes-magenta" /> : <Play className="w-3.5 h-3.5 text-wishes-magenta" />}
                <span>{autoPlay ? "Tạm dừng" : "Tự động mở hộp"}</span>
              </button>
              <button
                onClick={() => {
                  setAutoPlay(false);
                  setProgress(0);
                }}
                className="p-2 rounded-full bg-white/90 backdrop-blur border border-wishes-brown/10 text-wishes-brown hover:text-wishes-magenta transition-colors"
                title="Đóng hộp về 0%"
              >
                <RotateCcw className="w-4 h-4" />
              </button>
            </div>
          </div>

          {/* Bottom Interactive Kinematics Scrubber Bar */}
          <div className="px-6 py-5 bg-white border-t border-wishes-brown/10 flex flex-col sm:flex-row sm:items-center gap-4">
            <div className="min-w-[220px]">
              <div className="text-[11px] font-bold uppercase tracking-wider text-wishes-brown/60">
                Interactive Unboxing Kinematics
              </div>
              <div className="text-xs font-bold text-wishes-brown mt-0.5">
                {activeSpec.kinematicsLabel} ({progress}%)
              </div>
            </div>
            <input
              type="range"
              min={0}
              max={100}
              value={progress}
              onChange={(e) => {
                setAutoPlay(false);
                setProgress(Number(e.target.value));
              }}
              aria-label="Thanh trượt mở hộp 3D"
              className="w-full accent-[#ED3995] cursor-pointer h-2 rounded-lg bg-wishes-cream"
            />
          </div>
        </div>

        {/* Right 4 Cols: Clean Architectural Specification Sheet */}
        <div className="lg:col-span-4 space-y-6">
          <div className="p-6 rounded-[28px] bg-white border border-wishes-brown/10 space-y-5">
            <div>
              <p className="text-[11px] font-bold uppercase tracking-[0.18em] text-wishes-brown/50">
                Thông Số Kỹ Thuật Đề Cương
              </p>
              <h3 className="text-xl font-black font-display text-wishes-brown mt-1">
                {activeSpec.subtitle}
              </h3>
            </div>

            <div className="space-y-3 text-xs border-t border-wishes-brown/10 pt-4">
              <div className="flex justify-between gap-4">
                <span className="text-wishes-brown/60">Kích thước chuẩn:</span>
                <span className="font-bold text-wishes-brown text-right">{activeSpec.dimensions}</span>
              </div>
              <div className="flex justify-between gap-4">
                <span className="text-wishes-brown/60">Dòng bánh tương thích:</span>
                <span className="font-bold text-wishes-brown text-right">{activeSpec.pairedProduct}</span>
              </div>
              <div className="pt-2 border-t border-wishes-brown/10">
                <span className="text-wishes-brown/60 block mb-1.5">Thiết kế mặt trong (Interior):</span>
                <p className="text-wishes-brown font-medium leading-relaxed">{activeSpec.interiorDesc}</p>
              </div>
              <div className="pt-2 border-t border-wishes-brown/10">
                <span className="text-wishes-brown/60 block mb-2">Hệ mã màu chuẩn (Slide 25–26):</span>
                <div className="flex items-center gap-2 flex-wrap">
                  {activeSpec.exteriorColors.map((hex) => (
                    <span
                      key={hex}
                      className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-wishes-cream border border-wishes-brown/10 text-[11px] font-mono font-bold text-wishes-brown"
                    >
                      <span
                        className="w-3 h-3 rounded-full border border-black/10"
                        style={{ backgroundColor: hex }}
                      />
                      {hex}
                    </span>
                  ))}
                </div>
              </div>
            </div>

            <div className="pt-2 flex flex-col gap-2.5">
              <Link
                href="/cake-lab"
                className="w-full py-3 px-5 rounded-full bg-wishes-magenta text-white text-xs font-black uppercase tracking-wider flex items-center justify-center gap-2 hover:opacity-95 transition-opacity"
              >
                <WishesStarIcon size={15} className="text-wishes-yellow" />
                <span>Chế Tác Bánh Đặt Vào Hộp Này</span>
                <ArrowUpRight className="w-4 h-4" />
              </Link>
              <button
                onClick={() => setShowDielineCompare((v) => !v)}
                className="w-full py-2.5 px-4 rounded-full bg-wishes-cream text-wishes-brown text-xs font-bold border border-wishes-brown/10 hover:border-wishes-magenta/40 flex items-center justify-center gap-2 transition-colors"
              >
                <Eye className="w-3.5 h-3.5 text-wishes-magenta" />
                <span>{showDielineCompare ? "Ẩn bản vẽ trải phẳng gốc" : "Xem bản vẽ trải phẳng gốc (30%.pptx)"}</span>
              </button>
            </div>
          </div>

          {/* 5-Piece Gift Summary Quick Switcher */}
          <div className="p-5 rounded-[24px] bg-white/70 border border-wishes-brown/10 space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs font-black uppercase tracking-wider text-wishes-brown">
                5 Món Quà Tặng Kèm (Slide 38)
              </span>
              <button
                onClick={() => setActiveMode("GIFT")}
                className="text-[11px] font-bold text-wishes-magenta hover:underline"
              >
                Xem 3D trọn bộ →
              </button>
            </div>
            <div className="grid grid-cols-2 gap-2 text-[11px] font-semibold text-wishes-brown/80">
              <div className="flex items-center gap-1.5">
                <Layers className="w-3.5 h-3.5 text-wishes-sky" />
                <span>01. House Placemat</span>
              </div>
              <div className="flex items-center gap-1.5">
                <WishesHouseBoxIcon size={14} className="text-wishes-magenta" />
                <span>02. Ziczac Brochure</span>
              </div>
              <div className="flex items-center gap-1.5">
                <WishesForkIcon size={14} className="text-wishes-magenta" />
                <span>03. Mascot Spoons</span>
              </div>
              <div className="flex items-center gap-1.5">
                <WishesCandleIcon size={14} className="text-wishes-brown" />
                <span>04. Star Candles & Plate</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Side-by-Side Original Teammate Dieline Proof Gallery */}
      {showDielineCompare && (
        <div className="mt-10 p-6 sm:p-8 rounded-[32px] bg-white border border-wishes-brown/10">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-6">
            <div>
              <span className="text-[11px] font-bold uppercase tracking-[0.18em] text-wishes-magenta">
                Minh Chứng Đối Chiếu 1:1 Cùng Thiết Kế Bao Bì Nhóm
              </span>
              <h3 className="text-lg sm:text-xl font-black font-display text-wishes-brown">
                Bản Vẽ Trải Phẳng Gốc (Dieline Exterior & Interior — 30%.pptx & Thư Mục Đồ Án)
              </h3>
            </div>
            <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-wishes-brown/70">
              <WishesRibbonBowIcon size={16} className="text-wishes-magenta" />
              <span>Khớp 100% mã màu & mặt cắt</span>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {activeSpec.dielineImages.map((img, idx) => (
              <div
                key={idx}
                className="rounded-2xl bg-wishes-cream/60 border border-wishes-brown/10 p-4 flex flex-col gap-3"
              >
                <div className="relative h-64 sm:h-72 w-full rounded-xl overflow-hidden bg-white">
                  <Image
                    src={img.src}
                    alt={img.label}
                    fill
                    className="object-contain p-3"
                    sizes="(max-width: 768px) 100vw, 50vw"
                  />
                </div>
                <p className="text-xs font-bold text-wishes-brown text-center">{img.label}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}

useGLTF.preload("/models/v2/hero-signature-cake.glb");
useGLTF.preload("/models/v2/pastry-cinnamon-roll.glb");
useGLTF.preload("/models/v2/pastry-croissant-bow.glb");
useGLTF.preload("/models/v2/pastry-egg-tart.glb");
useGLTF.preload("/models/v2/mascot-bear-blanket.glb");
