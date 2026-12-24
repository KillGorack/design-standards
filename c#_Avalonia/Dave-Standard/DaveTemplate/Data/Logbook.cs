using System.Collections.ObjectModel;
using System.ComponentModel;
using System.IO;
using System.Runtime.CompilerServices;
using System.Text.Json;

namespace DaveTemplate.Data;

/// <summary>Sample data for the Logbook template: logs with timestamped entries, saved as JSON.
/// Replace with your app's data.</summary>
public sealed class Log : INotifyPropertyChanged
{
    private string _title = "";
    private string _description = "";

    public string Title { get => _title; set { _title = value; Changed(); } }
    public string Description { get => _description; set { _description = value; Changed(); } }
    public ObservableCollection<Entry> Entries { get; set; } = new();

    public event PropertyChangedEventHandler? PropertyChanged;
    private void Changed([CallerMemberName] string? n = null) => PropertyChanged?.Invoke(this, new(n));
}

public sealed class Entry
{
    public DateTime At { get; set; } = DateTime.Now;
    public string Text { get; set; } = "";
}

public static class LogStore
{
    public static List<Log> Load(string file)
    {
        try
        {
            return JsonSerializer.Deserialize<List<Log>>(File.ReadAllText(file)) ?? Sample();
        }
        catch
        {
            return Sample();
        }
    }

    public static void Save(string file, IEnumerable<Log> logs)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(file)!);
        File.WriteAllText(file, JsonSerializer.Serialize(logs, new JsonSerializerOptions { WriteIndented = true }));
    }

    private static List<Log> Sample() =>
    [
        new()
        {
            Title = "Welcome", Description = "A sample log. Delete it any time.",
            Entries =
            {
                new() { Text = "Type below and press Enter to add an entry." },
                new() { Text = "Right-click a log in the sidebar to rename or export it.\nClick its trash can twice to delete it." },
            },
        },
    ];
}
