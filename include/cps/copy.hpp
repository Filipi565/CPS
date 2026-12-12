#ifndef _CPS_OBJECT_H_
#define _CPS_OBJECT_H_

#include <stdexcept>
#include <cstdlib>
#include <cstring>

template <typename _T>
class _CopyAble
{
    public:
    _T *Copy()
    {
        _T *obj = (_T *)malloc(sizeof(_T));
        if (obj == nullptr)
        {
            throw std::bad_alloc();
        }

        memcpy(obj, this, sizeof(_T));

        return obj;
    }
};

#endif