# Nowhere Stop · 莫有站

Open **index.html** directly in a current WebGL browser. The page includes Three.js r128, the Blender mesh data, canvas graphics, styles and synthesized audio. It needs no server, installation or network. Spoken announcements depend on available system voices. The game includes flashing lights and sudden sounds.

Walk with WASD or arrows, drag to look, and use Z or the right mouse button to zoom. Aim the center reticle at a detail and click, tap or press Space to flag it. Touch controls are available on screen. Three errors undo the last correction. The first ride includes two fixed selections, then each ride draws five of ten at random.

## Environment

The original [GDD](GDD.md) describes the ride. The Blender edition replaces the box-built interior and platform with modular mesh assemblies. Runtime elements include the vinyl surface, glass views, lettering, people, straps, lighting and sound. The studio render shows the static environment under Cycles lighting.

![Static Blender study](studio/Car-0001.jpg)

Open [Car1108.blend](studio/Car1108.blend) to inspect the editable scene. The generator in studio/car.py is authoritative for the game geometry. It starts with an empty Blender scene and overwrites Car1108.blend when run, so save manual experiments separately. Blender 5.3.1 was used.

From the repository root, run these commands to regenerate and embed the environment after changing the generator.

```sh
blender --background --factory-startup --python studio/car.py
python3 studio/embed.py
node verify.cjs
```

The Node test uses the embedded Three.js library with mock browser surfaces. It checks the bilingual toggle, scene transitions, target raycasts, stalker, rollback, arrival and replay. It does not exercise the GPU, audio output or native touch events. Use Node 22 or later.

Three.js is distributed under the MIT license included in the page.
