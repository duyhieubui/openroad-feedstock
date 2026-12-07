import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

if "OPENROAD_TEST_PYTHON" in os.environ:
    import odb

    embedded_python = f"{sys.version_info.major}.{sys.version_info.minor}"
    assert embedded_python == os.environ["OPENROAD_TEST_PYTHON"], sys.version
    db = odb.dbDatabase.create()
    tech = odb.dbTech.create(db, "test_tech")
    layer = odb.dbTechLayer_create(tech, "M1", "ROUTING")
    chip = odb.dbChip.create(db, tech)
    block = odb.dbBlock_create(chip, "test_block", "/")
    net = odb.dbNet.create(block, "VDD")
    net.setSigType("POWER")
    term = odb.dbBTerm.create(net, "VDD")
    term.setSigType("POWER")
    pin = odb.dbBPin_create(term)
    pin.setPlacementStatus("FIRM")
    box = odb.dbBox_create(pin, layer, 0, 0, 100, 100)
    assert box.getTechLayer().getName() == "M1"
    with TemporaryDirectory() as temp:
        path = Path(temp) / "pins.def"
        odb.write_def(block, str(path))
        assert "+ LAYER M1 " in path.read_text(encoding="utf-8")
    print("OpenDB pin DEF export OK")
    print("OpenROAD Python bindings OK")
else:
    env = dict(os.environ, OPENROAD_TEST_PYTHON=f"{sys.version_info.major}.{sys.version_info.minor}")
    result = subprocess.run(["openroad", "-python", "-exit", str(Path(__file__).resolve())],
                            env=env, check=True, stdout=subprocess.PIPE, text=True)
    print(result.stdout)
    assert "OpenROAD Python bindings OK" in result.stdout
    assert "OpenDB pin DEF export OK" in result.stdout
