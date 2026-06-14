/** @type {import('next').NextConfig} */
const BACKEND = process.env.BACKEND_ORIGIN || "http://localhost:8080";
const nextConfig = {
  reactStrictMode: true,
  // 브라우저는 같은 출처(3000)만 보고, Next 서버가 /api 를 백엔드(8080)로 프록시.
  // → SSH 포트포워딩 시 3000 한 개만 넘기면 됨.
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${BACKEND}/api/:path*` }];
  },
};
export default nextConfig;
