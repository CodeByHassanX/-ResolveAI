const api = process.env.API_ORIGIN || "http://127.0.0.1:8010";
const production = process.env.NODE_ENV === "production";
module.exports = {
  poweredByHeader: false,
  devIndicators: false,
  output: process.env.BUILD_STANDALONE === "1" ? "standalone" : undefined,
  async rewrites() {
    return ["/api/:path*", "/health", "/openapi.json"].map((source) => ({
      source,
      destination: api + source,
    }));
  },
  async headers() {
    return [
      {
        source: "/:path*",
        headers: [
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "Referrer-Policy", value: "no-referrer" },
          {
            key: "Content-Security-Policy",
            value: production
              ? "default-src 'self'; script-src 'self'; style-src 'self'; frame-ancestors 'none'; base-uri 'none'"
              : "frame-ancestors 'none'; base-uri 'none'",
          },
        ],
      },
    ];
  },
};
