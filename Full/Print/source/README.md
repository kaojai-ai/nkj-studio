# Rebuild the single-piece print models

Use Python 3.12 in a virtual environment outside the distribution. From this folder, run `python -m pip install -r requirements.txt` in the activated environment. Work on a copy. Each build replaces its own output files and source archive. The optional final command in each set uses Blender 4.3 for an independent STL intersection check.

## Basic and Full

```sh
python -m zipfile -e parts.zip .
python print_models.py --parts parts --out ../../..
blender -b -t 1 --factory-startup --python-exit-code 1 -P check_intersections.py
```

Basic uses its neutral shell with an integrated pedestal. Full uses frame 1 of Wave. A 0.10 mm cut levels its two flat soles. These two forms share the archive in this folder.

## Mini

From this same folder in the complete package, use the separate archive under `Mini/Print/source`. The compact form stands in its neutral pose. Its small feet widen at the contact plane with a 0.80 mm leveling cut. Both soles meet the bed directly.

```sh
python -m zipfile -e ../../../Mini/Print/source/parts.zip .
python print_models.py --parts parts --out ../../.. --form Mini
blender -b -t 1 --factory-startup --python-exit-code 1 -P check_intersections.py -- Mini
```

## Replace the inputs

Start with an empty parts directory when changing input archives. The Full and Mini print sets each contain eleven pieces. Omit the four animated joint covers (`Socket.*`), which would leave ridges on the solid figure.

Replace components under `parts/Basic`, `parts/Mini` or `parts/Full`. Use one closed STL per piece with common coordinates, upright on +Z and generally facing −Y. Preserve the common origin. Adjacent pieces must overlap in volume. The white inset uses “Face” or “White” in its filename. Eye, smile, mouth, teal and shell names take precedence as teal.

The script scales each form to 100 mm, fuses the pieces, assigns two surface colors and validates the exported files. Each sole must form one continuous flat contact area. See the JSON reports for dimensions and static balance estimates. The colors are surface instructions, so a slicer may still require material assignment.

The [assembly builder](../Socket-kit/README.md) uses the same Full inputs and scale. It produces a separate five-piece version with keyed sockets. If the pose or dimensions change, refit the seats and repeat the insertion checks.
