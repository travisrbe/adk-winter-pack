import { defineConfig } from "vite";

export default defineConfig({
  base: "./", // GitHub Pages serves the site from /<repo>/
  server: { fs: { allow: [".."] } }, // the drawings live in ../design/drawings
});
