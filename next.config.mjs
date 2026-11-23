/** @type {import('next').NextConfig} */
const nextConfig = {
  output: "export",
  trailingSlash: true,
  reactStrictMode: true,
  transpilePackages: ["gsap"],
  images: {
    unoptimized: true,
  },
};

export default nextConfig;
