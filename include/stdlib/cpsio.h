#ifndef _CPSSTD_IO_
#define _CPSSTD_IO_

#include <cps/symbols.h>
#include <cps/string.h>
#include <cps/cpsint.h>

__CPS_BEGIN_CLASS(File)
{
#ifdef __cplusplus
    public:
    File(const String &name, const String &modes);
    File(int_t fd, const String &modes);

    int_t Write(const String &);
    int_t Write(short_t);
    int_t Write(ushort);
    int_t Write(long_t);
    int_t Write(ulong);
    int_t Write(int_t);
    int_t Write(sbyte);
    int_t Write(byte);
    int_t Write(uint);

    int_t WriteLine(const String &);
    int_t WriteLine(short_t);
    int_t WriteLine(ushort);
    int_t WriteLine(long_t);
    int_t WriteLine(ulong);
    int_t WriteLine(int_t);
    int_t WriteLine(sbyte);
    int_t WriteLine(byte);
    int_t WriteLine(uint);

    void ReadLine(String &);

    int_t Flush();

    private:
#endif
    void *file;
} __CPS_END_CLASS(File);

#ifdef __cplusplus
    #define __CPS_EXTERN extern "C"
#else
    #define __CPS_EXTERN extern
#endif

__CPS_EXTERN File Stdout;
__CPS_EXTERN File Stderr;
__CPS_EXTERN File Stdin;

#endif