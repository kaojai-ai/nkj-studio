# NKJ (N'KaoJai)

[Open NKJ Studio](https://kaojai-ai.github.io/nkj-studio/) · [Studio controls and export](Studio/README.md)

Choose **Full** for the waving character or **Basic** for the floating chat bubble. Open **Motion → Talk** to play any of the three Thai recordings. Select **Signal** to light the antenna. The viewer also runs offline by opening [Studio/index.html](Studio/index.html) in a browser with WebGL 2.

| Form | Web model | Lighter model | Blender master | Actions |
|---|---|---|---|---|
| Basic | [GLB](Basic/Basic.glb) | [Lite](Basic/Basic-Lite.glb) | [BLEND](Basic/Basic.blend) | [19 clips](Basic/actions.json) |
| Full | [GLB](Full/Full.glb) | [Lite](Full/Full-Lite.glb) | [BLEND](Full/Full.blend) | [29 clips](Full/actions.json) |

The models contain the one-stroke mouth animation. Studio pairs it with each recording. For a film, start the matching [WAV](Voice/) on the first frame at 24 fps.

[Character guide](Guide/Character-guide.pdf) · [Full Thai scene](Full/Movies/Thai.blend) · [Basic Thai scene](Basic/Movies/Thai.blend) · [Basic print](Basic/Print/) · [Full print](Full/Print/) · [Five-piece kit](Full/Print/Socket-kit/README.md)

![Both forms of NKJ](Guide/Forms.png)

## Publishing

The [Pages workflow](.github/workflows/pages.yml) publishes the self-contained Studio from main. Rebuild the HTML after changing the viewer, its source models, or its audio. The website only needs the standalone HTML.
