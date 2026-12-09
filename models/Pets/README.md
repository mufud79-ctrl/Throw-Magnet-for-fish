# Pets (Tap Simulator Reborn style)

Original pets made to match the art style of Tap Simulator Reborn's pets, based on the reference images from the community wiki (tapsimreborn.com).
Built by `tools/blender/pets.py` on top of `tools/blender/petkit.py`; run `/tmp/bpyenv/bin/python pets.py [CubeFox] [SeraphFox]`.

| Rarity | Pet | Triangles | Size (studs) | Glow mesh |
|---|---|---|---|---|
| Common | CubeFox | 14.8k | 1.8 x 2.4 x 2.2 | none |
| Mythic (rarest) | SeraphFox | 14.9k + 1.9k glow | 5.5 x 1.8 x 4.1 | `SeraphFox_Glow`: Neon, colour about RGB 90, 230, 255 |

## Style
- Faces are **painted into the texture** like the game's (not built from 3D parts).
- **Basic pets:** one rounded cube that is head and body at once, stub feet, ears on top. Huge glossy eyes (dark rim, white, coloured iris, pupil, two glints) under a flat lid that gives a determined look. Tiny nose, ":3" mouth, and an accessory such as a bow tie.
- **Top tiers:** a small cube creature at the centre of a big, symmetric, front-facing emblem: layered crystal wing fans, a gold halo with spikes, a crystal crown, gems, glowing eyes and glowing accents.

## Files
- `<Name>.fbx` holds both MeshParts with the texture embedded. `<Name>.obj`/`.mtl` holds both meshes. `<Name>_Glow.obj` is the glow mesh on its own. The folder also has a `.glb` and a `.blend`.
- `<Name>_Texture.png` is a 1024 px atlas: flat colour cells in the bottom-left corner, plus the painted face (eyes, lids, nose, mouth, fur mask) from `tools/blender/facepaint.py`. Apply it as the MeshPart's TextureID.
- Set `<Name>_Glow` to Neon material with the colour above. In Roblox, Neon ignores the texture.
- 1 unit = 1 stud. The pet faces -Y in Blender, and the origin is at the centre of its bounding box (good for floating pets).
