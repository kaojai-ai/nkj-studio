# Directing N’KaoJai

Pick one form per shot. For a generator with a separate identity input, use the text-free [Basic](../Basic/Turnaround.png), [Mini](../Mini/Turnaround.png) or [Full](../Full/Turnaround.png) sheet. If there is only one image slot, use a single still matched to the intended first frame. Feeding a four-view sheet as the first frame can produce four characters.

The PNGs in each Views folder show neutral geometry. Full/Details also includes four angles in the same planted Wave pose. Use a matching MP4 for motion timing if the tool accepts one. All clips run at 24 fps. The four dialogue takes include audio. The remaining motion references are silent.

| Shot | First frame | Movement reference |
| --- | --- | --- |
| Floating welcome | [Basic three-quarter](../Basic/Views/ThreeQuarter.png) | [Bounce](../Basic/Movies/Bounce.mp4) |
| Floating dance | [Basic hero](../Basic/Basic.png) | [Dance](../Basic/Movies/Dance.mp4) |
| Mini greeting | [Mini wave](../Mini/Mini.png) | [Wave](../Mini/Movies/Wave.mp4) |
| Mini movement | [Mini front](../Mini/Views/Front.png) | [Dance](../Mini/Movies/Dance.mp4) |
| Change form | [Full wave](../Full/Full.png) | [Full, Mini and Basic](Form-change.mp4) |
| Full bounce | [Full front](../Full/Views/Front.png) | [Bounce](../Full/Movies/Bounce.mp4) |
| Full greeting | [Wave front](../Full/Details/Wave-front.png) | [Wave](../Full/Movies/Wave.mp4) |
| Spoken intro | [Wave front](../Full/Details/Wave-front.png) | [Thai hello](../Full/Movies/IntroThai.mp4) |
| Short tagline | [Basic front](../Basic/Views/Front.png) | [Thai tagline](../Basic/Movies/TaglineThai.mp4) |
| Offer help | [Full explain](../Full/Poses/Explain.png) | [Thai help](../Full/Movies/HelpThai.mp4) |
| Full Thai greeting | [Full neutral](../Full/Views/Front.png) | [Wai pose](../Full/Poses/Wai.png) and the Wai action in Studio |
| Determined run | [Full profile](../Full/Views/Left.png) | [Run pose](../Full/Poses/Run.png) and the Run action in Studio |
| Processing | [Full thinking](../Full/Poses/Think.png) | [Full light cues](../Full/Movies/Signals.mp4), seconds 4 through 8 |
| Detection | [Mini greeting](../Mini/Mini.png) | [Two yellow flashes, one second apart](Detected.mp4) |
| Rainbow | [Full wave](../Full/Full.png) | [Stationary Full with a single color loop](Rainbow.mp4) |
| Product orbit | [Full hero](../Full/Full.png) | [Plush orbit](../Full/Movies/Turntable.mp4) or [matte orbit](Studio-orbit.mp4) |

## Shared identity prompt

One N’KaoJai character. A softly padded teal chat bubble forms the whole body. Keep the broad rounded corners and gently curved white face. The white point at the lower left of the front face sits inside a continuous teal border. The rear is a smooth rounded rectangle. Two equal teal circle eyes and one shallow teal smile stay still. Center a short upright stem and one round ball above the shell. The antenna moves as one with the face. Keep the stem length and ball shape constant through every squash and stretch. Give the surface a fine matte plush finish. Show intent through a clear shift of weight, a brief hold and a small spring back.

## Basic welcome

One continuous three-quarter shot. The slim limbless character hovers above a soft shadow. It compresses briefly and lifts in a single buoyant motion. It rises straight up, then settles back to its original height. Keep the post and ball upright from takeoff to landing. They move with the face and stop at the same instant. Keep the entire silhouette in frame. Use a clean pale background and broad soft light.

## Mini wave

Match the [front views](Forms.png) at the same face scale. Preserve the Full shell, facial marks, white panel, front point and antenna. Shorten only the limbs. Place two round feet close together under the shell. Keep the arms smooth with rounded ends. Lift the character’s right hand in a small arc. Leave a fine contact line where each limb enters the shell. Keep the point in front of the right leg.

For another character, match one [costume](Family.png) and select that character by clicking the Studio title. Use N’KaoOk’s bow for a welcome, N’KaoPan’s celebration for a surprise or N’KaoPro’s point for a detail. Carry the prop, colors and mouth through the whole shot. Only N’KaoPan uses an open mouth. Its spinning propeller lights at the hub.

The [four Mini gestures](Mini-gestures.mp4) share a three-second beat for comparison. For a final shot, use the native 24 fps actions. Wave runs for 64 frames, Bow for 60, Celebrate for 72 and Point for 60. The [asset index](../character.json) gives the zero-based starting frame for each Studio preview.

## Full wave

One continuous front shot. The thicker character stands on two straight, slightly splayed legs with unlayered flat soles. Each upper leg is nearly cylindrical and curves smoothly into a broad round toe. Keep both soles planted and the front speech point clear of the right leg. The four limbs meet the shell with fine flush seams. The outer edge of each arm flows into the mitten with one small inward thumb. Hold the right hand up on the viewer’s left. Wave in a small arc, keeping clear of the face. The other hand hangs naturally. Let the body rebound softly and return to its opening pose.

## Speaking

Use the [Thai cut](../Thai.mp4) to hear the three lines in order. For a clean, uncaptioned shot, choose IntroThai, TaglineThai or HelpThai in the selected form’s Movies folder. Match it to Intro-TH, Intro-TH2 or Intro-TH3 in [Voice](../Voice/). IntroEnglish is a separate English take. The face keeps both eyes solid and round. Hold the corners of the smile still and let the center rise a little, then settle slowly. Keep the same width, rounded tips and stroke thickness. Let the smile rest across longer pauses. One gentle rise every 15–20 frames is enough during a phrase. Leave out teeth, lips and a mouth cavity.

In an editor, start the matching WAV on frame 1 at 24 fps. The [Basic](../Basic/Movies/Thai.blend), [Mini](../Mini/Movies/Thai.blend) and [Full](../Full/Movies/Thai.blend) Blender timelines already have the three Thai takes packed and aligned. The transparent WebMs carry the same performances. For new lines, choose **Motion → Talk → Add voice** in [NKJ Studio](https://kaojai-ai.github.io/nkj-studio/).

## Rare reactions

Use [these four expressions](Expressions.png) only for an extreme beat. The columns show Sorry, Euphoria, Angry and Frightened. Sorry includes one tear and Full brings the palms together. Return to the circle eyes and small smile as the body settles. The [reaction reel](Expressions.mp4) shows the entrance and recovery. Keep the everyday face for all other poses.

## Detect, think and finish

Start in teal. Light only the antenna ball warm yellow. In the native Blender cue, a single quick glow signals detection. A slow four-second breath signals thought. Use two pairs of pulses for processing. Hold the light briefly and fade back to teal on completion. For a quiet alternative, hold the light steady. Keep the stem teal in every shot.

The [native signal reel](Signals.mp4) shows three four-second segments. Basic demonstrates Detected, Thinking and Complete. Mini demonstrates Thinking, Complete and Detected. Full demonstrates Attention, Processing and Steady. The Blender and USD files have all six cues on all three forms.

In [NKJ Studio](https://kaojai-ai.github.io/nkj-studio/), **Signal** also offers editable rhythms. At the default 2×, **Detected** flashes at zero and one second, then repeats at two seconds. Try **Processing** for short, long, short, long. Switch to **Complete** for two short taps and a long finish. Choose **Pulse** to ease the brightness or **On / off** to cut sharply. **Rainbow** cycles the tip, halo and reflected light through the spectrum. Select **Loop light only** to hold the pose and export one silent cycle. At 24 fps that gives 192 frames at 0.5×, 96 at 1×, 64 at 1.5× or 48 at 2×. Join copies directly without repeating the first frame at the end.

## Preserve continuity

Check the first frame, the widest gesture and the return. Look for a mirrored tail, extra fingers, drifting eyes, an invented torso or a sliding foot. Use the Blender masters or [Character Studio](../Studio/index.html) when the frame must match the character exactly. Studio exports transparent PNG sequences. Each form also includes shadow-free WebM loops in Movies/Transparent for browsers that support VP9 alpha. Test transparency against the actual page color.
