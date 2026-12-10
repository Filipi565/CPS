#ifndef CPS_ALLOCATOR_H
#define CPS_ALLOCATOR_H

#include <stdlib.h>

#ifndef CPSALLOC
#define CPSALLOC(size) malloc(size)
#endif

#ifndef CPSCALLOC
#define CPSCALLOC(count, size) calloc((count), (size))
#endif

#ifndef CPSREALLOC
#define CPSREALLOC(count, size) realloc((count), (size))
#endif

#ifndef CPSFREE
#define CPSFREE(ptr) free(ptr)
#endif

#endif
