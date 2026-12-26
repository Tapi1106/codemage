#include "commands.hpp"

#include <algorithm>
#include <charconv>
#include <cctype>
#include <sstream>
#include <stdexcept>

namespace {
int number(const std::string& token) {
    int value;
    auto end = token.data() + token.size();
    auto result = std::from_chars(token.data(), end, value);
    if (result.ec != std::errc{} || result.ptr != end || token.front() == '-') {
        throw std::invalid_argument("expected nonnegative integer");
    }
    return value;
}

const std::string& identifier(const std::string& token) {
    auto valid = [](unsigned char ch) { return std::isalnum(ch); };
    if (!std::all_of(token.begin(), token.end(), valid)) {
        throw std::invalid_argument("bad identifier");
    }
    return token;
}

template <class T>
std::string listing(const std::vector<T>& items) {
    if (items.empty()) return "prazdno";
    std::string result;
    for (const auto& item : items) {
        if (!result.empty()) result += '\n';
        result += item.text();
    }
    return result;
}

const std::map<std::string, std::size_t> arity = {
    {"pridej", 3}, {"zrus", 1}, {"najdi", 1}, {"vypis", 0},
    {"volno", 2}, {"mezery", 0}, {"prvni", 1}, {"nejdelsi", 0},
    {"mezi", 2}, {"kdy", 1}, {"pocet", 0}, {"pomoc", 0},
    // BEGIN CHANGE
    {"presun", 3}, {"celkem", 0},
    // END CHANGE
};

std::string help() {
    std::string result;
    for (const auto& [name, count] : arity) {
        if (!result.empty()) result += ' ';
        result += name;
    }
    return result;
}
}  // namespace

std::string Commands::execute(const std::string& line) {
    std::istringstream input(line);
    std::vector<std::string> words;
    for (std::string word; input >> word;) words.push_back(word);
    if (words.empty()) return "";

    const auto& command = words.front();
    if (!arity.contains(command)) return "neznamy prikaz";
    if (words.size() != arity.at(command) + 1) return "chyba";
    try {
        return dispatch(words);
    } catch (const std::invalid_argument&) {
        return "chyba";
    }
}

std::string Commands::dispatch(const std::vector<std::string>& words) {
    const auto& name = words.front();
    auto interval = [&](std::size_t first) {
        return Slot(number(words[first]), number(words[first + 1]));
    };
    if (name == "pridej") return day.reserve(identifier(words[1]), interval(2));
    if (name == "zrus") return day.cancel(identifier(words[1]));
    if (name == "najdi") {
        auto item = day.lookup(identifier(words[1]));
        return item ? item->text() : "neznam";
    }
    if (name == "vypis") return listing(day.ordered());
    if (name == "volno") return day.available(interval(1)) ? "ano" : "ne";
    if (name == "mezery") return listing(day.gaps());
    if (name == "prvni") {
        int length = number(words[1]);
        if (length == 0 || length > end_of_day) return "chyba";
        auto gap = day.first_gap(length);
        return gap ? gap->text() : "obsazeno";
    }
    if (name == "nejdelsi") {
        auto gap = day.longest_gap();
        return gap ? gap->text() : "obsazeno";
    }
    if (name == "mezi") return listing(day.between(interval(1)));
    if (name == "kdy") {
        auto item = day.at(number(words[1]));
        return item ? item->id : "volno";
    }
    if (name == "pocet") return std::to_string(day.count());
    // BEGIN CHANGE
    if (name == "presun") return day.move(identifier(words[1]), interval(2));
    if (name == "celkem") return std::to_string(day.total());
    // END CHANGE
    return help();
}
