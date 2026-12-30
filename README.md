# N'KaoJai

[**Open NKJ Studio**](https://kaojai-ai.github.io/nkj-studio/) · [Watch the Thai introduction](Thai.mp4) · [Compare the three forms](Showreel.mp4) · [Read the character guide](Guide/Character-guide.pdf)

**Basic** floats without limbs. **Mini** adds short arms with round ends and two little feet. **Full** has long enough arms for a wai, small thumbs, and broad, rounded toes. Mini uses Full’s entire head at the same scale. The face panel, eyes, smile, front point and antenna all line up.

![Neutral front views at a common face scale](Guide/Forms.png)

## First minute in Studio

1. Open [NKJ Studio](https://kaojai-ai.github.io/nkj-studio/) in a current browser with WebGL 2. Click the colored name to choose a character. Use the lower-left switch to [transform between forms](Guide/Form-change.mp4). Drag to orbit and scroll or pinch to zoom.
2. Choose **Motion → Talk → Thai hello** to hear the recorded voice. Choose **Thai tagline** or **Thai help** for the other lines. At the bottom of **Talk**, **Add voice** opens a local recording.
3. Choose **Signal → Thinking** for a slow yellow pulse. Choose **On** for a lit still or **Rainbow** for a color loop. **Off** restores the original tip color.
4. Use **Export** to save an image, a video, a sequence of PNG frames or a GLB. See [the controls and integration examples](Studio/README.md).

For offline use, download [Studio/index.html](Studio/index.html) and open it locally. The renderer, models, four spoken takes and fonts are embedded. A local recording stays in the browser.

## Choose a character

| Character | Basic | Mini | Full | Signature |
| --- | --- | --- | --- | --- |
| **N'KaoJai** | Dance | Wave | Wave | Teal, direct and confident |
| [**N'KaoOk**](Cast/KaoOk) | Nod | Bow | Wai | Rose gold with a daisy, gentle and welcoming |
| [**N'KaoPan**](Cast/KaoPan) | Celebrate | Celebrate | Dance | Orange with a spinning propeller beanie, playful and curious |
| [**N'KaoPro**](Cast/KaoPro) | Think | Point | Present | Navy with glasses and a teal tie, calm and precise |

[Watch the four Mini gestures together](Guide/Mini-gestures.mp4). Studio starts each character with the gesture shown above. If you select a compatible action or recording, it continues when you switch. Only N'KaoPan has an open mouth and a tongue. N’KaoJai, N’KaoOk and N’KaoPro keep their usual smile. Its center rises and settles gently while the two rounded ends stay in place.

![All four characters and their three forms](Guide/Family.png)

Each companion folder includes a **Blender master**, **animated GLB** and **transparent portrait** per form. N'KaoJai also has the film, exchange, print and reference files below. The [character menu](Guide/Studio-Cast.png) and [Mini view](Guide/Studio-Mini.png) show where to find the controls.

## Choose a file

| Use | Basic | Mini | Full |
| --- | --- | --- | --- |
| Edit, pose and render in Blender | [Basic.blend](Basic/Basic.blend) | [Mini.blend](Mini/Mini.blend) | [Full.blend](Full/Full.blend) |
| Load in a web app | [Basic.glb](Basic/Basic.glb) | [Mini.glb](Mini/Mini.glb) | [Full.glb](Full/Full.glb) |
| Use fewer triangles | [Basic-Lite.glb](Basic/Basic-Lite.glb) | [Mini-Lite.glb](Mini/Mini-Lite.glb) | [Full-Lite.glb](Full/Full-Lite.glb) |
| Transfer the skeleton and baked actions | [Basic.fbx](Basic/Basic.fbx) | [Mini.fbx](Mini/Mini.fbx) | [Full.fbx](Full/Full.fbx) |
| Select actions and signals in USD | [Basic.usdc](Basic/Basic.usdc) | [Mini.usdc](Mini/Mini.usdc) | [Full.usdc](Full/Full.usdc) |
| Preview a single performance in AR | [Basic · Dance](Basic/Basic.usdz) | [Mini · Wave](Mini/Mini.usdz) | [Full · Wave](Full/Full.usdz) |
| Place a transparent still | [Basic.png](Basic/Basic.png) | [Mini.png](Mini/Mini.png) | [Full.png](Full/Full.png) |
| Match the still with a glowing tip | [Basic lit](Basic/Lit.png) | [Mini lit](Mini/Lit.png) | [Full lit](Full/Lit.png) |
| Supply a four-view reference to a generator | [Basic turnaround](Basic/Turnaround.png) | [Mini turnaround](Mini/Turnaround.png) | [Full turnaround](Full/Turnaround.png) |
| Edit vector outlines | [Basic sheet](Basic/Model-sheet.svg) | [Mini sheet](Mini/Model-sheet.svg) | [Full sheet](Full/Model-sheet.svg) |
| Look up actions and controls | [19 actions](Basic/actions.json) | [28 actions](Mini/actions.json) | [29 actions](Full/actions.json) |
| Overlay a transparent motion clip | [Bounce](Basic/Movies/Transparent/Bounce.webm) | [Wave](Mini/Movies/Transparent/Wave.webm) | [Wave](Full/Movies/Transparent/Wave.webm) |
| Print a 100 mm color proof | [Basic 3MF](Basic/Print/Basic-100mm.3mf) | [Mini 3MF](Mini/Print/Mini-100mm.3mf) | [Full 3MF](Full/Print/Full-100mm.3mf) |
| Print a 100 mm single-material proof | [Basic STL](Basic/Print/Basic-100mm.stl) | [Mini STL](Mini/Print/Mini-100mm.stl) | [Full STL](Full/Print/Full-100mm.stl) |

**For a collectible with separate limbs**, use the [five-piece kit](Full/Print/Socket-kit/README.md). Watch the [assembly](Full/Print/Socket-kit/Assembly.mp4) before slicing. Each form in the table is also available as a single-piece print.

## Make a speaking shot

For the whole performance, open [Basic Thai.blend](Basic/Movies/Thai.blend), [Mini Thai.blend](Mini/Movies/Thai.blend) or [Full Thai.blend](Full/Movies/Thai.blend) in Blender 4.3.2. Press Space to play. All three scenes have the three edited Thai WAVs packed inside, matching animation strips and a 1080 × 1080 camera. Render Animation writes an MP4 to a **renders** folder beside the scene.

| Studio take | Body action | WAV | First frame in Thai.blend | Length | Clean MP4 |
| --- | --- | --- | ---: | ---: | --- |
| Thai hello | IntroThai | [Intro-TH](Voice/Intro-TH.wav) | 1 | 87 frames | [Basic](Basic/Movies/IntroThai.mp4) · [Mini](Mini/Movies/IntroThai.mp4) · [Full](Full/Movies/IntroThai.mp4) |
| Thai tagline | TaglineThai | [Intro-TH2](Voice/Intro-TH2.wav) | 88 | 38 frames | [Basic](Basic/Movies/TaglineThai.mp4) · [Mini](Mini/Movies/TaglineThai.mp4) · [Full](Full/Movies/TaglineThai.mp4) |
| Thai help | HelpThai | [Intro-TH3](Voice/Intro-TH3.wav) | 126 | 93 frames | [Basic](Basic/Movies/HelpThai.mp4) · [Mini](Mini/Movies/HelpThai.mp4) · [Full](Full/Movies/HelpThai.mp4) |
| English intro | IntroEnglish | [Intro-EN](Voice/Intro-EN.wav) | Separate take | 216 frames | [Basic](Basic/Movies/IntroEnglish.mp4) · [Mini](Mini/Movies/IntroEnglish.mp4) · [Full](Full/Movies/IntroEnglish.mp4) |

The [Thai introduction](Thai.mp4) alternates Full, Basic and Full. It runs for 218 frames at 24 fps, about 9.08 seconds. Use the [combined WAV](Voice/Thai.wav), [MP3](Voice/Thai.mp3) or [subtitles](Voice/Thai.srt) when editing. The three supplied recordings were trimmed at the edges, mixed to mono and level-balanced. Pauses within each line and the original pace are preserved. The English take is an optional original synthetic voice.

The regular Blender masters, GLBs, FBXs and USDC files contain the facial animation. Pair a single recording with the first frame of the corresponding action. [Voice](Voice/) contains matching 48 kHz WAVs, MP3s, SRTs and frame-by-frame JSON weights. The [speech controller](Studio/source/speech.js) detects the character’s mouth controls automatically. Use the updated GLB and controller together when importing a new voice.

Use the [shot recipes](Guide/Movie-references.md) for image-to-video generation. Each form includes eight transparent views, a still per action, 24 fps MP4 references and shadow-free VP9 WebMs in **Movies/Transparent**. The spoken WebMs include Opus audio. Some players discard alpha. Use Studio’s transparent PNG frames and WAV in those editors.

## Model direction

The chat bubble is the body. The white panel bows outward. Its point falls toward the viewer’s lower left and stays inside a continuous teal rim. Only the front carries this point. The rear surface is a plain rounded rectangle. In Basic a viewer directly behind the floating character can see the tip of the front lip below the shell.

Basic has a shorter antenna and a shell about 43% as deep as it is wide. Mini and Full share a thicker panel and a shell about 60% as deep as it is wide. Their four limbs seat directly in the shell with a fine contact line. The tail clears the right leg. Mini’s small, rounded hands have no thumb. On Full, the arm runs smoothly into a mitten with one small thumb. A nearly cylindrical leg flares into a domed toe about 1.3 times as wide as the leg. A shallow dip at the instep flows into a rounded toe above one flat sole. See the [foot profile](Guide/Foot-profile.png), [three hand angles](Guide/Hands.png), [joint views](Guide/Joins.png) and [matte turntable](Guide/Studio-orbit.mp4).

**Antenna motion.** The post is seated in the shell. In [Basic Bounce](Basic/Movies/Bounce.mp4), [Mini Bounce](Mini/Movies/Bounce.mp4) and [Full Bounce](Full/Movies/Bounce.mp4) the stem stays upright, at a constant length, and the ball stays round. When the face turns or tilts, the antenna moves with it. Only Think and LookAround add a slight tilt of their own, capped at 0.65°.

N’KaoJai opens in Wave on both standing forms. Use Hello for the full lift and return. Let posture and timing carry the feeling. A short dip and a quick lift communicate joy. A held lean communicates determination. The face can stay calm. The rig, hidden attachment geometry, proportions and motion timing are modeled interpretations of the supplied references.

## Edit the performance

1. Open a master in Blender 4.3.2. Press Space to play or F12 to render. Select the armature in the Outliner and enable overlays with Shift + Alt + Z to see the rig in Pose Mode.
2. In **Dope Sheet → Action Editor**, duplicate the action before editing. Set the timeline from frame 1 through the count in that form’s actions.json. The extra final key is a closing copy for looping.
3. **Root** controls travel. **Shell** tilts and compresses the body. The Mini and Full legs branch from Root so their soles can stay still as the shell moves. Adjust the thigh and shin when changing the body pose. L and R follow the character’s own perspective.
4. In Pose Mode select **Eyes** or **Smile**. Edit the keyed custom properties in **Bone Properties** to drive the shape keys. On the three single-stroke characters, use **SpeakSoft** on the Smile bone. Zero gives the resting smile and one gives a small lift at the center. Place a few smooth peaks through each phrase and return to zero during pauses. N’KaoPan keeps **SpeakWide**, **SpeakSmall** and **SpeakDeep** for the open mouth and tongue. Keep the eyes as opaque circles for speech and everyday movement.
5. Save **Sorry**, **Euphoria**, **Angry** and **Frightened** for [exceptional moments](Guide/Expressions.mp4). Only Sorry adds a tear. For Sorry, Full brings both hands together in a wai and Mini lifts both short arms before bowing. All four poses return to the calm face.
6. For close-ups, leave the render-only surface subdivision and short fibers enabled. For vinyl, disable the Plush modifier and use the [material library](Materials/README.md). Keep the tip material assigned when using the signal.

Blender uses +Z up, facing −Y. GLB and USD use +Y up, facing +Z. Scale the loaded root as a unit. The Lite GLBs retain the rig, actions and shape keys and omit UVs. Use the standard GLBs for custom textures.

## Light the ball

[Watch Mini’s two detection flashes](Guide/Detected.mp4) · [Compare six native light patterns](Guide/Signals.mp4) · [Watch a Rainbow loop](Guide/Rainbow.mp4) · [See the Studio controls](Guide/Signal.png)

For a simple two-state image, place Lit.png at the same size and position as the corresponding hero. Both have transparent backgrounds.

The ball starts in the shell color. Only the tip lights up. N’KaoPan’s signal is in the propeller hub. Blender and USDC have seven native states called Off, Detected, Thinking, Processing, Complete, Attention and Steady. Studio calls Steady **On** and adds **Rainbow**, editable short and long beats and a separate light speed.

- **Studio** starts at 2×. **Detected** flashes at the start and midpoint of the two-second loop. Mix up to five short or long beats with a soft pulse or flat on/off timing. Use **Loop light only** to export one cycle on the current pose.
- **Blender** has a Signal object. Set its Glow property between 0 and 1, or assign a Signal action in the Action Editor. Keep compositing enabled to render the glow.
- **Three.js** uses [antenna.js](Studio/source/antenna.js). A plain GLB opens with the teal tip. Call the [controller](Studio/README.md#use-the-signal-in-threejs) after the animation mixer to drive the tip, halo and local light.
- **USDC** offers independent action and signal variants on /NKaoJai. Start at time code 0, set the duration to the chosen clip and skip the repeated end sample when looping. Rest recovers the neutral bind pose. The USDZ previews contain one action at a nominal 30 cm scale.
- **FBX** carries the skeleton, face shapes and baked gestures. Use a new emissive material on the tip for a light effect in the destination application.

## Print and verify

Read the [Basic print notes](Basic/Print/Print-notes.md), [Mini print notes](Mini/Print/Print-notes.md) or [Full print notes](Full/Print/Print-notes.md) before slicing. Basic includes its support and round base in the 100 mm height. Mini stands in its neutral pose on two level feet. Full waves on its wider soles. The colored 3MF files use surface assignments. Check how the slicer imports them. The raised facial shapes also guide painting.

The socket kit is a fixed display pose with four keyed connections. The exterior curves meet directly. Internal clearance is 0.25 mm per side and 0.55 mm at the peg tip. Print the two gauges first. Material choice, support scars and shrinkage can affect fit and stability. These digital prototypes still need a physical test.

The [verification record](Guide/Checks.md) describes the checks and limits. [character.json](character.json) lists the reusable assets and controls. [Source](Source/README.md) contains the optional rebuilding tools. [Checksums.sha256](Checksums.sha256) covers the asset files in this distribution.

## Publish the viewer

The [GitHub Pages workflow](https://github.com/kaojai-ai/nkj-studio/blob/main/.github/workflows/pages.yml) publishes the self-contained Studio HTML. After changing the source, models, type or recordings, [rebuild the viewer](Studio/README.md#rebuild-the-single-html-file) and commit the updated **Studio/index.html**. A push to main that changes this file or the workflow triggers a Pages deployment. The final step fetches the public URL and compares it byte for byte with the staged build.
