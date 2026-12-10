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

    String *string_memory = (String *)CPSALLOC(argc*sizeof(String));

    if (string_memory == NULL)
    {
        fprintf(stderr, "MemoryError\n");
        return -1;
    }

    for (int i = 0; i < argc; i++)
    {
        size_t lenght = strlen(argv[i]);
        string_memory->buffer = argv[i];
        string_memory->lenght = lenght;
        string_memory->capacity = -1;
    }

    array.buffer = string_memory;

    Stdout.file = stdout;
    Stderr.file = stderr;
    Stdin.file = stdin;

    int_t result = Main(array);

    return (int)result;
}