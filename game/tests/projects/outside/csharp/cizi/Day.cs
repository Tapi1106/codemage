#nullable enable
namespace Clubroom;

/// <summary>Minutes from midnight. The end minute does not belong to the slot.</summary>
public sealed record Slot
{
    public Slot(int start, int end)
    {
        if (start < 0 || start >= end || end > Schedule.EndOfDay)
        {
            throw new ArgumentException("Invalid interval");
        }

        Start = start;
        End = end;
    }

    public int Start { get; }

    public int End { get; }

    public int Duration => End - Start;

    public bool Overlaps(Slot other)
    {
        return Start < other.End && other.Start < End;
    }

    public override string ToString()
    {
        return $"{Start} {End}";
    }
}

public sealed record Booking(string Id, Slot Slot)
{
    public override string ToString()
    {
        return $"{Id} {Slot}";
    }
}

public sealed class Schedule
{
    public const int EndOfDay = 24 * 60;

    private readonly Dictionary<string, Booking> _byId = new();

    public int Count => _byId.Count;

    public IReadOnlyList<Booking> Ordered()
    {
        return _byId.Values.OrderBy(booking => booking.Slot.Start).ToList();
    }

    public bool IsAvailable(Slot slot, string? skip = null)
    {
        foreach (var booking in _byId.Values)
        {
            if (booking.Id != skip && slot.Overlaps(booking.Slot))
            {
                return false;
            }
        }

        return true;
    }

    public string Reserve(string id, Slot slot)
    {
        if (_byId.ContainsKey(id))
        {
            return "duplicita";
        }

        if (!IsAvailable(slot))
        {
            return "obsazeno";
        }

        _byId[id] = new Booking(id, slot);
        return "ok";
    }

    public string Cancel(string id)
    {
        return _byId.Remove(id) ? "ok" : "neznam";
    }

    public Booking? Lookup(string id)
    {
        return _byId.TryGetValue(id, out var booking) ? booking : null;
    }

    // Only positive gaps are valid slots.
    public IEnumerable<Slot> Gaps()
    {
        var cursor = 0;
        foreach (var booking in Ordered())
        {
            if (cursor < booking.Slot.Start)
            {
                yield return new Slot(cursor, booking.Slot.Start);
            }

            cursor = booking.Slot.End;
        }

        if (cursor < EndOfDay)
        {
            yield return new Slot(cursor, EndOfDay);
        }
    }

    public Slot? FirstGap(int minutes)
    {
        var gap = Gaps().FirstOrDefault(slot => slot.Duration >= minutes);
        return gap is null ? null : new Slot(gap.Start, gap.Start + minutes);
    }

    public Slot? LongestGap()
    {
        Slot? best = null;
        foreach (var slot in Gaps())
        {
            if (best is null || slot.Duration > best.Duration)
            {
                best = slot;
            }
        }

        return best;
    }

    public IEnumerable<Booking> Between(Slot slot)
    {
        return Ordered().Where(booking => slot.Overlaps(booking.Slot));
    }

    public Booking? At(int minute)
    {
        if (minute >= EndOfDay)
        {
            throw new ArgumentException("Invalid minute", nameof(minute));
        }

        return Ordered().FirstOrDefault(booking =>
            booking.Slot.Start <= minute && minute < booking.Slot.End);
    }

    // BEGIN CHANGE
    public string Move(string id, Slot slot)
    {
        if (!_byId.ContainsKey(id))
        {
            return "neznam";
        }

        if (!IsAvailable(slot, id))
        {
            return "obsazeno";
        }

        _byId[id] = new Booking(id, slot);
        return "ok";
    }

    public int TotalMinutes()
    {
        return _byId.Values.Sum(booking => booking.Slot.Duration);
    }
    // END CHANGE
}
