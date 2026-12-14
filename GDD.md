# Nowhere Stop (莫有站) — Game Design Document (GDD)

## 1. Document Overview & Concept Identity

| Field | Specification |
| :--- | :--- |
| **Title** | Nowhere Stop (Traditional Chinese: `莫有站`) |
| **Genre** | First-Person 3D Liminal Observation Horror |
| **Setting** | Taipei Metro Bannan Line (`BL`), Car `1108`, en route to `BL15` Zhongxiao Fuxing (`忠孝復興`) |
| **Runtime & Stack** | Single-file HTML5 WebGL (`Three.js r128`, `Tailwind CSS 3.4.17`), procedural HTML5 `CanvasTexture`s, procedural Web Audio API + fail-safe Web Speech API |
| **External Assets** | Zero external image, model, or audio files |
| **Localization** | Live bilingual toggle: English (`en`) and Traditional Chinese (`zh-TW` / `繁體中文`) across UI, subtitles, toasts, and PA cues |
| **Session Length** | \~2–5 minutes per ride (designed for replayability via randomized anomaly selection) |

**Core Premise:** The player blinks awake from a nap inside a normal, half-packed Taipei Metro car. When the train enters a tunnel and the lights cut out, every other passenger vanishes and the cabin shifts into a liminal, yellow-green fluorescent state. To escape and reach Zhongxiao Fuxing Station, the player must walk the cabin, spot and fix **5 randomized anomalies** drawn from a **10-anomaly pool**, and avoid false-flagging normal MRT details.

## 2. Narrative Flow & 5-Phase State Machine

The game runs as a 5-state lifecycle stored in `state.phase`:

| Phase | Trigger / Window | Camera & Cabin State | Audio & Atmospheric Cues |
| :--- | :--- | :--- | :--- |
| `title` | Initial load | Slow automated pan (`x = sin(0.25t) * 0.2`, `y = 1.55`, `z = 4.2 + cos(0.2t) * 1.4`) looking down the car behind a dark glassmorphic title overlay. | Audio locked until user clicks **Board Train (Start)**. |
| `intro` | `0.0s – 5.6s` | Seated on right bench (`x = 0.95, y = 1.18, z = 2.2`, `yaw = 0.42π`). CSS eyelids blink awake (`100% → 35%` at `450ms`, `95%` at `1100ms`, `0%` open at `1550ms`). Bright white lights, 7 gently swaying commuters, all 10 slots in normal Taipei Metro state. | `normal` mode: soft commuter chatter (`0.08`), low fluorescent hum (`0.015`), train rumble (`0.14`) + rhythmic rail clack. |
| `blackout` | `5.6s – 7.95s` | Train enters deep tunnel. Two black flickers (`+0ms`, `+220ms`), then full blackout at `+520ms`. While dark, all passengers vanish, player stands in center aisle (`x = 0, y = 1.62, z = 1.8`, `yaw = 0`), and 5 anomalies activate. Lights buzz back on at `+2350ms`. | `playPowerCut()` sawtooth drop; `blackout` mode cuts chatter and hum dead while raising rumble (`0.24`), then shifts to `liminal`. |
| `playing` | Until `fixed.size === 5` | Free-walk first-person exploration under sickly Backrooms yellow-green lighting (`#dbe09a`), elevated fog (`0.055`), fluorescent flicker on `ceilingLights[1]`, and active HUD/crosshair/zoom/touch controls. | `liminal` mode: zero chatter, loud 60Hz/120Hz hum (`0.085`), rail clack, periodic detuned PA announcements (`24–34s`), and Look-Away glass knocks. |
| `ending` | `1.05s` after 5th fix | Power cuts to black; at `+1700ms` crisp white lights, all 7 commuters, and the `BL15 忠孝復興` platform return (`trainSpeed = 0`). Left-side sliding doors animate open (`doorOpenProgress: 0 → 1`). Victory overlay appears at `+4800ms` with elapsed time, false-flag count, and **Ride Again**. | `playPowerCut()`, then `station` mode (chatter returns, rail rumble stops) + 4-note Taipei Metro arrival chime. |

## 3. Core Gameplay Loop, Rules & Stakes

* **Randomized 5-of-10 Anomaly Pool (`pickRunAnomalies`):** Every ride selects `ANOMALIES_PER_RUN = 5` slots from `ALL_ANOMALIES` (10 total) using a Fisher-Yates shuffle.
  * **Run 1:** Guarantees the two signature anomalies (`drink` and `priority`) plus 3 randomly selected anomalies from the remaining 8.
  * **Run 2+:** Pure random 5-of-10 selection on every replay.
  * **Unified Decoys:** All 5 unselected slots remain in their authentic Taipei Metro baseline state and remain raycast-inspectable, preventing players from solving the cabin by crosshair sweeping alone.
* **Inspection & Raycasting (`checkAimTarget`, `handleInspectAction`):** A center-screen `THREE.Raycaster` checks all registered slot meshes within `6.4m` (`8.5m` while zoomed). Aiming at any inspectable slot highlights the crosshair amber without revealing whether it is anomalous or normal.
* **3-Strike Mistake System:** Flagging a normal slot increments `strikes` and `totalFalseFlags`, plays an error buzz, and flashes crimson (`#7f1d1d`). Reaching **3 strikes** resets `strikes` to `0` and reverts the most recently fixed anomaly (if any), maintaining tension without causing an unrecoverable soft-lock.
* **Progressive Cabin Recovery:** Fixing an anomaly triggers a `420ms` fluorescent blackout dip (`fixBlackoutActive`), plays a relay click + C-major harmonic triad, and linearly interpolates cabin light color from `#dbe09a` toward `#f8fafc` (and fog density from `0.055` down to `0.035`) across the 5 fixes.

## 4. Complete 10-Anomaly Catalog

| Slot ID | Cabin Location | Normal Taipei Metro Baseline | Anomalous State | Special Behavior |
| :--- | :--- | :--- | :--- | :--- |
| `drink` | Right wall, middle (`x = 1.42, z = 0.98`) | Red-slashed cup: `禁止飲食 / NO FOOD OR DRINK` (`Fine NT$1,500 – NT$7,500`) | Green checkmark: `開放飲水 / DRINKING WATER IS ALLOWED` (`Please stay hydrated on board`) | Guaranteed on Run 1. |
| `priority` | Front-left priority section (`x = -1.42, z = -7.4`) | Dark navy seats (`#1e3a8a`) + `博愛座 PRIORITY SEAT` ("Please offer your seat to those in need.") | **Crimson seats (`#b91c1c`)** + red sign: *"You can ask the person to get up if you think the person is not qualified for the seat."* (`若認為對方不符合資格，可要求對方讓座。` / `⚠ ENFORCE IMMEDIATELY`) | Guaranteed on Run 1; seats and sign are both clickable. |
| `marquee` | Above front-left door (`x = -1.41, y = 2.18, z = -4.8`) | Green/amber LED: `下一站：忠孝復興 BL15` / `Next: Zhongxiao Fuxing` | Blood-red LED: `下一站：莫有站 BL00` / `Next: Nowhere Stop` | Standard inspect fix. |
| `window` | Right front-middle window (`x = 1.46, z = -2.4`) | Dark rushing subway tunnel walls & cables | Endless mono-yellow Backrooms Level 0 corridor with ceiling lights & dark doorways | Scrolls at `0.35x` speed vs. `1.0x` tunnel scroll speed. |
| `silhouette` | Front inter-car door & car plate (`z = -9.4` to `-11.0`) | Empty dark inter-car glass + blue-trimmed `1108` plate | Tall black figure with glowing pinprick eyes + red `莫有站` plate | **Look-Away Stalker:** Advances closer (`z = -11.0 → -10.35 → -9.92 → -9.62`) every `4.2s` while the player looks away (`-cos(yaw) > -0.25`), playing a glass double-knock. |
| `routemap` | Overhead middle-right door (`x = 1.42, y = 2.18, z = 0`) | Blue Bannan Line (`BL 板南線`) with 7 Taipei stations | Dark red `BL00 莫有線 Nowhere Line` with all 7 stations renamed `莫有站` | Standard inspect fix. |
| `sticker` | Middle-left door leaf (`x = -1.44, y = 1.32, z = -0.55`) | Yellow `小心夾手 / Watch Your Fingers` with 5-finger hand | Sickly pale yellow `伸手出去 / REACH INTO THE GAP` with elongated 7-finger hand | Fine detail rewards Inspection Zoom. |
| `straps` | Back-right overhead grab rail (`x = 0.65, z = 1.0..4.0`) | White hanging rings (`拉環`) swaying gently with rail motion | Cluster of straps tinted red (`#ef4444`) and frozen rigid sideways at `1.12 rad` (\~64°), defying gravity | Uses an invisible box hitbox (`0.55 × 0.55 × 3.3m`) for clean clicking. |
| `intercom` | Back-left wall beside rear door (`x = -1.42, y = 1.38, z = 5.75`) | Silver/blue `緊急對講機 / EMERGENCY INTERCOM` with red PUSH button | Black/red panel: `不要按 / DO NOT CALL FOR HELP — NO ONE IS DRIVING THIS TRAIN` | Standard inspect fix. |
| `back_priority` | Rear-right priority section (`x = 1.42, z = 7.4`) | Dark navy seats (`#1e3a8a`) + standard `博愛座 PRIORITY SEAT` sign | Pitch-black seats (`#09090b`) + black sign: `保留給看不見的乘客 / RESERVED FOR UNSEEN PASSENGERS` with staring eyes | Seats and sign are both clickable. |

## 5. Controls, Camera & Ergonomics

| Action | Desktop Input | Touch / Mobile Input | Tuning & Constraints |
| :--- | :--- | :--- | :--- |
| **Look Around** | Click-and-drag anywhere on canvas, or `Q` / `E` keys | Touch-and-drag anywhere on canvas | Works without Pointer Lock; drag sensitivity `0.0042` (`0.0022` zoomed); pitch clamped `[-0.95, 0.95]` rad. |
| **Walk / Strafe** | `W A S D` or Arrow keys | Bottom-left directional pad (`▲ ◀ ▼ ▶`) | Aisle bounds `x ∈ [-0.76, 0.76]`, `z ∈ [-8.35, 8.35]`; speed `2.65 m/s` (`1.5 m/s` zoomed); head-bob `sin(9.5t) * 0.028`. |
| **Inspection Zoom** | Hold Right-Click (`contextmenu` disabled) or press `Z` to toggle | Bottom-right `🔍 Zoom` toggle button | Smooth FOV lerp `68° ↔ 32°`, darkened vignette, focus ring crosshair, raycast reach extended to `8.5m`. |
| **Inspect / Fix** | Short Left-Click (no drag), `Space`, or `Enter` | Tap canvas or bottom-right `Inspect` button | Evaluates center-screen crosshair hit against `interactables`. |

## 6. 3D Spatial Architecture & Procedural Art Pipeline

* **Modular Cabin Shell:** `3.1m` wide × `2.48m` high × `19.4m` long interior (`cabinGroup`) with continuous rail sway (`sin(2.2t) * 0.008 + sin(5.7t) * 0.0025`). Features 3 sliding double-door bays per side (`z = -4.8, 0, +4.8`), yellow floor door-zone strips, 8 longitudinal benches (4 regular blue `#3b82f6`, 4 priority navy `#1e3a8a`), 3 center stainless poles, dual overhead grab rails (`y = 2.08`), swaying hanging straps, and front/rear inter-car glass bulkheads (`z = ±9.5`).
* **Stylized Commuters:** 7 low-poly passengers (`passengersGroup`: 5 seated, 2 standing) present during `intro` and `ending`, swaying gently with train motion.
* **Ending Station Platform:** `stationGroup` positioned outside the left doors (`x = -4.6` platform floor, `x = -6.5` wall with `BL15 忠孝復興` signage, dedicated point light), hidden until `ending`.
* **Procedural CanvasTexture Library (`makeCanvasTexture`):** Generates all 16 textures at runtime (`256×96` car plates up to `1024×192` route maps). Tunnel and Backrooms window textures use `THREE.RepeatWrapping` with continuous UV `offset.x` scrolling.
* **Lighting & Post-Atmosphere:** `ACESFilmicToneMapping` (`exposure: 1.05`), 5 ceiling `PointLight`s (`z = -7.5` to `+7.5`) paired with 10 emissive ceiling strip meshes, exponential fog (`THREE.FogExp2`), erratic fluorescent flicker on `ceilingLights[1]`, and layered CSS vignette/flash/eyelid overlays.

## 7. Procedural Audio & Dread Systems (`MetroAudio`)

All sound is synthesized in real time via the Web Audio API (plus a fail-safe `speechSynthesis` whisper) with a live mute toggle:

* **Fluorescent Hum:** 60Hz sawtooth (low-pass `180Hz`) + 120Hz sine; subtle (`0.015`) in `normal` mode, oppressive (`0.085`) in `liminal` mode.
* **Train Rumble & Rail Clack:** 2-second looping white noise through a `110Hz` low-pass filter, layered with a double-pulse triangle oscillator (`95Hz → 38Hz`) firing every `1650ms`.
* **Commuter Chatter:** Bandpass-filtered noise (`650Hz`, Q `2.2`) active only in `normal` (`0.08`) and `station` (`0.09`) modes.
* **Detuned PA Announcement Loop:** Fires every `24–34s` during `playing`, synthesizing a drooping 3-note chime (`622Hz, 540Hz, 448Hz` bent downward 7%) followed by a low-pitched whispered `SpeechSynthesisUtterance` (`"下一站，莫有站。"` / `"Next stop... Nowhere Stop."`, rate `0.68`, pitch `0.45`, volume `0.32`).
* **Event SFX:**
  * *Power Cut:* Sawtooth sweep `160Hz → 28Hz` (`0.45s`).
  * *Glass Knock:* Double sine tap `290Hz → 110Hz` when the Look-Away Silhouette advances.
  * *Fix:* Square relay click (`110Hz → 35Hz`) + C-major triad (`523.25, 659.25, 783.99Hz`).
  * *Error:* Sawtooth buzz (`115Hz → 82Hz`).
  * *Arrival Chime:* 4-note melodic Taipei Metro chime (`659.25, 587.33, 523.25, 783.99Hz`).

## 8. UI Architecture & Technical Notes

* **Overlay Z-Index Stack:** Title / Help / Ending modals (`z-50`), Top HUD & Feedback Toast (`z-40`), Eyelids / Subtitles / Touch Controls (`z-30`), Flash Overlay (`z-25`), Crosshair & Inspect Prompt (`z-20`), Vignette (`z-15`).
* **Lifecycle Hygiene:** Encapsulated inside a strict-mode IIFE with centralized timeout tracking (`clearAllTimers()`), `dt` clamped to `0.05s`, responsive `window.resize` handling, and `try/catch` protection around `window.speechSynthesis`.
* **Extensibility Hooks:** Adding new anomalies requires only (1) creating a normal/wrong `CanvasTexture` or 3D mesh state, (2) registering the mesh via `registerInteractable(mesh, slotId)`, (3) adding `slotId` to `ALL_ANOMALIES` and `I18N.*.fixedNames`, and (4) toggling its visual state in `applyAnomalyVisuals()`.