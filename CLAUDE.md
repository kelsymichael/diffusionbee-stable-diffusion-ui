# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

DiffusionBee is a macOS desktop application for running Stable Diffusion locally. It's an Electron + Vue 2 frontend that spawns a Python backend process, communicating over stdin/stdout with a custom text-based protocol.

## Development Setup

### Prerequisites
- Node.js v16
- Miniforge (conda)
- Python 3.9.10 (via conda)

### Environment Setup
```bash
conda create -n diffusion_bee_env python=3.9.10
conda activate diffusion_bee_env
pip install -r backends/stable_diffusion/requirements.txt
cd electron_app && npm install
```

### Running the App
```bash
cd electron_app
npm run electron:serve     # Dev mode with hot-reload
npm run serve:ui           # Browser-only UI dev (no Electron)
```

### Building
```bash
cd electron_app
npm run electron:build     # Production build (requires APPLE_ID, APPLE_ID_PASSWORD, BACKEND_BUILD_PATH, BUILD_ARCH env vars)
```

### Linting
```bash
cd electron_app
npm run lint
```

## Architecture

### Two-Process Model

The app runs two processes that communicate via a custom stdin/stdout protocol:

1. **Electron/Vue frontend** (`electron_app/`) — UI, job queue management, file dialogs, history
2. **Python backend** (`backends/stable_diffusion/diffusionbee_backend.py`) — ML model loading, image generation, model conversion

### Frontend → Backend Communication

Messages flow through a bridge layer using 4-character message codes:

- **Frontend sends** via `send_to_py()` (`py_vue_bridge.js`) → IPC to main process → `bridge.js` writes to Python's stdin with `b2py` prefix
- **Backend sends** via stdout with `sdbk` prefix → `bridge.js` parses newline-delimited messages → IPC `to_renderer` channel → `py_vue_bridge.js` dispatches by 4-char code

Key message codes from backend:
- `inrd` — input ready (backend idle)
- `inwk` — working on input
- `nwim` — new image generated (JSON with `generated_img_path`)
- `dnpr` — progress update (percentage)
- `mdld` — model loaded
- `mltl` — model loading title
- `errr` — error
- `gnms` — generation state message

Frontend sends:
- `t2im {json}` — text-to-image request
- `rapp {applet_name} {json}` — run applet
- `t2im __stop__` — interrupt generation

### Frontend Structure (electron_app/src/)

- `background.js` — Electron main process entry point, window creation
- `bridge.js` — Spawns Python backend, manages stdin/stdout pipe
- `preload.js` — Electron preload script, exposes IPC to renderer via `contextBridge`
- `py_vue_bridge.js` — Renderer-side message dispatcher between Python and Vue
- `native_functions.js` — Main-process IPC handlers (file dialogs, save/load data, clipboard, model import, upscaling via realesrgan)
- `native_functions_vue_bridge.js` — Renderer-side wrappers for native functions
- `App.vue` — Root component, manages app state, splash screen, page routing
- `StableDiffusion.vue` — Renderless component that handles the SD protocol state machine (model loading, generation progress, callbacks)
- `SDManager.vue` — Renderless component implementing the job queue (groups of jobs, progress tracking, gallery updates)
- `components/PagesRouter.vue` — Client-side page router (no vue-router; uses CSS display toggle)

### Page Components (electron_app/src/pages/)

Each page is a Vue SFC registered in PagesRouter. Pages expose static properties (`title`, `icon`, `sidebar_show`, `home_category`) used by the router for navigation.

### Backend Structure (backends/)

- `stable_diffusion/diffusionbee_backend.py` — Main entry point, stdin read loop, dispatches to `StableDiffusion` generator or applets
- `stable_diffusion/stable_diffusion/` — Core SD pipeline (schedulers, CLIP tokenizer, ControlNet, plugins, utils)
- `stable_diffusion_tf_models/` — TensorFlow model implementations (autoencoder, CLIP encoder, diffusion model, ControlNet)
- `model_converter/` — Converts PyTorch .ckpt/.safetensors to internal `.tdict` format
- `stable_diffusion/applets/` — Extensible applet system for non-SD tasks (e.g., frame interpolation)

### Data Storage

All user data lives in `~/.diffusionbee/`:
- `images/` — Generated images
- `imported_models/` — Converted custom models (.tdict)
- `downloaded_assets/` — Downloaded assets
- `inp_images/` — Input images (from canvas/inpainting)
- `app_data_2.json` — Persistent app state (history, settings, custom models)

### Key Patterns

- **No vue-router**: PagesRouter keeps all pages mounted and toggles visibility via CSS `display:none`/`display:block`
- **Renderless components**: `StableDiffusion.vue` and `SDManager.vue` render empty `<div>` and manage state/logic only
- **Vue.set everywhere**: Vue 2 reactivity requires `Vue.set()` for adding dynamic properties
- **Synchronous IPC**: Most renderer→main IPC calls use `sendSync` (blocking)
- **Applet system**: External applets can be registered dynamically via `registered_ext_applets` in app state, rendered by `AppletPage.vue` with form-driven inputs/outputs
