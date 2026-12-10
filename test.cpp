#include <cps.hpp>
#include <stdlib/exceptions.h>
#include <stdlib/cpsio.h>

extern "C"
int_t Main(Array<String> argv)
{
    String text = "Hello, World!";
    Stdout.WriteLine(text);
    return 0;
}
