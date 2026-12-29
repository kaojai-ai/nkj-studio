# N'KaoJai

[Open NKJ Studio](https://kaojai-ai.github.io/nkj-studio/) · [Studio controls and export](Studio/README.md)

Click the colored **N'KaoJai** title to choose **N'KaoOk**, **N'KaoPan** or **N'KaoPro**. All four have three forms. Use the lower-left switch to [transform](Guide/Form-change.mp4) between **Basic**, **Mini** and **Full**.

Mini keeps Full’s face, antenna and shell at the same scale. Its feet are closer together and its arms are shorter. In Mini, N’KaoJai waves, N’KaoOk bows, N’KaoPan celebrates and N’KaoPro points.

![Three front views with the same face proportions](Guide/Forms.png)

![Studio character menu](Guide/Studio-Cast.png)

The [Cast](Cast) folders contain each companion’s animated GLBs and editable Blender files. Open **Motion → Talk** to play any of the three Thai recordings or add a local voice at the bottom. Select **Signal** to mix short and long light pulses, adjust their speed or try Rainbow. The viewer also runs offline by opening [Studio/index.html](Studio/index.html) in a browser with WebGL 2.

| Form | Web model | Lighter model | Blender master | Actions |
|---|---|---|---|---|
| Basic | [GLB](Basic/Basic.glb) | [Lite](Basic/Basic-Lite.glb) | [BLEND](Basic/Basic.blend) | [19 clips](Basic/actions.json) |
| Mini | [GLB](Mini/Mini.glb) | [Lite](Mini/Mini-Lite.glb) | [BLEND](Mini/Mini.blend) | [28 clips](Mini/actions.json) |
| Full | [GLB](Full/Full.glb) | [Lite](Full/Full-Lite.glb) | [BLEND](Full/Full.blend) | [29 clips](Full/actions.json) |

Only N'KaoPan has an open mouth. The other three use one continuous stroke for speech. Studio pairs it with each recording. For a film, start the matching [WAV](Voice/) on the first frame at 24 fps.

[Thai introduction](Thai.mp4) · [Character guide](Guide/Character-guide.pdf) · [Full Thai scene](Full/Movies/Thai.blend) · [Mini Thai scene](Mini/Movies/Thai.blend) · [Basic Thai scene](Basic/Movies/Thai.blend) · [Basic print](Basic/Print/) · [Mini print](Mini/Print/) · [Full print](Full/Print/) · [Five-piece kit](Full/Print/Socket-kit/README.md)

![Three 100 mm prototypes](Guide/Print.png)

## Publishing

The [Pages workflow](.github/workflows/pages.yml) publishes the self-contained Studio from main. Rebuild the HTML after changing the viewer, its source models, or its audio. The website only needs the standalone HTML.
