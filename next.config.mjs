/** @type {import('next').NextConfig} */
const nextConfig = {
  output: "export",
  reactStrictMode: true,
  transpilePackages: ["three", "@react-three/fiber", "@react-three/drei", "gsap"],
  images: {
    unoptimized: true,
  },
};

export default nextConfig;
