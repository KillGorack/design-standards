using System.Collections.ObjectModel;
using System.ComponentModel;
using System.Runtime.CompilerServices;

namespace CorporateDystopiaTemplate.Data;

/// <summary>In-memory sample data. Replace with EF Core / your real data source.</summary>
public static class SampleData
{
    public static readonly string[] Plants = ["PLT-A", "PLT-B", "PLT-C", "PLT-D"];
    public static readonly string[] Statuses = ["Open", "In progress", "Done", "Blocked"];

    public static ObservableCollection<RecordItem> Records { get; } = MakeRecords();
    public static ObservableCollection<Person> People { get; } = MakePeople();

    private static ObservableCollection<RecordItem> MakeRecords()
    {
        var rnd = new Random(7);
        string[] names = ["Alex Kim", "Sam Lee", "Jordan Diaz", "Taylor Brooks", "Chris Novak", "Pat Rivera"];
        return new(Enumerable.Range(0, 40).Select(i => new RecordItem
        {
            Id = $"R-{1000 + i}",
            Name = names[rnd.Next(names.Length)],
            Plant = Plants[rnd.Next(Plants.Length)],
            Status = Statuses[rnd.Next(Statuses.Length)],
            Qty = rnd.Next(1, 41),
            Due = DateTime.Today.AddDays(rnd.Next(-5, 31)),
        }));
    }

    private static ObservableCollection<Person> MakePeople()
    {
        string[] first = ["Alex", "Sam", "Jordan", "Taylor", "Chris", "Pat", "Morgan", "Casey", "Riley", "Drew"];
        string[] last = ["Kim", "Lee", "Diaz", "Brooks", "Novak", "Rivera", "Patel", "Schmidt", "Okafor", "Lund"];
        string[] depts = ["Assembly", "Logistics", "Quality", "IT"];
        return new(first.Select((f, i) => new Person
        {
            Number = $"{40100 + i}", First = f, Last = last[i], Position = "Specialist",
            Department = depts[i % depts.Length], Email = $"{f.ToLower()}.{last[i].ToLower()}@example.com",
            Archived = i % 7 == 6,
        }));
    }
}

public sealed class RecordItem
{
    public string Id { get; set; } = "";
    public string Name { get; set; } = "";
    public string Plant { get; set; } = "";
    public string Status { get; set; } = "Open";
    public int Qty { get; set; }
    public DateTime Due { get; set; }

    /// <summary>Tag kind for the status column (ui:TagKind.Kind).</summary>
    public string StatusTag => Status switch
    {
        "Done" => "success", "In progress" => "warning", "Blocked" => "danger", _ => "info",
    };
}

public sealed class Person : INotifyPropertyChanged
{
    private string _number = "", _first = "", _last = "", _position = "", _department = "", _email = "";
    private bool _archived;

    public string Number { get => _number; set => Set(ref _number, value); }
    public string First { get => _first; set => Set(ref _first, value, nameof(DisplayName)); }
    public string Last { get => _last; set => Set(ref _last, value, nameof(DisplayName)); }
    public string Position { get => _position; set => Set(ref _position, value); }
    public string Department { get => _department; set => Set(ref _department, value); }
    public string Email { get => _email; set => Set(ref _email, value); }
    public bool Archived { get => _archived; set => Set(ref _archived, value, nameof(DisplayName)); }

    public string DisplayName => $"{Last}, {First}" + (Archived ? "   (archived)" : "");

    public event PropertyChangedEventHandler? PropertyChanged;

    private void Set<T>(ref T field, T value, string? also = null, [CallerMemberName] string? name = null)
    {
        if (EqualityComparer<T>.Default.Equals(field, value)) return;
        field = value;
        PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(name));
        if (also != null) PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(also));
    }
}
