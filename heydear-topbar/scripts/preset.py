"""Export a standalone palette using the installed Panel Colorizer schema."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = Path("/usr/share/plasma/plasmoids/luisbocanegra.panel.colorizer/contents/ui/presets/Default/settings.json")
cfg = json.loads((root / "config/midnight.json").read_text())
data = json.loads(source.read_text())
base = data["globalSettings"]
normal = base["widgets"]["normal"]
normal.update(enabled=True, blurBehind=cfg["blur"], spacing=cfg["spacing"])
normal["backgroundColor"].update(enabled=True, sourceType=0, custom=cfg["background"], alpha=cfg["opacity"])
normal["foregroundColor"].update(enabled=True, sourceType=0, custom=cfg["primary"], alpha=1)
normal["radius"].update(enabled=True, corner=dict.fromkeys(normal["radius"]["corner"], cfg["radius"]))
normal["margin"].update(enabled=True, side=dict(top=cfg["top"], bottom=cfg["panelHeight"] - cfg["top"] - cfg["islandHeight"], left=0, right=0))
normal["border"].update(enabled=True, width=1)
normal["border"]["color"].update(enabled=True, sourceType=0, custom="#ffffff", alpha=0.14)
base["nativePanel"]["background"].update(enabled=True, opacity=0, shadow=False)
output = root / "presets/HeyDEar Midnight Glass/settings.json"
output.parent.mkdir(exist_ok=True)
output.write_text(json.dumps(data, indent=2) + "\n")
