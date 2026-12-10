#ifndef _CPS_EXCEPTIONS_H_
#define _CPS_EXCEPTIONS_H_

#include <stdexcept>

namespace cps
{
    class immutable_object_error: std::runtime_error
    {
        public:
        immutable_object_error() : std::runtime_error("Trying to modify a immutable object") {}
        immutable_object_error(const char *what) : std::runtime_error(what) {}
    };
}

#endif