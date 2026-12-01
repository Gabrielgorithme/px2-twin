# Vendored three.js

The 3D viewer must work offline, so three.js is copied here instead of loaded from a CDN.

| | |
|---|---|
| Package | `three` 0.170.0 (REVISION 170), MIT, see `LICENSE` |
| Source | `https://registry.npmjs.org/three/-/three-0.170.0.tgz` |
| Tarball integrity | `sha512-FQK+LEpYc0fBD+J8g6oSEyyNzjp+Q7Ks1C568WWaoMRLW+TkNNWmenWeGgJjV105Gd+p/2ql1ZcjYvNiPZBhuQ==` (checked on download, 2026-11-30) |

Files taken from the tarball, unchanged except one import path:

| Here | In the package |
|---|---|
| `three.module.min.js` | `build/three.module.min.js` |
| `addons/OrbitControls.js` | `examples/jsm/controls/OrbitControls.js` |
| `addons/GLTFLoader.js` | `examples/jsm/loaders/GLTFLoader.js`, with `'../utils/BufferGeometryUtils.js'` changed to `'./BufferGeometryUtils.js'` |
| `addons/BufferGeometryUtils.js` | `examples/jsm/utils/BufferGeometryUtils.js` |
| `addons/RoomEnvironment.js` | `examples/jsm/environments/RoomEnvironment.js` |

The bare specifier `three` is resolved by the import map in `px2_twin/web/3d/index.html`.
