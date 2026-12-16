#ifndef _CPS_NEW_H_
#define _CPS_NEW_H_

#include "string.h"

String __CPSNewString(const char *obj);
void __CPSFreeString(String &ref);

template <typename T, typename ...Args>
static inline T &__CPSNew(Args && ...args)
{
    T *value = new T(args...);
    return *value;
}

template <typename T>
static inline void __CPSFree(T &value)
{
    delete (&value);
}

#endif