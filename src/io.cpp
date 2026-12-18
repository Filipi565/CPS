#include "error_handler.h"
#include <stdlib/cpsio.h>
#include <utility>
#include <stdio.h>
#include <errno.h>

#ifdef _WIN32
    #define fdopen _fdopen
#endif

// #define FILEPTR ((FILE *)(this->file))

// static inline const char *_get_buffer(const String &str)
// {
//     return (const char *)str;
// }

#define _get_buffer(str) ((const char *)(str))

#pragma warning(push)
#pragma warning(disable: 4996)

File::File(int_t fd, const String &modes)
{
    FILE *file = fdopen((int)fd, _get_buffer(modes));

    if (file == nullptr)
    {
        _handle_error(errno);
    }

    this->file = file;
}

File::File(const String &path, const String &modes)
{
    file = fopen(
        _get_buffer(path),
        _get_buffer(modes)
    );

    if (file == nullptr)
    {
        _handle_error(errno);
    }
}

int_t File::Flush()
{
    return (int_t)fflush((FILE *)this->file);
}

static inline void _check_closed(void *ptr)
{
    if (ptr == nullptr)
    {
        throw std::invalid_argument("I/O operation on closed file.");
    }
}

template <typename ...Args>
static inline int_t _file_write(void *ptr, const char *format, Args &&...args)
{
    _check_closed(ptr);

    return (int_t)fprintf((FILE *)ptr, format, std::forward<Args>(args)...);
}

static inline void _new_capacity(String &str, size_t capacity)
{
    str = (String)realloc(str, capacity);
    if (str == nullptr)
    {
        throw std::bad_alloc();
    }
}

static inline void _string_append(String &str, size_t lenght, size_t &capacity, int v)
{
    if (lenght + 1 >= capacity)
    {
        capacity *= 2;
        _new_capacity(str, capacity);
    }

    str[lenght] = v;
}

void File::ReadLine(String &str)
{
    _check_closed(file);
    FILE *f = (FILE *)file;
    size_t lenght = 0;
    size_t capacity;
    int v;

    if (str == nullptr)
    {
        capacity = 16;
        str = (String)malloc(16);
        if (str == nullptr)
        {
            throw std::bad_alloc();
        }
    }
    else
    {
        capacity = strlen(str) + 1;
    }

    while (true)
    {
        v = fgetc(f);

        if (v == EOF)
        {
            _string_append(str, lenght+1, capacity, 0);
            break;
        }

        // Add v to str
        _string_append(str, lenght, capacity, v);
        lenght++;

        if (v == '\n')
        {
            _string_append(str, lenght+1, capacity, 0);
            break;
        }
    }
}

int_t File::Write(const String str)
{
    return _file_write(file, "%s", _get_buffer(str));
}

int_t File::Write(short_t v)
{
    return _file_write(file, "%hd", v);
}

int_t File::Write(ushort v)
{
    return _file_write(file, "%hu", v);
}

int_t File::Write(long_t v)
{
    return _file_write(file, "%lld", v);
}

int_t File::Write(ulong v)
{
    return _file_write(file, "%llu", v);
}

int_t File::Write(int_t value)
{
    return _file_write(file, "%d", value);
}

int_t File::Write(uint value)
{
    return _file_write(file, "%u", value);
}

int_t File::Write(byte c)
{
    return _file_write(file, "%c", c);
}

int_t File::Write(sbyte c)
{
    return _file_write(file, "%c", c);
}


int_t File::WriteLine(const String str)
{
    return _file_write(file, "%s\n", _get_buffer(str));
}

int_t File::WriteLine(short_t v)
{
    return _file_write(file, "%hd\n", v);
}

int_t File::WriteLine(ushort v)
{
    return _file_write(file, "%hu\n", v);
}

int_t File::WriteLine(long_t v)
{
    return _file_write(file, "%lld\n", v);
}

int_t File::WriteLine(ulong v)
{
    return _file_write(file, "%llu\n", v);
}

int_t File::WriteLine(int_t value)
{
    return _file_write(file, "%d\n", value);
}

int_t File::WriteLine(uint value)
{
    return _file_write(file, "%u\n", value);
}

int_t File::WriteLine(byte c)
{
    return _file_write(file, "%c\n", c);
}

int_t File::WriteLine(sbyte c)
{
    return _file_write(file, "%c\n", c);
}

#pragma warning(pop)