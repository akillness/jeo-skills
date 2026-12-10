# Upstream Provenance: `phaserjs/phaser`

- **Repository**: <https://github.com/phaserjs/phaser>
- **Pinned Commit**: `6ec1b74c19b97045f2df23f7a3658fcd15d81ace` (`2026-12-09`)
- **License**: `MIT`
- **Primary Interface**: `hybrid`

## Installation & Setup Channels

- npm package: `npm install phaser` (`import Phaser from 'phaser'`)
- Official repository & `skills/`: `git clone https://github.com/phaserjs/phaser.git`
- CDN quick test: jsDelivr `phaser` bundle

## Key Architecture & Concepts

- **2D Browser Game Framework**: Canvas + WebGL rendering, Scene lifecycle, tilemaps, tweens, particle emitters, input, Web Audio, and Arcade/Matter physics.
- **Cross-Platform Web Targets**: Supports TypeScript, React/Vue wrappers, YouTube Playables, Discord Activities, and mobile wrappers.
- **Boundaries**: Route 3D Three.js games to `threejs-game-skills`, procedural WebGL2 pixel scenes to `pixelcore`, and frame-drop profiling to `game-perf`; gate installs and servers with user confirmation.
