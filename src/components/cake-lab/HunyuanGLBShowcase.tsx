"use client";

import React, { useMemo } from "react";
import { useGLTF } from "@react-three/drei";
import * as THREE from "three";

export interface HunyuanModelEntry {
  id: string;
  label: string;
  category: string;
  price: number;
  priceFormatted: string;
  description: string;
  image: string;
  presetId: string;
  url: string;
  scaleSize: number;
  rotationY?: number;
}

export const HUNYUAN_3D_MODELS: HunyuanModelEntry[] = [
  {
    id: "hero-cake",
    label: "Signature Lambeth Cake",
    category: "Bánh Kem Kỷ Niệm • Ø 16cm",
    price: 420000,
    priceFormatted: "420.000 VNĐ",
    description:
      "Tác phẩm biểu tượng của Wishes: cốt Genoise vani Madagascar, mứt dâu tây Đà Lạt, ren sò Lambeth Wilton #21 và vòng cherry ruby đọng sương.",
    image: "/assets/lookbook-v2/cake_01.png",
    presetId: "preset-round-lambeth",
    url: "/models/v2/hero-signature-cake.glb",
    scaleSize: 2.3,
  },
  {
    id: "cat-y2k",
    label: "Bánh Mèo Ngầu Y2K",
    category: "Animal Party 3D • Ø 16cm",
    price: 485000,
    priceFormatted: "485.000 VNĐ",
    description:
      "Bánh điêu khắc chú mèo tròn trịa tai nhọn, mắt kính ngôi sao cam rực rỡ, họa tiết ngôi sao phun màu pastel và chân viền hoa kem.",
    image: "/assets/lookbook-v2/cake_02.png",
    presetId: "preset-cat-y2k",
    url: "/models/v2/mascot-cat-y2k.glb",
    scaleSize: 2.1,
    rotationY: 0,
  },
  {
    id: "puppy-bow",
    label: "Bánh Cún Nơ Xanh",
    category: "Animal Party 3D • Ø 16cm",
    price: 495000,
    priceFormatted: "495.000 VNĐ",
    description:
      "Mô hình chú cún kem xù đáng yêu với đôi tai cụp thắt nơ satin xanh baby, hộp quà ngọt ngào và cốt bánh bơ Pháp Échiré.",
    image: "/assets/lookbook-v2/cake_04.png",
    presetId: "preset-puppy-bow",
    url: "/models/v2/mascot-puppy-bow.glb",
    scaleSize: 2.1,
  },
  {
    id: "bunny-cream",
    label: "Bánh Thỏ Kem Dâu",
    category: "Animal Party 3D • Ø 16cm",
    price: 485000,
    priceFormatted: "485.000 VNĐ",
    description:
      "Thỏ Harajuku tai dài phủ kem nhung dâu mềm mượt, ôm quả cherry ruby mọng nước với cốt bánh strawberry velvet nhẹ thanh.",
    image: "/assets/lookbook-v2/cake_13.png",
    presetId: "preset-bunny-harajuku",
    url: "/models/v2/mascot-bunny-cream.glb",
    scaleSize: 2.15,
  },
  {
    id: "bear-blanket",
    label: "Bánh Gấu Chăn Ấm",
    category: "Animal Party 3D • Daily / Bento",
    price: 265000,
    priceFormatted: "265.000 VNĐ",
    description:
      "Chú gấu nhỏ đội mũ ngủ chấm bi ôm bánh quy ngôi sao vàng ấm áp, cảm hứng từ dòng bánh quy & bento Seoul đặc trưng của Wishes.",
    image: "/assets/lookbook-v2/cake_05.png",
    presetId: "preset-cookie-bear",
    url: "/models/v2/mascot-bear-blanket.glb",
    scaleSize: 2.05,
  },
  {
    id: "croissant-bow",
    label: "Croissant Nơ Lụa",
    category: "Daily Baked • Bơ Pháp Échiré",
    price: 58000,
    priceFormatted: "58.000 VNĐ",
    description:
      "Bánh sừng bò 27 lớp bơ Pháp Échiré giòn rụm vàng ươm, thắt nơ lụa xanh baby coquette thủ công mỗi sáng tại Thảo Điền.",
    image: "/assets/lookbook-v2/cake_07.png",
    presetId: "preset-croissant-bow",
    url: "/models/v2/pastry-croissant-bow.glb",
    scaleSize: 1.95,
  },
  {
    id: "cinnamon-roll",
    label: "Cinnamon Roll Sao",
    category: "Daily Baked • Cream Cheese",
    price: 60000,
    priceFormatted: "60.000 VNĐ",
    description:
      "Bánh quế cuộn Ceylon nướng thơm lừng, phủ kem phô mai mascarpone chảy ngọt dịu và rắc kẹo cốm ngôi sao pastel.",
    image: "/assets/lookbook-v2/cake_09.png",
    presetId: "preset-cinnamon-roll",
    url: "/models/v2/pastry-cinnamon-roll.glb",
    scaleSize: 1.9,
  },
  {
    id: "egg-tart",
    label: "Custard Egg Tart",
    category: "Daily Baked • Crème Brûlée",
    price: 35000,
    priceFormatted: "35.000 VNĐ",
    description:
      "Tart trứng ngàn lớp giòn tan ôm trọn nhân custard kem trứng sữa béo mịn nướng cháy mặt caramen chuẩn phong cách Lisboa.",
    image: "/assets/lookbook-v2/cake_10.png",
    presetId: "preset-egg-tart",
    url: "/models/v2/pastry-egg-tart.glb",
    scaleSize: 1.85,
  },
];

export default function HunyuanGLBShowcase({
  modelUrl,
  targetSize = 2.2,
  rotationY = 0,
}: {
  modelUrl: string;
  targetSize?: number;
  rotationY?: number;
}) {
  const { scene } = useGLTF(modelUrl);

  const normalized = useMemo(() => {
    const clone = scene.clone(true);
    const box = new THREE.Box3().setFromObject(clone);
    const size = new THREE.Vector3();
    const center = new THREE.Vector3();
    box.getSize(size);
    box.getCenter(center);
    const maxDim = Math.max(size.x, size.y, size.z, 0.001);
    const s = targetSize / maxDim;
    clone.position.set(-center.x * s, -box.min.y * s - 0.56, -center.z * s);
    clone.scale.setScalar(s);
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
    <group>
      {/* Gold Cake Board & Porcelain Studio Pedestal */}
      <mesh position={[0, -0.58, 0]} receiveShadow castShadow>
        <cylinderGeometry args={[1.56, 1.6, 0.04, 64]} />
        <meshStandardMaterial color="#E5C158" metalness={0.55} roughness={0.28} />
      </mesh>
      <mesh position={[0, -0.64, 0]} receiveShadow castShadow>
        <cylinderGeometry args={[1.68, 1.64, 0.08, 64]} />
        <meshPhysicalMaterial color="#FFFDF9" roughness={0.16} clearcoat={0.8} />
      </mesh>
      <mesh position={[0, -0.84, 0]} castShadow>
        <cylinderGeometry args={[0.42, 0.58, 0.34, 32]} />
        <meshPhysicalMaterial color="#FFFDF9" roughness={0.2} clearcoat={0.65} />
      </mesh>
      <mesh position={[0, -1.02, 0]} receiveShadow>
        <cylinderGeometry args={[0.78, 0.86, 0.06, 48]} />
        <meshPhysicalMaterial color="#F7EFE6" roughness={0.24} clearcoat={0.5} />
      </mesh>
      <primitive object={normalized} rotation={[0, rotationY, 0]} />
    </group>
  );
}
