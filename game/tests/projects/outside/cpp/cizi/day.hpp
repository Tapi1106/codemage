#pragma once

#include <map>
#include <optional>
#include <string>
#include <vector>

constexpr int end_of_day = 24 * 60;

struct Slot {
    int start;
    int end;

    Slot(int start, int end);
    int duration() const;
    bool overlaps(const Slot& other) const;
    std::string text() const;
};

struct Booking {
    std::string id;
    Slot slot;

    std::string text() const;
};

class Schedule {
public:
    bool available(const Slot& slot, const std::string& skip = "") const;
    std::string reserve(const std::string& id, Slot slot);
    std::string cancel(const std::string& id);

    std::optional<Booking> lookup(const std::string& id) const;
    std::vector<Booking> ordered() const;
    std::vector<Booking> between(Slot slot) const;
    std::optional<Booking> at(int minute) const;
    std::size_t count() const;

    std::vector<Slot> gaps() const;
    std::optional<Slot> first_gap(int minutes) const;
    std::optional<Slot> longest_gap() const;
    // BEGIN CHANGE
    std::string move(const std::string& id, Slot slot);
    int total() const;
    // END CHANGE

private:
    std::map<std::string, Slot> by_id;
};
