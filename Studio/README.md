# N'KaoJai

Visit [NKJ Studio](https://kaojai-ai.github.io/nkj-studio/) or open the downloaded `index.html` in a current desktop browser with WebGL 2. This single file includes all four characters in Basic, Mini and Full, four spoken takes, scripts and fonts. It needs no account, uploads or internet connection.

When a managed browser blocks local HTML, serve the **Studio folder** on a loopback address with `python -m http.server 44781 --bind 127.0.0.1` and open [the local viewer](http://127.0.0.1:44781/). Stop the server with Ctrl+C.

## Choose a character

Click the **colored name** at the top left. You can also focus it, press Enter, use the arrow keys and press Enter again. Escape closes the menu. The name, portrait and form thumbnails follow your choice.

| Character | Look | Opening gestures for Basic, Mini and Full |
| --- | --- | --- |
| **N'KaoJai** | Teal, round eyes, single-stroke smile | Dance, Wave, Wave |
| **N'KaoOk** | Rose gold, white daisy | Nod, Bow, Wai |
| **N'KaoPan** | Orange, spinning propeller beanie, open smile | Celebrate, Celebrate, Dance |
| **N'KaoPro** | Navy, black glasses, teal tie | Think, Point, Present |

## Pose the character

1. Pick a form at the lower left of the 3D view. **Basic** floats without limbs. **Mini** shares Full’s entire head, face and antenna with compact arms and feet. **Full** has articulated mittens and broad toes. A short 3D transformation connects each pair. A device set to reduce motion switches immediately.
2. In **Motion**, choose a clip, then pause it or drag the timeline to hold a pose. Set **Rest pose** for the unanimated model. The repeat button changes preview playback. If you choose an action, Studio keeps it across compatible forms and characters. Otherwise it opens on a recognizable frame of the gesture listed above, including when playback is paused. Only Full has the reach for a wai.
3. Everyday clips keep the round eyes and simple smile. **Motion → Emotion** plays **Sorry**, **Euphoria**, **Angry** or **Frightened** with full body movement. For a held face, choose one in **Face** and adjust **Intensity**. **Calm** or **Reset** restores the standard face. **Follow action** or a new action restores the animated expression.
4. In **Look**, start with the original matte materials. Try **Plush**, **Vinyl** or **Flat**, change the lighting, choose a background or turn on the orthographic camera.
5. Drag to orbit, use the wheel or pinch to zoom, and right-drag to pan. Pick a camera view in the upper left. **R** returns to the studio angle, **F** expands the viewport and **Space** toggles playback when no input has focus.

**Open GLB** previews another self-contained, uncompressed model up to 100 MB. External resources and specialized mesh decoders are unsupported. Return to a built-in character by clicking the title or a form. Closing the tab clears local adjustments.

## Play or supply dialogue

- The top of **Motion** offers **Thai hello**, **Thai tagline**, **Thai help** and **English intro**. Select a take to hear its recording. Each has a matching mouth animation in the GLB. The text panel highlights the current sentence. Use **Talk** to show just the spoken takes and dialogue actions.
- **Speak** and **Explain** on Mini and Full work silently without a recording. Go to the bottom of **Motion → Talk** and choose **Add voice** to open a WAV, MP3 or other browser-supported audio file under 100 MB. Studio starts **Speak**, or keeps **Explain** when already selected. The timeline follows the recording, repeating the body motion as needed.
- **Replace** changes the local take. The × button clears it and restores the silent actions. The four recorded takes keep their own audio. Closing this page clears your local recording. Studio never requests microphone access.
- Set playback speed to **1×** for the original voice. Other speeds change its pitch as well. A clean, single-speaker take gives the best results. For the single-stroke smile, Studio groups nearby sounds into phrases, ignores brief spikes and eases the smile back to rest during pauses. The recording and body motion keep their original timing.

The four takes are shared N'KaoJai demos. Import a new line for a different speaker. Only N'KaoPan has an open smile, with the tongue and mouth moving together. N’KaoJai, N’KaoOk and N’KaoPro use a single curve called **SpeakSoft**. The middle of the smile lifts gently about once every two thirds of a second. Both ends stay in place. The eyes stay round. Choosing a held face while speaking returns the character to the rest pose and stops the voice.


## Antenna light

Select **Signal** on any character or form. The ball changes material while its stem keeps the original color. On N'KaoPan the propeller hub lights up. A matching halo and local light follow the tip.

| Studio loop | Starting rhythm | Use |
| --- | --- | --- |
| Off | Original color | Resting appearance |
| On | Constant yellow | A sustained light or a still |
| Detected | ·　· | Two taps, at the start and halfway through |
| Thinking | — | One breath |
| Processing | · — · — | Alternating short and long beats |
| Complete | · · — | Two taps and a held finish |
| Attention | — · · | A long call and two quick taps |
| Rainbow | Continuous spectrum | A smooth color cycle |

The default **2×** speed gives a two-second loop, with **Detected** flashing once per second. Select 0.5×, 1× or 1.5× for a slower loop. Light speed leaves the body and recording alone. Choose **Pulse** for a soft rise and fall or **On / off** for sharp transitions. In **Rhythm**, tap a dot or bar to change its length. Use **+ Short**, **+ Long** or backspace to make a sequence of one to five beats. **Reset** restores the selected pattern. These cues use the timing of dots and dashes for expression. They do not spell words. The edits last until the page closes.

Enable **Loop light only** to hold the current pose, stop speech and preview just the antenna. Choosing a moving light while the body is paused starts this mode. Video and Frames then export one silent light loop. Press Play to bring back the gesture. Pause or scrub to hold a particular color. Set **Halo opacity** to zero to remove the soft outline.

For a silent animated body, the normal timeline fits whole cycles of both motion and light. A three-second gesture and a four-second light repeat together after twelve seconds. With dialogue, the recording sets the duration. The light can finish mid-cycle. Off and On preserve the original action length.

## Export

| Choice | What you get |
| --- | --- |
| PNG | Current frame and camera, with an optional transparent background and optional ground shadow. |
| Video | One pass at the selected speed, including active dialogue. Studio uses H.264 MP4 with AAC or WebM with Opus when sound is present. A clear background becomes the studio backdrop. |
| Frames | A ZIP of sequential PNG images with optional transparency, plus a synchronized 48 kHz mono dialogue.wav for spoken clips. Use Frames if the browser lacks a compatible video or audio encoder. |
| GLB | The original model with its skeleton, shape keys and all animation clips. Play the separate voice files alongside the introductory clips. Custom audio and local mouth curves remain in Studio. |
| GLB with **Freeze current pose** | Visible meshes of a built-in form in its current pose and expression. The tear is included only when active. It preserves the source coordinate system, tip color and emission. Plush uses rough material. Halo sprites and scene lights stay in rendered outputs. |

Video and Frames start at the beginning of the clip and omit its duplicate last frame. At 1×, use 24 fps to match the source. Enable **360° turntable** for a full camera orbit. Select **Hold current pose** for a silent orbit that freezes the body, face and light. A rest pose turns over four seconds at 1×. Use smaller frame dimensions or a lower frame rate on memory-limited devices. PNG sequences have a 600 MB in-memory limit. Captions are displayed in Studio only. Use the supplied .srt files for subtitles in an editor.

Studio exports the selected character and form. The [transformation](../Guide/Form-change.mp4) is a Studio effect between separate rigs. Exports use the destination rig. The animated GLB keeps its original rig and default opening pose. Each companion also has a native Blender file under [Cast](../Cast).

Use N'KaoJai’s **Print** files for fabrication. Frozen GLBs retain separate, overlapping parts. They need further preparation for printing.

## Drive speech in Three.js

Copy `source/speech.js` into a web project. It accepts a decoded Web Audio `AudioBuffer` and a bundled character scene loaded by `GLTFLoader`. Sample the curve after each animation update, using the current offset in the recording. The driver only changes the mouth. It detects the mouth type from its morph targets. It returns `null` for a mesh with neither supported setup.

```js
import { analyzeSpeech, createSpeechDriver } from "./speech.js";

const mouth = createSpeechDriver(gltf.scene);
const track = analyzeSpeech(audioBuffer);

function updateSpeech(delta, seconds) {
  mixer.update(delta);
  mouth?.apply(track, seconds);
}
```

Call `mouth?.clear()` at the end of a local take. To use one recording with another character, reuse the analyzed track and create a driver for the new model.

| Character | Local recording | Recorded cue file |
| --- | --- | --- |
| N'KaoJai, N'KaoOk, N'KaoPro | `track.softAt(seconds)` returns one value for `SpeakSoft` | `controls` and `weights` |
| N'KaoPan | `track.at(seconds)` returns `SpeakWide`, `SpeakSmall` and `SpeakDeep` for both the smile and tongue | `kaoPan.controls` and `kaoPan.weights` |

If upgrading a previous project, replace the GLB and copy the matching `speech.js`. The earlier three-target rigs still use their original articulation. For the recorded takes, start the GLB animation and matching audio together. Those clips already contain their own mouth curves. The **Voice** folder contains the recordings, caption files and matching JSON timings. Studio reads each clip’s duration from the JSON frame count and frame rate, falling back to the GLB when the timing file is absent.

| Studio action | GLB clip | Audio |
| --- | --- | --- |
| Thai hello | IntroThai | Intro-TH.mp3 |
| Thai tagline | TaglineThai | Intro-TH2.mp3 |
| Thai help | HelpThai | Intro-TH3.mp3 |
| English intro | IntroEnglish | Intro-EN.mp3 |


## Use the signal in Three.js

Copy `source/antenna.js` into a project that resolves the `three` package. This ES module uses Three.js alone. The viewer uses version 0.180.0. Create one controller per loaded character.

```js
import { createAntennaSignal } from "./antenna.js";

const lamp = createAntennaSignal(gltf.scene);
let state = "off";
let elapsed = 0;

function setState(next) {
  state = next;
  elapsed = 0;
}

// Call from the existing frame loop, with time in seconds.
function updateCharacter(delta) {
  mixer.update(delta);
  elapsed += delta;
  lamp?.update(state, elapsed, {style:"pulse"});
}

// Call lamp?.dispose() when removing the character.
```

Adjust the halo with `lamp?.setHalo(0.7, 3.12)`. The first value is opacity from 0 to 1. The second is the sprite diameter relative to the ball diameter. Pass `{haloOpacity: 0.93, haloScale: 3.12, spillStrength: 2.15}` as the optional second argument to `createAntennaSignal` to tune all three effects.

Use lowercase state IDs such as `setState("thinking")` or `setState("rainbow")`. Studio’s On uses the ID `steady`. The third argument selects the editable Studio rhythms. To match the default Detected cue, use `lamp?.update("detected", elapsed * 2, {style:"pulse"})`. For a crisp completion code, call `lamp?.update("complete", elapsed * 2, {style:"flat", pattern:"..-"})`. Omit the third argument to use the original Blender and USD curves. For a one-time event, change back to `off` after its first cycle. The module also exports `signalLevel(state, seconds)` for sampling a 0–1 value. `createAntennaSignal` returns a null controller for models without N’KaoJai’s antenna tip.

## Rebuild the single HTML file

The finished viewer requires no tooling. To update its embedded models, install Node.js 20 or newer, enter the `source` folder and run these commands.

```sh
npm ci
node build.cjs
```

With Node.js 22 or newer, run `node check-speech.mjs` to check speech timing, silence, seeking and the two mouth types. Run `node check-signals.mjs` in the same folder to check pulse timing, hard on/off transitions, the Rainbow color cycle, tip isolation and loop boundaries for all twelve models. Run `node check-forms.mjs` for the Mini and Full head match, character props, action counts, six transitions per character, interrupted changes and signal attachment.

Keep the bundled Outfit font and license in `../../Materials/Outfit.ttf` and `../../Materials/Outfit-OFL.txt`. The builder reads one GLB per form under `../../Basic`, `../../Mini` and `../../Full`, and three per companion under `../../Cast/{KaoOk,KaoPan,KaoPro}`. It embeds the four title portraits from `portraits/` and writes `../index.html`. Shared binary ranges are stored once and restored byte for byte when you select a model. The builder reads the four MP3s listed above from `../../Voice/` and their matching JSON sentence timings. Missing recordings leave their clips silent. To override the paths, use `node build.cjs Basic.glb Full.glb viewer.html Intro-TH.mp3 Intro-EN.mp3`. Keep Intro-TH2.mp3 and Intro-TH3.mp3 next to Intro-TH.mp3. All source models use +Y up and face +Z. The renderer normalizes display size only. Dependency licenses are embedded at the end of the HTML source.
