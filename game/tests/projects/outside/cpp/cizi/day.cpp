#include "day.hpp"

#include <algorithm>
#include <stdexcept>

Slot::Slot(int start, int end) : start(start), end(end) {
    if (start < 0 || start >= end || end > end_of_day) {
        throw std::invalid_argument("invalid interval");
    }
}

int Slot::duration() const {
    return end - start;
}

bool Slot::overlaps(const Slot& other) const {
    return start < other.end && other.start < end;
}

std::string Slot::text() const {
    return std::to_string(start) + " " + std::to_string(end);
}

std::string Booking::text() const {
    return id + " " + slot.text();
}

bool Schedule::available(const Slot& slot, const std::string& skip) const {
    for (const auto& [id, existing] : by_id) {
        if (id != skip && existing.overlaps(slot)) return false;
    }
    return true;
}

std::string Schedule::reserve(const std::string& id, Slot slot) {
    if (by_id.contains(id)) return "duplicita";
    if (!available(slot)) return "obsazeno";
    by_id.emplace(id, slot);
    return "ok";
}

std::string Schedule::cancel(const std::string& id) {
    return by_id.erase(id) == 1 ? "ok" : "neznam";
}

std::optional<Booking> Schedule::lookup(const std::string& id) const {
    auto entry = by_id.find(id);
    if (entry == by_id.end()) return std::nullopt;
    return Booking{id, entry->second};
}

std::vector<Booking> Schedule::ordered() const {
    std::vector<Booking> result;
    for (const auto& [id, slot] : by_id) {
        result.push_back({id, slot});
    }
    std::sort(result.begin(), result.end(), [](const Booking& a, const Booking& b) {
        return a.slot.start < b.slot.start;
    });
    return result;
}

std::size_t Schedule::count() const {
    return by_id.size();
}

std::vector<Slot> Schedule::gaps() const {
    std::vector<Slot> result;
    int cursor = 0;
    for (const auto& entry : ordered()) {
        if (cursor < entry.slot.start) {
            result.emplace_back(cursor, entry.slot.start);
        }
        cursor = entry.slot.end;
    }
    if (cursor < end_of_day) result.emplace_back(cursor, end_of_day);
    return result;
}

std::optional<Slot> Schedule::first_gap(int minutes) const {
    for (const auto& gap : gaps()) {
        if (gap.duration() >= minutes) return Slot(gap.start, gap.start + minutes);
    }
    return std::nullopt;
}

std::optional<Slot> Schedule::longest_gap() const {
    std::optional<Slot> best;
    for (const auto& gap : gaps()) {
        if (!best || gap.duration() > best->duration()) best = gap;
    }
    return best;
}

std::vector<Booking> Schedule::between(Slot slot) const {
    std::vector<Booking> result;
    for (const auto& entry : ordered()) {
        if (entry.slot.overlaps(slot)) result.push_back(entry);
    }
    return result;
}

std::optional<Booking> Schedule::at(int minute) const {
    if (minute < 0 || minute >= end_of_day) {
        throw std::invalid_argument("invalid minute");
    }
    for (const auto& entry : ordered()) {
        if (entry.slot.start <= minute && minute < entry.slot.end) return entry;
    }
    return std::nullopt;
}

// BEGIN CHANGE
std::string Schedule::move(const std::string& id, Slot slot) {
    if (!by_id.contains(id)) return "neznam";
    if (!available(slot, id)) return "obsazeno";
    by_id.at(id) = slot;
    return "ok";
}

int Schedule::total() const {
    int result = 0;
    for (const auto& [id, slot] : by_id) result += slot.duration();
    return result;
}
// END CHANGE
