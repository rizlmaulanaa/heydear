"""Only operate on a disposable XDG_DATA_HOME and a disposable backup directory."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
with TemporaryDirectory() as path:
    base = Path(path)
    os.environ['XDG_DATA_HOME'] = str(base / 'data')
    os.environ['XDG_STATE_HOME'] = str(base / 'state')
    from scripts import launcher as project

    panels = project.from_disk()
    dock = project.target(panels)
    assert dock['edge'] == 'bottom'
    try:
        project.target(panels + [dock])
    except ValueError:
        pass
    else:
        raise AssertionError('ambiguous target')
    point = project.backup(panels)
    assert point.parent.is_relative_to(base) and point.stat().st_mode & 0o077 == 0
    assert json.loads((point / 'panels.json').read_text()) == panels
    for name in (project.APPLETS, 'plasmashellrc'):
        assert (point / name).read_bytes() == (project.CONFIG / name).read_bytes()
    assert project.PACKAGE.is_relative_to(base)
    project.install_package()
    project.install_package()
    assert project.unchanged()
    project.remove_package()
    assert not project.PACKAGE.exists()
    project.remove_package()
print('OK • real local package install, repeat, removal, backup, ambiguous dock')
