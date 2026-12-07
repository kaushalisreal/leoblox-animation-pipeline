# Character skins, hair, and expressions

## Roblox avatar items

Use your existing LeoBlox character file for returning characters. For a new character, pick the body or bundle, hair and accessories, and outfit from the [Roblox Avatar Marketplace](https://www.roblox.com/catalog). Save each item's catalog URL or ID with the character. Record skin color as a body-color value. Roblox distinguishes body colors, body parts, and classic clothing in its [character appearance documentation](https://create.roblox.com/docs/characters/appearance).

The Golden Pencil asset setup reuses these catalog items for Leo. The exact IDs come from the existing Leo skin files and the Golden Pencil cast preparation script.

| Part | Catalog item | In Blender |
| --- | --- | --- |
| Top | [Light Denim Jacket w White Hoodie · 3900623690](https://www.roblox.com/catalog/3900623690) | Apply the classic shirt template to the body UVs. |
| Bottom | [Dark Blue jeans With White Shoes · 6314659199](https://www.roblox.com/catalog/6314659199) | Apply the classic pants template to the body UVs. |
| Hair | [Brown Swept Hair · 6413034281](https://www.roblox.com/catalog/6413034281) | Import the hair mesh and its texture. Attach it to the rig's head so it follows the animation. |

Use the existing local Blender-ready copies for Leo. For new assets, bring the mesh and images you have access to into the prepared character file. Classic shirts and pants use image templates. Hair is an accessory mesh with its own UVs and texture. Check the character in a head turn and a full-body pose, then pack the textures into the prepared `.blend`. [Roblox classic clothing guide](https://create.roblox.com/docs/art/test-classic-clothing) · [Marketplace asset categories](https://create.roblox.com/docs/marketplace/categories)

## Facial expressions

Golden Pencil's layered faces use the eyes, eyebrows, mouths, and extras from [PaintRig-InfEdit’s `face.zip`](https://github.com/infinitypacific/PaintRig-InfEdit/blob/main/face.zip). Use that pack to assemble expression textures for the existing character rig. The upstream project also includes an example rig and setup instructions. [PaintRig-InfEdit on GitHub](https://github.com/infinitypacific/PaintRig-InfEdit)

- **Existing scenes:** Use the character's prepared face presets where available. For a shader with `Face_Index` and `FaceTex_*` slots, choose the matching expression and key the index with Constant interpolation so the texture swaps on the intended frame.
- **New expressions:** Compose the transparent eye, brow, mouth, and optional detail layers into a face PNG. Map it to the same head UVs as the existing face and add it to the material's expression setup. Verify the placement in a close-up.
- **Golden Pencil example:** The excited look was built from wide eyes `eye0014`, raised brows `eyebrow0010`, open grin `mouth0019`, and blush `extra0025`. Use the opening shots to see how the expression reads on Leo and when the edit cuts from his face to the pencil action. [Golden Pencil shots 1–4](../examples/golden-pencil-opening.json)

The current pipeline expects a prepared character and expression setup in Blender. The shot plan gives the agent the emotion, expression, and timing to key during the facial animation pass.
