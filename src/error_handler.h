#ifndef ERROR_HANDLER
#define ERROR_HANDLER

#include <system_error>

static inline void _handle_error(int code)
{
    if (code != 0)
    {
        throw std::system_error(code, std::generic_category());
    }
}

#endif