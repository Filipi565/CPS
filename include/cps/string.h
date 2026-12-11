#ifndef _CPS_STRING_H_
#define _CPS_STRING_H_

#include "symbols.h"
#include "cpsint.h"

#ifdef __cplusplus
// struct __CPSLiteralBuffer
// {
//     __CPSLiteralBuffer(const char *p)
//     {
//         buffer = (const byte *)p;
//     }
//     __CPSLiteralBuffer(const byte *p)
//     {
//         buffer = p;
//     }
    
//     const byte *buffer;
// };

// namespace cpsliterals
// {
//     inline const byte *operator""_b(const char *ptr, size_t size)
//     {
//         return (const byte *)ptr;
//     }

//     inline String operator""_s(const char *buffer, size_t s)
//     {
//         return String(__CPSLiteralBuffer(buffer));
//     }
// }

#endif
typedef char *String;
// __CPS_BEGIN_CLASS(String)
// {
// #ifdef __cplusplus
//     public:
//     String(__CPSLiteralBuffer &&);
//     String(const char *);
//     String(const byte *);
//     String(const String &);
//     String(String &&);
//     String(byte);
//     String();

//     virtual ~String();

//     String Copy() const;

//     bool operator==(const byte *) const;
//     bool operator==(const String &) const;
//     bool operator==(String &&) const;
//     bool operator==(byte) const;

//     String &operator=(const byte *);
//     String &operator=(const String &);
//     String &operator=(String &&);
//     String &operator=(byte);

//     String &operator+=(byte);

//     static IntPtr GetBufferPtr(const String &);
//     int_t Lenght() const;

//     private:
// #endif
//     byte *buffer;
//     size_t lenght;
//     size_t capacity;
// } __CPS_END_CLASS(String);

#endif
