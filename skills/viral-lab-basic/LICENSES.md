# Third-party assets & licences

Everything bundled with viral-lab may be redistributed inside the skill and used in commercial videos.

| asset | where | licence | notes |
|---|---|---|---|
| Cairo, Tajawal, Amiri, Aref Ruqaa, Marhey, Reem Kufi, Lalezar | `engines/common/fonts/` | SIL Open Font License 1.1 | licence texts: `OFL.txt`. Fonts can't be sold on their own, but bundling them in software is allowed. |
| Noto Kufi Arabic, Silkscreen | `engines/pixel/scripts/fonts/` | SIL OFL 1.1 | `engines/common/fonts/OFL.txt` |
| 60 sound effects (SFX Kit) | `engines/3d/assets/sfx/bank.flac` | CC0 1.0 (public domain) | `LICENSE-CC0.txt`; source: github.com/wyzowl/sfx-kit |
| Procedural sounds (scribble, erase, tap, paper) and music pads | generated in code | original, ours | |
| World map polygons (Natural Earth 110m) | `engines/common/data/world110.json` | Public domain | naturalearthdata.com |
| HDRI environments (ferndale studio, monochrome studio, moonless golf, venice sunset) | `engines/3d/assets/hdri/` | CC0 (Poly Haven) | polyhaven.com |
| three.js + add-ons (bundled) | `engines/3d/template3d/three/` | MIT | `LICENSE` in that folder |
| Draco decoder, Basis Universal transcoder | `three/addons/libs/` | Apache 2.0 | Google / Binomial |
| All engine code, agents, playbooks, panel | everywhere else | owned by the skill's author | all rights reserved; share this file unchanged |

## What buyers must know
- Videos made with the skill are theirs to use commercially, including monetised channels and client work.
- AI-generated clips (style `ai`) follow the licence of the generator the buyer uses: Higgsfield, Kling, Veo, Runway and so on. Check the plan's commercial terms.
- Music they add, and voice clones, are the buyer's responsibility.
- Fact sources: the skill writes a `facts.md` per video. Keep it, because it is the defence against "misinformation" reports.

- Style `edit`: the objects are drawn by the skill's own code. Speech timing uses `faster-whisper` and the Whisper model (both MIT), installed by the user, not bundled. `--cutout` uses MODNet (Apache 2.0, huggingface.co/Xenova/modnet) and `onnxruntime` (MIT), downloaded on first use, not bundled.
- `engines/product/sample-chair.png`: rendered from the "Sheen Chair" model of the Khronos glTF Sample Assets (model files CC0 1.0).
- `engines/extras/race.json`: World Bank population data (CC BY 4.0; keep the source line on screen).
