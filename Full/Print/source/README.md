# Rebuild both print models

Use Python 3.12 with the pinned requirements. From this folder, create a virtual environment outside the distribution, then run the following in the activated environment.

```sh
python -m pip install -r requirements.txt
python -m zipfile -e parts.zip .
python print_models.py --parts parts --out ../../..
blender -b -t 1 --factory-startup --python-exit-code 1 -P check_intersections.py
```

The optional last command uses Blender 4.3 to check the STL meshes independently. Each complete run rewrites both 100 mm print sets and archives the input parts. Use a separate output folder for experiments.

To change the silhouette, replace components under `parts/Basic` and `parts/Full`. Use one closed STL per piece with common coordinates, upright on +Z and generally facing −Y. Basic uses its neutral pose. Full uses frame 1 of Wave with both feet planted. Preserve the common origin when changing parts. Adjacent pieces must overlap in volume. The white inset uses “Face” or “White” in its filename. Eye, smile, mouth, teal and shell names take precedence as teal.

The script scales the forms independently, fuses each with a solid union, marks the two surface colors by component and validates the exported files. Basic gains an integrated pedestal. Full has a 0.10 mm cut across both soles for a level contact plane. Each sole forms one continuous flat contact area. The overall height stays at 100 mm. See the adjacent JSON reports for dimensions and static balance estimates. The face pigments are surface instructions, so a slicer may still require material assignment.

The [assembly builder](../Socket-kit/README.md) uses the same Full inputs and scale. It produces a separate five-piece version with keyed sockets. If the pose or dimensions change, refit the seats and repeat the insertion checks.
