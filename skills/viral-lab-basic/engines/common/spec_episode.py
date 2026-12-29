"""Data-driven episode: everything on screen lives in spec.json (edit it, then stills / render)."""
import json
from ENGINE import build
SPEC = json.load(open(_o.path.join(_H, "spec.json"), encoding="utf-8"))
globals().update(build(SPEC, _H))

if __name__ == "__main__":
    S.cli(_s.modules[__name__])
