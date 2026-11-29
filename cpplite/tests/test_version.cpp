#include "doctest.h"
#include "cpplite/version.hpp"

#include <string>

TEST_CASE("version is reported") {
    CHECK(std::string(cpplite::version()) == cpplite::kVersion);
}
