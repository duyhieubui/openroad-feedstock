#!/usr/bin/env bash
set -euxo pipefail

export CMAKE_GENERATOR=Ninja
jobs=${CPU_COUNT:-2}
# Leave headroom for the largest C++ translation units on hosted runners.
if (( jobs > 24 )); then jobs=24; fi
cmake_args=(
    -DCMAKE_BUILD_TYPE=Release
    -DCMAKE_INSTALL_PREFIX="$PREFIX"
    -DCMAKE_INSTALL_LIBDIR=lib
    -DCMAKE_PREFIX_PATH="$PREFIX"
)

cmake -S third_party/lemon -B build-lemon "${cmake_args[@]}"
cmake --build build-lemon --parallel "$jobs" --target install

(
    cd third_party/cudd
    CFLAGS="${CFLAGS:-} -std=gnu17" ./configure --prefix="$PREFIX"
    make -j"$jobs"
    make install
)

# OpenROAD uses GLOP and CP-SAT. Build these from the pinned OR-Tools
# release without fetching optional solver backends during configure.
patch_dir="$SRC_DIR/third_party/or-tools/patches"
git -C third_party/absl apply --ignore-whitespace "$patch_dir/abseil-cpp-20240722.0.patch"
git -C third_party/protobuf apply --ignore-whitespace "$patch_dir/protobuf-v26.1.patch"
cmake -S third_party/or-tools -B build-ortools "${cmake_args[@]}" \
    -DBUILD_DEPS=OFF -DBUILD_absl=ON -DBUILD_Protobuf=ON -DBUILD_re2=ON \
    -DFETCHCONTENT_FULLY_DISCONNECTED=ON \
    -DFETCHCONTENT_SOURCE_DIR_ABSL="$SRC_DIR/third_party/absl" \
    -DFETCHCONTENT_SOURCE_DIR_PROTOBUF="$SRC_DIR/third_party/protobuf" \
    -DFETCHCONTENT_SOURCE_DIR_RE2="$SRC_DIR/third_party/re2" \
    -DUSE_COINOR=OFF -DUSE_HIGHS=OFF -DUSE_SCIP=OFF \
    -DBUILD_EXAMPLES=OFF -DBUILD_SAMPLES=OFF -DBUILD_TESTING=OFF
cmake --build build-ortools --parallel "$jobs" --target install

python_include=$("$PYTHON" -c 'import sysconfig; print(sysconfig.get_path("include"))')
python_ldversion=$("$PYTHON" -c 'import sysconfig; print(sysconfig.get_config_var("LDVERSION"))')
python_library="$PREFIX/lib/libpython${python_ldversion}.so"
test -f "$python_library"

# OpenROAD probes for readline separately from OpenSTA. Keep both from
# picking up a system tclreadline outside the Conda build environment.
cmake -S . -B build "${cmake_args[@]}" \
    -DOPENROAD_VERSION="$PKG_VERSION" \
    -DUSE_SYSTEM_BOOST=ON -DENABLE_TESTS=OFF -DLINK_TIME_OPTIMIZATION=OFF \
    -DTCL_LIBRARY="$PREFIX/lib/libtcl8.6.so" -DTCL_INCLUDE_PATH="$PREFIX/include" \
    -DUSE_TCL_READLINE=OFF -DTCL_READLINE_LIBRARY:FILEPATH= -DTCL_READLINE_H:PATH= \
    -DPython3_INCLUDE_DIR="$python_include" -DPython3_LIBRARY="$python_library" \
    -DFLEX_INCLUDE_DIR="$BUILD_PREFIX/include"
cmake --build build --parallel "$jobs" --target install
