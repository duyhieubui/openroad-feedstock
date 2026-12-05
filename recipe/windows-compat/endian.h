#pragma once

#include <stdlib.h>

// Windows x86-64 is little-endian; GDSII stores numeric records big-endian.
#define htobe16(value) _byteswap_ushort(value)
#define htobe32(value) _byteswap_ulong(value)
#define htobe64(value) _byteswap_uint64(value)
