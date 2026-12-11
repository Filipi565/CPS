#include <cps/new.h>

#include <stdexcept>
#include <cstdlib>
#include <cstring>

char *__CPSNewString(const char *obj)
{
    size_t lenght = strlen(obj);
    String result = (String)malloc(lenght+1);

    if (result == nullptr)
    {
        throw std::bad_alloc();
    }

    strncpy(result, obj, lenght);
    result[lenght] = '\0';
    return result;
}

void __CPSFreeString(String &ref)
{
    free(ref);
}