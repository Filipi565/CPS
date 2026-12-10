#ifndef _CPS_ARENA_H_
#define _CPS_ARENA_H_

#include <type_traits>
// #include "string.h"
#include <utility>
#include <new>

class __CPSARENA
{
    public:
    __CPSARENA(size_t size = 0);
    ~__CPSARENA();

    template <typename T, typename ...Args>
    T &New(Args && ...args)
    {
        if constexpr (std::is_void_v<T>)
        {
            return static_cast<T*>(NewRaw(std::forward<Args>(args)...));
        }
        else
        {
            void *memory = NewRaw(sizeof(T));
            if (memory == nullptr)
            {
                throw std::bad_alloc();
            }

            auto *result = ::new (memory) T(std::forward<Args>(args)...);
            return *result;
        }
    }

    // template <typename ...Args>
    // String &New<String>(Args && ...args)
    // {

    // }

    private:
    void *NewRaw(size_t size);
    void *m_ptr;
};

#endif
