import sys

import odb

assert sys.version_info[:2] == (3, 12), sys.version
assert odb.dbDatabase.create() is not None
print("OpenROAD Python bindings OK")
