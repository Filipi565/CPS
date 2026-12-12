#ifndef _CPS_ARRAY_H_
#define _CPS_ARRAY_H_

#ifdef __cplusplus
    #include <stdexcept>
#endif

#include "symbols.h"

#ifdef __cplusplus
template <typename _T>
#endif
__CPS_BEGIN_CLASS(Array)
{
#if defined(__cplusplus)
    public:
    Array(_T *itens, size_t size)
    {
        buffer = itens;
        lenght = size;
    }

    Array()
    {
        buffer = nullptr;
        lenght = 0;
    }

    _T &operator[](size_t index)
    {
        if (index >= lenght)
        {
            throw std::range_error("index out of range");
        }

        return buffer[index];
    }

    const _T &operator[](size_t index) const
    {
        if (index >= lenght)
        {
            throw std::range_error("index out of range");
        }

        return buffer[index];
    }

    size_t Lenght() const
    {
        return lenght;
    }

    private:
#endif
    __CPS_GENERIC(_T) *buffer;
    size_t lenght;
} __CPS_END_CLASS(Array);

#endif