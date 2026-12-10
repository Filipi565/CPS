#ifndef _CPSINT_H_
#define _CPSINT_H_

#include <stdint.h>

#define __CPS_INTSIZE(n, prefix) prefix##int_least##n##_t

typedef intptr_t IntPtr;
typedef size_t UIntPtr;
typedef __CPS_INTSIZE(16,u) ushort;
typedef __CPS_INTSIZE(16,) short_t;
typedef __CPS_INTSIZE(64,) long_t;
typedef __CPS_INTSIZE(64,u) ulong;
typedef __CPS_INTSIZE(32,) int_t;
typedef __CPS_INTSIZE(32,u) uint;
typedef __CPS_INTSIZE(8,) sbyte;
typedef __CPS_INTSIZE(8,u) byte;

#endif