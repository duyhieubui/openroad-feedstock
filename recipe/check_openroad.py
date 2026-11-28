import os
import sys

import odb

embedded_python = f"{sys.version_info.major}.{sys.version_info.minor}"
assert embedded_python == os.environ["OPENROAD_TEST_PYTHON"], sys.version
assert odb.dbDatabase.create() is not None
print("OpenROAD Python bindings OK")
