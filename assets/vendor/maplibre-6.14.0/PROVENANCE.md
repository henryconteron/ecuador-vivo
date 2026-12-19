# MapLibre GL JS 6.14.0

Official npm package `maplibre-gl@6.14.0`, retrieved 2026-10-19 from
https://registry.npmjs.org/maplibre-gl/-/maplibre-gl-6.14.0.tgz using npm pack
with scripts disabled. Only dist/maplibre-gl.mjs, dist/maplibre-gl-worker.mjs, dist/maplibre-gl.css and
LICENSE.txt retained in this directory. No package install or lockfile changes.
License and third-party notices are in LICENSE.txt. Upstream:
https://github.com/maplibre/maplibre-gl-js.
Network map sources are separate from this engine and have their own terms.

SHA-256 of retained distribution bytes:
- maplibre-gl.mjs: 244d36122c1398da3a8259817cc6d71e04321afe6404f32606b4b6c6cc4f26fb
- maplibre-gl.css: bacba6a85a867fcf602f2ff88331b8acf7edf3fbd063a519888cfbff39970193
- maplibre-gl-worker.mjs: 5f1e2f0e1624082b7e88a06e4c86085992b0f8c02929801e552f3f7a119856a9

The ESM entry resolves the sibling worker at runtime. The initial vendoring
omitted it; browser review found HTTP404. Restored verbatim from the same pinned
official tarball; regression test requires its presence.
