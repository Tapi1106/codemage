// Compile as a separate test executable in a clean temporary folder.
#define main run_expenses
#include "main.cpp"
#undef main
#include <cassert>
#include <sstream>

int main() {
    std::istringstream input("pridej vlak 9\ncelkem\npridej vlak 0\nsoucet vlak\n");
    std::ostringstream result;
    auto in = std::cin.rdbuf(input.rdbuf());
    auto out = std::cout.rdbuf(result.rdbuf());
    run_expenses();
    std::cin.rdbuf(in);
    std::cout.rdbuf(out);
    assert(result.str() == "9\nchyba\n9\n");
}
