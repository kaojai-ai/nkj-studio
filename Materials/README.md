# Surface library

Each Blender master includes the materials for that character. To reuse N’KaoJai’s finishes elsewhere, choose **File → Append → Looks.blend → Material**. The same library contains **NodeTree → N • Short pile**, a Geometry Nodes group for close-ups. The library holds data blocks and opens without a model.

| Number | Use |
| --- | --- |
| 01–03 | Studio plush, ivory panel and teal facial strokes |
| 04 | Matte interactive finish |
| 05 | Designer vinyl |
| 06 | Soft rubber |
| 07 | Smooth ivory |
| 08 | Graphic teal |
| 09 | Short fiber shader used by the pile node group |

Set the final **Plush** modifier to render on for short physical fibers and off for other materials. The render uses a cool compensating dye to approximate the supplied wave under studio lighting. The flat identity color is sRGB **#11BAA6**. Lighting and tone mapping affect displayed color.

The Blender masters give the ball its own **Signal | Antenna ball** material. Keeping it assigned lets the Signal control drive both the color and the emission, including the fibers. Mini and Full also use **Socket | Deep teal** for the slim contact edges. These character-specific materials stay in the masters. The nine numbered library materials are reusable finishes.

## Tile maps

The five 512 × 512 PNGs are optional repeating PBR inputs for other software. Load the teal or white base as sRGB. Read roughness, height and the +Y OpenGL tangent normal as non-color data. Use a dielectric shader with metalness zero. Try a normal strength of 0.25 and repeat to taste. In DirectX workflows invert the green channel. Height is for fine bump variation, with neutral at 0.5. Use it instead of the normal map if the target material prefers height.

The standard GLBs include UVs and self-contained flat material parameters for speed. Lite versions omit UVs. The tile maps are an alternative to the procedural Blender shader and are not external dependencies of the shipped models.
