#pragma once

#include "day.hpp"

class Commands {
public:
    std::string execute(const std::string& line);

private:
    Schedule day;
    std::string dispatch(const std::vector<std::string>& words);
};
