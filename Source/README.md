# Rebuild the character

For a new pose, open the Blender masters or [Character Studio](../Studio/README.md). The optional tools here are for regenerating the assets. Work on a copy of the complete package. The scripts replace outputs of the same name and do not incorporate edits from a modified Blender scene.

## Speech sources

Skip these two steps to reuse the supplied WAV, MP3, timing and subtitle files unchanged. For a new take, adapt the source sample rate and channel mix, trim points, gain and cue marks to the new recording. The untrimmed Thai audio in **Voice/Originals** keeps the original encoded samples with device metadata removed. Use Python 3.12 with NumPy and FFmpeg with the libmp3lame encoder. Keep **Intro-EN.wav** for the optional English track.

```sh
python Source/prepare_thai.py
python Source/voice.py
```

Each mono 48 kHz recording uses 2,000 samples per frame. The Thai cuts retain the pauses within each sentence. For the three single-stroke characters, edit the zero-based frame and lift pairs in `SOFT_KEYS` in **voice.py**. The Smile bone has one speech control, `SpeakSoft`. A few horizontal Bézier handles in Blender give the same easing as the sampled weights in the GLB, FBX and USD. For N’KaoPan, the accented beats and recording level drive three mouth and tongue shapes. Each cue JSON keeps those weights under `kaoPan`. Run **voice.py** and rebuild the affected masters and companion files after a timing change. To change the lines in the title cut, also edit the Thai line breaks and highlighting in **dialogue.py**.

## Masters

Run the commands in Bash from the package root. The build used Blender 4.3.2 with Cycles and its bundled glTF and FBX exporters. Use a fresh background process for each form. The generator resets its scene to factory defaults in that process.

```sh
for form in Basic Mini Full; do
  FORM="$form" BUILD=ALL blender -b --factory-startup --python-exit-code 1 -P Source/model.py
done
python Source/cast.py
blender -b --factory-startup --python-exit-code 1 -P Source/materials.py
```

- **model.py** defines the shell, convex panel, face shapes and camera. The function limbs builds each one-piece arm with an integrated thumb, each continuous shank and boot, and their flush contact surfaces. The TOY branch raises the face relief for fabrication. The leg and foot are a continuous surface. The bottom is flat and has no extra sole layer.
- **mini.py** adds the short, smooth arms and feet. The Mini head is Full’s mesh translated down 0.423 scene units. The shared panel, speech tail, facial keys, antenna and head accessories keep the same local proportions. For printing only, the hidden leg socket caps extend 0.014 scene units deeper into the shell.
- **cast.py** builds all nine companion Blender and GLB pairs. Restrict a build with `python Source/cast.py --characters KaoPan --forms Mini`. **cast_care.py** fits the daisy, glasses and tie. **cast_pan.py** replaces the single stroke with a two-part open smile and adds a beanie with a spinning propeller. Keep the hub on the signal material.
- **rig.py** sets up the armature and weights. **pile.py** builds the render-only fibers. **motion.py** defines the body actions. **expression.py** sets up facial drivers, speech and the four optional reactions. **beacon.py** controls the ball, material drivers and transparent compositor. **publish.py** exports and saves the masters. **opening.py** bakes the facial weights into every GLB action and sets the opening actions without changing the bind matrices. Studio chooses the start frames in **Studio/source/cast.js**. For Mini the gestures are Wave, Bow, Celebrate and Point in character menu order.
- For Lite models run `npm ci` and then `node lite.mjs` inside Source/lite using Node.js 20 or later. Rebuild the embedded [Studio](../Studio/README.md#rebuild-the-single-html-file) separately after changing any standard GLB. With Node.js 22 or newer, run `node check-signals.mjs` and `node check-forms.mjs` in Studio/source to check all 12 rigs, including the Mini and Full head match.

## Pack the Thai scenes

The regular masters contain the animation curves for each take. Rebuild the three standalone film scenes after the masters and audio are in place. Each film uses three NLA strips and three packed sound strips, with a camera, shadow catcher and 1080 × 1080 H.264/AAC export settings.

```sh
for form in Basic Mini Full; do
  blender -b "$form/$form.blend" --python-exit-code 1 -P Source/dialogue_scene.py
done
blender -b --factory-startup --python-exit-code 1 -P Source/check_dialogue.py
```

The check opens isolated copies, compares the packed audio with the WAV files and tests alignment, pose and camera framing across the 218 frames.

## Import and pose checks

```sh
blender -b --factory-startup --python-exit-code 1 -P Source/verify.py
blender -b --factory-startup --python-exit-code 1 -P Source/check_face.py
blender -b --factory-startup --python-exit-code 1 -P Source/check_signals.py
blender -b --factory-startup --python-exit-code 1 -P Source/check_antenna.py
blender -b Full/Full.blend --python-exit-code 1 -P Source/check_clearance.py
blender -b Full/Full.blend --python-exit-code 1 -P Source/check_pose.py
```

The import and face checks compare each master with the FBX and both GLBs, including the 17 facial controls on N’KaoJai. Signal checks cover all seven states. The antenna check tests geometry contact, mounting position, length, tilt and ball scale on every key. The post inherits shell rotation. Its scale cancels the squash in the body. Keep the post and tip aligned during the bounce. Only Think and LookAround add a small tilt. The last two check the front lip against the leg throughout all Full clips, then the waving mitten and stationary soles in Wave and Hello. Their geometry selections are specific to this asset.

## USD and AR

Use Python 3.12 with NumPy and usd-core 25.11 to run `python Source/usd_export.py`. Run `python Source/check_usd.py` in a separate environment with NumPy and usd-core 26.5 for the USD and ARKit checks. The exporter reads the regular GLBs and expects this character’s single skin, sampled action channels and material names. Basic opens in Dance. Mini and Full open in Wave. USDC includes a Rest pose, every motion variant and seven light states. USDZ contains one motion at a nominal 30 cm scale.

## Renders and reference clips

Set RAW to a fresh scratch directory. Cycles skips existing frame paths unless REDO=1. The still jobs use subdivision and short fibers. The video jobs use the smooth mesh with the studio fabric shader. The lit still uses Blender’s transparent compositor. The video cue halo is composited separately using the animated tip’s recorded camera projection.

```sh
export RAW="$(mktemp -d)"
for job in hero lit plates details poses movies signals voice reactions; do
  for form in Basic Mini Full; do
    JOB="$job" blender -b "$form/$form.blend" --python-exit-code 1 -P Source/render.py
  done
done
for actor in KaoOk KaoPan KaoPro; do
  for form in Basic Mini Full; do
    JOB=family blender -b "Cast/$actor/$form.blend" --python-exit-code 1 -P Source/render.py
  done
done
```

For post-production use Python 3.12 on Linux x86-64 with Pillow built with RAQM, NumPy, SciPy, oidn 0.2.1, fonttools, brotli and ReportLab. FFmpeg needs libx264, AAC, libmp3lame, libvpx-vp9 and libopus. The title uses the bundled Outfit font. Thai type uses Noto Sans Thai Regular and Bold in the Debian fonts-noto-core package. Run `npm ci` in Studio/source to obtain the Manrope font. The guide also uses DejaVu Sans Mono in its standard Debian location. It reads the Studio screenshots and print illustrations from the included files. Refresh those references if their inputs change.

```sh
export DEMO_FONTS="$RAW/fonts"
python Source/fonts.py "$DEMO_FONTS"
REDO=1 python Source/finish.py "$RAW"
python Source/sheets.py
python Source/movies.py "$RAW"
python Source/dialogue.py "$RAW"
python Source/transparent.py "$RAW"
python Source/signals.py "$RAW"
python Source/guide.py "$DEMO_FONTS"
python Source/texture.py
```

The movies and dialogue steps create the post folder used by the transparent encodes. The dialogue jobs can also be run individually with `python Source/dialogue.py "$RAW" title`, `clips` or `reactions`. The title job creates the subtitled Thai demo, combined WAV, MP3 and SRT. The clips job creates one MP4 per take per form. The reactions job shows all three forms side by side. Use `python Source/movies.py "$RAW" clips` to omit the combined reel and `python Source/movies.py "$RAW" demo` to refresh just that reel. Start a new scratch folder when changing poses or shaders so cached denoised frames cannot be reused. The WebM check decodes each alpha plane using libvpx. Speech clips additionally carry Opus audio. To rebuild one clip, for example, run `FORMS=Full CLIPS=IntroThai python Source/transparent.py "$RAW"`.

Export these four silent videos from [Studio](../Studio/index.html) at 1024 × 1024 and 24 fps.

- For the orbit, hold frame 1 of Wave and select a 360° turntable.
- For the assembly, use Open GLB with the kit’s Assembly.glb and choose the front view.
- For [Detected](../Guide/Detected.mp4), switch to Mini, hold its Wave greeting and choose **Signal → Detected**. Leave the two short pulses at 2× with **Loop light only** enabled.
- For Rainbow, pause Full at the start of Wave and pick **Signal → Rainbow**. Enable **Loop light only**, leave the light at the default 2× and export one two-second video.

The [form change](../Guide/Form-change.mp4) shows the Studio transition. Switch from Full to Mini to Basic and back to Full, allowing two seconds per form. The standard model export saves the destination rig.

To make a [Mini gesture comparison](../Guide/Mini-gestures.mp4), sample the four Mini actions in a 2 × 2 layout. Begin Wave at frame 4, Bow at 19, Celebrate at 4 and Point at 22, counting from zero. Wrap each action at its original length and retime one complete cycle to 72 frames at 24 fps. This timing applies only to the comparison film.

## Print and vector outputs

Follow the [print dependency notes](../Full/Print/source/README.md). Use the shared archive in Full for Basic and Full. Mini has its own parts archive. To regenerate the inputs from the source, do the following in a copy of the package.

```sh
parts="$(mktemp -d)"
FORM=Basic PARTS="$parts" RIG=0 blender -b --factory-startup --python-exit-code 1 -P Source/model.py
FORM=Mini PARTS="$parts" RIG=0 blender -b --factory-startup --python-exit-code 1 -P Source/model.py
FORM=Full PARTS="$parts" POSED=1 QUICK=1 blender -b --factory-startup --python-exit-code 1 -P Source/model.py
python Full/Print/source/print_models.py --parts "$parts" --out .
python Full/Print/source/print_models.py --parts "$parts" --out . --form Mini
blender -b --factory-startup --python-exit-code 1 -P Full/Print/source/check_intersections.py
blender -b --factory-startup --python-exit-code 1 -P Full/Print/source/check_intersections.py -- Mini
python Source/projections.py
```

Basic and Mini use their neutral poses. Full uses frame 1 of Wave. The print stage fuses the components and levels the feet or adds the Basic plinth. The SVG references project the pre-union shapes and trace the rear cushion separately. They are editable appearance references. Use the mesh files for physical dimensions.

For the optional five-piece display model, follow the [kit rebuild instructions](../Full/Print/Socket-kit/README.md#rebuild). The attachment coordinates and insertion tests are specific to the supplied pose and scale.
