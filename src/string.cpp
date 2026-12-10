// #include <stdlib/exceptions.h>
// #include <cps/allocator.h>
// #include <cps/string.h>
// #include <cstring>

// template <typename T1, typename T2>
// static inline auto min(T1 first, T2 last)
// {
//     return first < last ? first : last;
// }

// static inline void _check_pointer(void *ptr)
// {
//     if (ptr == nullptr)
//     {
//         // TODO: Throw a exception
//         throw std::bad_alloc();
//     }
// }

// static inline void new_string(byte *&buffer, size_t &lenght, size_t &capacity, size_t size = 0)
// {
//     auto allocate = min(size, 16);

//     buffer = (byte *)CPSALLOC(allocate);
//     capacity = allocate;
//     lenght = 0;
// }

// static inline void _from_string(
//     byte *&buffer,
//     size_t &lenght,
//     size_t &capacity,
//     const byte *src,
//     size_t count
// )
// {
//     new_string(buffer, lenght, capacity, count+1);
//     strncpy((char *)buffer, (const char *)src, count);
//     lenght = count;
// }

// static inline size_t ustrlen(const byte *a)
// {
//     return strlen((const char *)a);
// }

// static inline auto ustrncpy(byte *dst, const byte *src, size_t count)
// {
//     return strncpy((char *)dst, (const char *)src, count);
// }

// static inline void __string_set(const void *buffer_ptr, const byte *src)
// {
//     const byte **buffer = (const byte **)buffer_ptr;
//     (*buffer) = src;
// }

// String::String(__CPSLiteralBuffer &&literal)
// {
//     __string_set(&buffer, literal.buffer);
//     capacity = -1;
//     lenght = (int_t)ustrlen(buffer);
// }

// String::String()
// {
//     new_string(buffer, lenght, capacity);
// }

// String::String(const String &object)
// {
//     _from_string(
//         buffer,
//         lenght,
//         capacity,
//         object.buffer,
//         object.lenght
//     );
// }

// String::String(String &&object)
// {
//     buffer = object.buffer;
//     lenght = object.lenght;
//     capacity = object.capacity;
// }

// String::String(const char *text)
// {
//     _from_string(
//         buffer,
//         lenght,
//         capacity,
//         (const byte *)text,
//         strlen(text)
//     );
// }

// String::String(const byte *text)
// {
//     _from_string(
//         buffer,
//         lenght,
//         capacity,
//         text,
//         ustrlen(text)
//     );
// }

// String::String(byte character)
// {
//     new_string(buffer, lenght, capacity);
//     buffer[0] = character;
//     buffer[1] = 0;
// }

// String::~String()
// {
//     if (capacity != -1)
//     {
//         CPSFREE(buffer);
//     }
//     buffer = nullptr;
// }

// int_t String::Lenght() const
// {
//     return lenght;
// }

// String String::Copy() const
// {
//     return String(*this);
// }

// static inline int ustrcmp(const byte *first, const byte *last)
// {
//     return strcmp((const char *)first, (const char *)last);
// }

// bool String::operator==(const byte *ptr) const
// {
//     return ustrcmp(buffer, ptr) == 0;
// }

// bool String::operator==(const String &string) const
// {
//     return ustrcmp(buffer, string.buffer) == 0;
// }

// bool String::operator==(String &&string) const
// {
//     return ustrcmp(buffer, string.buffer) == 0;
// }

// bool String::operator==(byte b) const
// {
//     byte temp[2] = {b, '\0'};

//     return ustrcmp(buffer, temp) == 0;
// }

// static inline void __check_capacity(
//     size_t &lenght_ref,
//     size_t &capacity_ref,
//     const byte *buffer,
//     void **ptr
// )
// {
//     size_t lenght = ustrlen(buffer);

//     if (lenght + 1 > capacity_ref)
//     {
//         if (capacity_ref == ((size_t)-1))
//         {
//             throw cps::immutable_object_error();
//         }
//         else
//         {
//             *ptr = CPSREALLOC(ptr, lenght + 1);
//         }
//         capacity_ref = lenght + 1;
//     }

//     lenght_ref = lenght;

//     ustrncpy((byte *)ptr, buffer, lenght);
// }

// static inline void __check_capacity(
//     size_t &lenght_ref,
//     size_t &capacity_ref,
//     size_t lenght,
//     void **ptr
// )
// {
//     // size_t lenght = ustrlen(buffer);

//     if (lenght + 1 > capacity_ref)
//     {
//         if (capacity_ref == ((size_t)-1))
//         {
//             throw cps::immutable_object_error();
//         }
//         else
//         {
//             *ptr = CPSREALLOC(ptr, lenght + 1);
//         }
//         capacity_ref = lenght + 1;
//     }

//     lenght_ref = lenght;

//     // ustrncpy((byte *)ptr, buffer, lenght);
// }

// String &String::operator=(const byte *buffer)
// {
//     // lenght = ustrlen(buffer);

//     // if (lenght + 1 > capacity)
//     // {
//     //     if (capacity == ((size_t)-1))
//     //     {
//     //         this->buffer = (byte *)CPSALLOC(lenght + 1);
//     //     }
//     //     else
//     //     {
//     //         this->buffer = (byte *)CPSREALLOC(this->buffer, lenght + 1);
//     //     }
//     //     capacity = lenght + 1;
//     // }
//     __check_capacity(lenght, capacity, buffer, (void **)(&this->buffer));

//     ustrncpy(this->buffer, buffer, capacity);

//     return *this;
// }

// String &String::operator=(const String &str)
// {
//     __check_capacity(lenght, capacity, str.lenght, (void **)(&this->buffer));

//     ustrncpy(buffer, str.buffer, str.lenght);

//     return *this;
// }

// IntPtr String::GetBufferPtr(const String &str)
// {
//     return (IntPtr)(str.buffer);
// }

// String &String::operator+=(byte v)
// {
//     __check_capacity(lenght, capacity, lenght+1, (void **)(&this->buffer));

//     buffer[lenght] = v;
//     buffer[lenght+1] = '\0';

//     return *this;
// }