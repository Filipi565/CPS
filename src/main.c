#include <cps/allocator.h>
#include <stdlib/cpsio.h>
#include <cps/string.h>
#include <cps/array.h>
#include <string.h>
#include <stdint.h>
#include <stdio.h>

int_t Main(Array argv);

File Stdout;
File Stderr;
File Stdin;

int main(int argc, char *argv[])
{
    Array array;
    array.lenght = argc;

    // String *string_memory = (String *)CPSALLOC(argc*sizeof(String));

    // if (string_memory == NULL)
    // {
    //     fprintf(stderr, "MemoryError\n");
    //     return -1;
    // }

    // for (int i = 0; i < argc; i++)
    // {
    //     string_memory[i] = argv[i];
    // }

    // array.buffer = string_memory;
    array.buffer = argv;

    Stdout.file = stdout;
    Stderr.file = stderr;
    Stdin.file = stdin;

    int_t result = Main(array);

    return (int)result;
}