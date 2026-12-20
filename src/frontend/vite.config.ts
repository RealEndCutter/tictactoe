import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import { fileURLToPath, URL } from "node:url";

const backend = `127.0.0.1:${process.env.APP_PORT || "5000"}`;

export default defineConfig({
  base: "./",
  server: {
    proxy: {
      "/ws": { target: `ws://${backend}`, ws: true },
      "^/(auth|game|user)(/|$)": `http://${backend}`,
    },
  },
  plugins: [
    react(),
    tailwindcss(),
  ],
  resolve: {
    alias: {
      "@": fileURLToPath(new URL("./src", import.meta.url)),
    },
  },
});
