# NKJ (N'KaoJai) · Full · 100 mm Wave

This five-piece display prototype has four D-shaped pegs and matching sockets. The flat side sets each limb’s angle. The curved joint surfaces meet flush when the internal shoulders seat. One speech tail extends from the front. The back keeps its smooth rounded profile. Each arm flows into a rounded mitten with a sculpted thumb. The straight legs widen into domed toes. Each foot rests on a single flat sole.

![Exploded assembly and right leg section](Assembly.png)

## Files

| File | Use |
|---|---|
| `Fit-test/Gauge-peg.stl` and `Gauge-pocket.stl` | Test your resin, printer and cure cycle on a small sample first. |
| `Parts/*.stl` | Print the five separate pieces in millimeters. Files share assembly coordinates. |
| `Full-assembly.3mf` | Inspect the assembled pose and colors. Five separate solids occupy their final positions. |
| `Assembly.mp4` | Watch the six-second fit check without a 3D viewer. |
| `Assembly.glb` and `Assembly.blend` | Watch the five pieces come together and separate. |
| `Checks.json` | Inspect dimensions, joint positions, contact, static balance and insertion checks. |

**Use the separate STL files for slicing.** The 3MF shows the seated assembly. Slicing the assembled arrangement can fuse the joints and leave floating parts. Some slicers also reposition imported objects or ignore surface colors.

## Preview the fit in 3D

Load **Assembly.glb** in Character Studio with **Open GLB**, or open **Assembly.blend** in Blender 4.3. The six-second loop starts with all five pieces separated. At 3 seconds all four joints are seated. Pause there and orbit to inspect the profile. In Blender, frame 73 is the same instant. These animation files use meters in the scene. The print files use millimeters.

## First fit

1. Print both gauges at 100% using the intended settings. Keep support marks off the flat faces, shoulder and bore. Wash the blind pocket, drain it, then fully cure both samples according to the resin instructions.
2. Turn the peg toward the pocket and line up the flat edges of the two grips. Slide straight in by hand. The grips stay **0.65 mm apart** when the shoulder seats. Stop if it binds. Adjust dimensional compensation and retest before printing the character.
3. Print the five named pieces. Plan orientation and supports for your machine, keeping the sockets accessible for washing and the thin speech-tail edges clear of support scars. Check the fit before painting. Keep mating surfaces bare.
4. Hold the shell upright. Insert **02**, the character’s right leg, beneath the speech tail. Insert **03** beside it. Both leg flats face the smile. Slide **04**, the raised right arm, in from the viewer’s left. Insert **05** from the viewer’s right. Both arm flats face down. Test the stance on a flat surface.
5. For a permanent display, secure seated joints with a compatible adhesive after test fitting. Keep adhesive out of the blind ends. These slip joints have no snap catch and do not retain the arms reliably without bonding.

## Dimensions and limits

| Feature | Peg | Socket |
|---|---:|---:|
| D profile, circular diameter | 6.60 mm | 7.10 mm |
| Flat distance from center | 2.10 mm | 2.35 mm |
| Shoulder and counterbore diameter | 9.40 mm | 9.90 mm |
| Length from seat / depth | 6.80 mm | 7.35 mm |

The shoulder bevel leaves a flat bearing surface with a 4.48 mm outer radius inside the 4.95 mm radius counterbore. Each peg has **0.25 mm clearance per side** inside the matching pocket and **0.55 mm** at its tip. The outer surfaces share matching triangles and have **zero designed gap** along the seated joint. The interior clearance gives the peg room to slide in. The gauge pair checks that clearance. Check the full curved contact on the actual pieces after curing. Paint buildup, supports, distortion or shrinkage can leave a fine seam.

The shell retains the relief on the face, eyes and smile. Use matte teal #11BAA6 and white.

The assembled envelope is approximately **100.95 × 40.45 × 100 mm**, including a 0.10 mm trim across both soles. The shell is solid and encloses about 90 cm³. Hollowing it changes balance and requires a separate plan for wall thickness, socket backing, cleaning and drainage. Scaling every part also scales the clearances.

The digital checks cover mesh closure, seated contact, straight insertion, a single front speech tail and a uniform-density balance estimate. No physical print, retention, drop or child-safety test has been performed. Treat the finished piece as a display collectible.

## Rebuild

Use Python 3.12, the pinned dependencies in [the print source folder](../source/requirements.txt) and its `parts.zip`. From this folder, run the following in an activated environment.

```sh
python -m pip install -r ../source/requirements.txt
python source/build_kit.py
blender -b -t 1 --factory-startup --python-exit-code 1 -P source/check_meshes.py
blender -b -t 1 --factory-startup --python-exit-code 1 -P source/assembly.py
```

The assembly script reads Full-assembly.3mf to build the two animation files. The build_kit script rebuilds the solids, fit gauges, 3MF and numerical report. The optional Blender 4.3 check scans the seven STLs in millimeters and the five 3MF objects at animation scale in meters. It checks for nonmanifold edges, folded faces and intersections between nonadjacent triangles. Use `--out PATH` for experiments. The joint frames are specific to this Wave pose. If the pose changes, recheck the frame origins and insertion directions. The illustration shows the supplied Wave geometry.

The script verifies shared contact triangles at STL precision, reads back the exported solids, checks their seated overlap and measures the peg, shoulder and pocket with rays. It checks axial withdrawal against the other seated pieces in intervals that start at 0.0001 mm and increase to 0.32 mm. Each interval midpoint must have clearance of at least half the interval, within 0.00005 mm numerical tolerance. The reverse path gives the straight insertion. This numerical tolerance describes the calculation only.
