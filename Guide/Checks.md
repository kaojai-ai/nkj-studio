# Asset checks

## N'KaoJai

| Check | Basic | Mini | Full |
| --- | ---: | ---: | ---: |
| Skinned meshes | 8 | 16 | 16 |
| Bones | 6 | 18 | 20 |
| Face controls | 17 | 17 | 17 |
| Actions | 19 | 28 | 29 |
| Animation samples including closing keys | 1,517 | 2,030 | 2,103 |
| Standard GLB triangles | 20,856 | 35,092 | 50,260 |
| Lite GLB triangles | 10,716 | 17,904 | 23,138 |
| 100 mm print triangles | 22,248 | 21,740 | 34,852 |
| Static balance margin at uniform density | 22.95 mm | 8.78 mm | 12.90 mm |

The [asset index](../character.json) includes each companion’s triangle counts, accessories, opening action and first Studio frame. The propeller adds one bone on N'KaoPan. N’KaoPan retains 19 face controls. The smile and tongue share the three speech controls.

## Shape and motion

- **Head match.** Mini and Full use the same shell, panel, eyes, mouth, antenna and head accessories for each character. The entire head sits 0.423 scene units lower on Mini. After alignment, 91,318 surface and facial control points across the four pairs agree within 0.000003 scene units. The test compares the shared surfaces after removing duplicate UV seams. N’KaoPro’s shorter tie accommodates the smaller clearance under the shell. Compare the [aligned front views](Forms.png).
- **Contact.** N’KaoJai and N’KaoPan Mini passed limb, ground and speech tail checks across all 2,030 animation samples each. The rose-gold and navy costumes were sampled through the movement set, with checks for the daisy, glasses, tie and face controls. The integrated thumbs and the front point on Full have separate clearance checks. Behind the speech tail, the two lower corners of the shell sit at the same height on both standing forms.
- **Signals.** The native antenna checks sample mounting position, ball shape, length and angle. The post stays upright in Bounce. Think and LookAround permit up to 0.55° and 0.65° of independent movement. The seven native signal cycles were checked against the lighting curves.
- **Exchange.** Blender 4.3.2 reopened the native scenes and imported the FBX and both GLB variants. Checks cover action lengths, loop closure, face weights, rig hierarchy and UVs. The standard GLBs retain UVs for texture work. Lite omits them. The standard and Lite GLBs passed Khronos validation. OpenUSD compliance and the ARKit compatibility checks passed for the three USDC and USDZ pairs.

## Studio and dialogue

- The Studio tests check all 12 models, six directed transformations per character, interrupted transitions and tip tracking. The signal tests cover the four speeds, editable rhythms, sharp on/off patterns, the two Detected beats, Rainbow and loop boundaries.
- Chromium exercised the colored title selector, keyboard navigation, mobile layout, reduced motion, automatic gestures, dialogue, local recording import, signal export and animated and frozen GLBs. The production HTML also ran with networking disabled after a local HTTP load. The GitHub Pages workflow compares the public HTTPS response byte for byte with that build.
- The original Thai recordings were remuxed to remove device metadata. Encoded audio and decoded PCM matched the supplied files. Rebuilding the three edits reproduced the WAVs, MP3s, captions and timing data. The three Thai Blender scenes each contain the same 218-frame performance with packed audio. The separate English demo is synthesized.
- The decoded audio in the 24 individual speaking clips and the combined [Thai film](../Thai.mp4) matched the corresponding WAVs at the same start time. The lowest waveform correlation was 0.9988. A VP9 alpha check covered all 2,102 frames across the 23 transparent clips. At a 14% opacity threshold, the closest silhouette stayed 34 pixels from a frame edge at 768 × 768.
- For N’KaoJai, N’KaoOk and N’KaoPro, **SpeakSoft** is the only speech control. The four recorded takes have five, two, six and eleven smooth lifts for Thai hello, Thai tagline, Thai help and English intro respectively. The tests cover the timing curves, circle eyes, natural pauses and single-stroke controls. N’KaoPan retains the original recorded speech weights.
- Across all 1,302 frames of the twelve N’KaoJai dialogue MP4s, the smile stayed connected and its center stayed below both ends. Measured relative to the line between the eyes, the width held between 63% and 66% of the distance between their centers.

## Fabrication and limits

The one-piece STLs and 3MFs each describe one watertight solid. The 3MFs passed strict lib3mf checks with per-face color assignments. The separate [socket kit](../Full/Print/Socket-kit/README.md) uses five parts and includes two fit gauges. Its digital clearance is 0.25 mm per side with 0.55 mm of space at each peg tip.

The balance figures assume uniform density. Hollowing, resin, infill and added weights change the result. Check the print, fit, finish and strength physically before making a production run. The product has no child-safety certification. Device playback, including iPhone AR, still needs testing on the intended hardware.

The animation rig uses forward kinematics and weighted joints. Custom poses can cause foot sliding and intersections. Recheck the ground, tail and sockets after editing the body motion. The [rebuild notes](../Source/README.md) describe how to repeat the software checks.
