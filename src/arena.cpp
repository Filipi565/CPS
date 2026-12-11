// #include <cps/allocator.h>
// #include <cps/arena.hpp>
// // #include <functional>
// // #include "arena.h"

// struct Arena
// {
//     size_t offset;
//     size_t capacity;
//     char pointer[0];
// };

// template <typename T1, typename T2>
// static inline auto max(T1 first, T2 last)
// {
//     return first > last ? first : last;
// }

// __CPSARENA::__CPSARENA(size_t size)
// {
//     size_t capacity = max(size, 16);
//     Arena *arena = (Arena *)CPSALLOC(sizeof(Arena) + capacity);

//     if (arena == nullptr)
//     {
//         throw std::bad_alloc();
//     }

//     arena->capacity = capacity;
//     arena->offset = 0;

//     m_ptr = arena;
// }

// __CPSARENA::~__CPSARENA()
// {
//     CPSFREE(m_ptr);
// }

// void *__CPSARENA::NewRaw(size_t size)
// {
//     Arena *arena = (Arena *)m_ptr;

//     if (arena->offset + size >= arena->capacity)
//     {
//         return nullptr;
//     }

//     void *ptr = &(arena->pointer[arena->offset]);
//     arena->offset += size;
//     return ptr;
// }
