import { defineConfig } from "vite";
import neutralino from "vite-plugin-neutralino";

export default defineConfig({
  build: {
    outDir: "resources",
  },
  plugins: [neutralino()],
});
