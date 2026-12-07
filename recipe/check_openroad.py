import os
from pathlib import Path
import subprocess
import sys

if "OPENROAD_TEST_PYTHON" in os.environ:
    import odb

    embedded_python = f"{sys.version_info.major}.{sys.version_info.minor}"
    assert embedded_python == os.environ["OPENROAD_TEST_PYTHON"], sys.version
    assert odb.dbDatabase.create() is not None
    print("OpenROAD Python bindings OK")
else:
    env = dict(os.environ, OPENROAD_TEST_PYTHON=f"{sys.version_info.major}.{sys.version_info.minor}")
    result = subprocess.run(["openroad", "-python", "-exit", str(Path(__file__).resolve())],
                            env=env, stdout=subprocess.PIPE, text=True)
    print(result.stdout)
    result.check_returncode()
    assert "OpenROAD Python bindings OK" in result.stdout
