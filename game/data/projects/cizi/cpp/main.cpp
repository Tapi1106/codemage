#include "commands.hpp"

#include <iostream>

int main() {
    Commands commands;
    for (std::string line; std::getline(std::cin, line);) {
        if (line == "konec") break;
        auto reply = commands.execute(line);
        if (!reply.empty()) std::cout << reply << '\n';
    }
}
