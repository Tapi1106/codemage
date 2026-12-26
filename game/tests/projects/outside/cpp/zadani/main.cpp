#include <fstream>
#include <iostream>
#include <map>
#include <string>

int main() {
    std::map<std::string, long long> sums;
    long long total = 0, amount;
    std::string key, command;
    std::ifstream saved("expenses.txt");
    while (saved >> key >> amount) {
        sums[key] += amount;
        total += amount;
    }
    saved.close();
    std::ofstream out("expenses.txt", std::ios::app);
    while (std::cin >> command) {
        if (command == "pridej") {
            std::cin >> key >> amount;
            if (amount <= 0) {
                std::cout << "chyba\n";
                continue;
            }
            sums[key] += amount;
            total += amount;
            out << key << ' ' << amount << '\n';
        } else if (command == "soucet") {
            std::cin >> key;
            std::cout << sums[key] << '\n';
        } else if (command == "celkem") {
            std::cout << total << '\n';
        }
    }
    return 0;
}
