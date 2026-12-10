#ifndef _CPS_OBJECT_H_
#define _CPS_OBJECT_H_

#include <cstdlib>
#include <cstring>

template <typename _T>
class _CopyAble
{
    public:
    _T *Copy()
    {
        _T *obj = (_T *)malloc(sizeof(_T));
        memcpy(obj, this, sizeof(_T));
    }
};

#endif