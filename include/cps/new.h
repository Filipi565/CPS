#ifndef _CPS_NEW_H_
#define _CPS_NEW_H_

#include "string.h"

String __CPSNewString(const char *obj);
void __CPSFreeString(String &ref);

#endif