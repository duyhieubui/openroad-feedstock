import os
from pathlib import Path
import shutil
import subprocess
import sys


def run(*args):
    print(subprocess.list2cmdline([str(arg) for arg in args]), flush=True)
    subprocess.run([str(arg) for arg in args], check=True)


root = Path.cwd()
library = Path(os.environ["LIBRARY_PREFIX"])
build_library = Path(os.environ["BUILD_PREFIX"], "Library")
ortools = root / "windows-deps"
cudd = root / "windows-deps-cudd"
lemon = root / "windows-deps-lemon"
compat = root / "windows-compat"
recipe = Path(os.environ["RECIPE_DIR"])
shutil.copytree(recipe / "windows-compat", compat)
common = (
    "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release", "-DBUILD_SHARED_LIBS=OFF",
    "-DCMAKE_INSTALL_LIBDIR=lib",
)
clang = shutil.which("clang-cl")
if not clang:
    raise RuntimeError("clang-cl was not found in the build environment")

# OpenSTA needs CUDD for its BDD-based power and simulation code.
run("cmake", "-S", recipe / "windows-cudd", "-B", "build-cudd", *common,
    f"-DCMAKE_C_COMPILER={clang}", f"-DCMAKE_INSTALL_PREFIX={cudd.as_posix()}",
    f"-DCUDD_SOURCE_DIR={(root / 'third_party' / 'cudd').as_posix()}")
run("cmake", "--build", "build-cudd", "--parallel", "2", "--target", "install")

# Use OpenROAD's pinned Lemon fork, which supports C++20 allocators.
run("cmake", "-S", "third_party/lemon", "-B", "build-lemon", *common,
    f"-DCMAKE_C_COMPILER={clang}", f"-DCMAKE_CXX_COMPILER={clang}",
    f"-DCMAKE_INSTALL_PREFIX={lemon.as_posix()}", "-DLEMON_THREADING=Win32",
    *[f"-DLEMON_ENABLE_{solver}=OFF" for solver in ("GLPK", "ILOG", "COIN", "SOPLEX")])
run("cmake", "--build", "build-lemon", "--parallel", "2", "--target", "lemon")
# The pinned CMake script assigns the static archive to the default component.
# Install from the library subdirectory to avoid unbuilt tools and examples.
for component in ("Unspecified", "headers"):
    run("cmake", "--install", "build-lemon/lemon", "--component", component)

patch_dir = root / "third_party" / "or-tools" / "patches"
for module, patch in (("absl", "abseil-cpp-20240722.0.patch"),
                      ("protobuf", "protobuf-v26.1.patch")):
    run("git", "-C", root / "third_party" / module, "apply", "--ignore-whitespace", patch_dir / patch)

run("cmake", "-S", "third_party/or-tools", "-B", "build-ortools", *common,
    f"-DCMAKE_INSTALL_PREFIX={ortools.as_posix()}", f"-DCMAKE_PREFIX_PATH={library.as_posix()}",
    "-DBUILD_DEPS=OFF", "-DBUILD_absl=ON", "-DBUILD_Protobuf=ON", "-DBUILD_re2=ON",
    "-DFETCHCONTENT_FULLY_DISCONNECTED=ON",
    *[f"-DFETCHCONTENT_SOURCE_DIR_{module.upper()}={(root / 'third_party' / module).as_posix()}"
      for module in ("absl", "protobuf", "re2")],
    "-DUSE_COINOR=OFF", "-DUSE_HIGHS=OFF", "-DUSE_SCIP=OFF", "-DUSE_CPLEX=OFF",
    "-DBUILD_EXAMPLES=OFF", "-DBUILD_SAMPLES=OFF", "-DBUILD_TESTING=OFF")
run("cmake", "--build", "build-ortools", "--parallel", "2", "--target", "install")

python = Path(sys.executable).as_posix()
msys = build_library / "usr" / "bin"
os.environ["PATH"] = str(msys) + os.pathsep + os.environ["PATH"]
flags = f'/FI"{compat.as_posix()}/compat.h" /I"{compat.as_posix()}" /DWIN32_LEAN_AND_MEAN /DNOMINMAX /D_CRT_SECURE_NO_WARNINGS /bigobj'
run("cmake", "-S", ".", "-B", "build", *common,
    f"-DCMAKE_C_COMPILER={clang}", f"-DCMAKE_CXX_COMPILER={clang}",
    # Preserve the Windows toolchain's defaults, including C++ exceptions.
    f"-DCMAKE_C_FLAGS_INIT={flags}", f"-DCMAKE_CXX_FLAGS_INIT={flags}",
    f"-DCMAKE_INSTALL_PREFIX={library.as_posix()}",
    f"-DCMAKE_PREFIX_PATH={ortools.as_posix()};{library.as_posix()}",
    f"-DLEMON_DIR={(root / 'build-lemon' / 'cmake').as_posix()}",
    f"-DOPENROAD_VERSION={os.environ['PKG_VERSION']}",
    f"-DABC_MAKE_EXECUTABLE={(msys / 'make.exe').as_posix()}",
    "-DUSE_SYSTEM_BOOST=ON", "-DENABLE_TESTS=OFF", "-DBUILD_GUI=OFF", "-DLINK_TIME_OPTIMIZATION=OFF",
    "-DUSE_TCL_READLINE=OFF", "-DTCL_READLINE_LIBRARY:FILEPATH=", "-DTCL_READLINE_H:PATH=",
    f"-DCUDD_LIB:FILEPATH={(cudd / 'lib' / 'cudd.lib').as_posix()}",
    f"-DCUDD_HEADER:FILEPATH={(cudd / 'include' / 'cudd.h').as_posix()}",
    f"-DTCL_LIBRARY={(library / 'lib/tcl86t.lib').as_posix()}",
    f"-DTCL_INCLUDE_PATH={(library / 'include').as_posix()}",
    f"-DTCL_TCLSH={(library / 'bin/tclsh.exe').as_posix()}",
    f"-DPython3_ROOT_DIR={Path(sys.prefix).as_posix()}", f"-DPython3_EXECUTABLE={python}",
    f"-DFLEX_EXECUTABLE={(build_library / 'bin/win_flex.exe').as_posix()}",
    f"-DFLEX_INCLUDE_DIR={(build_library / 'share/winflexbison').as_posix()}",
    f"-DBISON_EXECUTABLE={(build_library / 'bin/win_bison.exe').as_posix()}")
run("cmake", "--build", "build", "--parallel", "2", "--target", "install")
