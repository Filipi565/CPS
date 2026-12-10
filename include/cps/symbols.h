#if !defined(__CPS_BEGIN_CLASS) || !defined(__CPS_END_CLASS)
    #undef __CPS_BEGIN_CLASS
    #undef __CPS_END_CLASS

    #if defined(__cplusplus)
        #define __CPS_BEGIN_CLASS(name) class name
        #define __CPS_END_CLASS(name)
    #else
        #define __CPS_BEGIN_CLASS(name) typedef struct name
        #define __CPS_END_CLASS(name) name
    #endif
#endif

#if !defined(__CPS_GENERIC)
    #if defined(__cplusplus)
        #define __CPS_GENERIC(typename) typename
    #else
        #define __CPS_GENERIC(typename) void
    #endif 
#endif