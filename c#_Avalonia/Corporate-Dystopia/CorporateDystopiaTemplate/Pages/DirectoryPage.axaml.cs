using Avalonia.Controls;
using Avalonia.Interactivity;
using CorporateDystopiaTemplate.Data;
using CorporateDystopiaTemplate.Views;

namespace CorporateDystopiaTemplate.Pages;

public partial class DirectoryPage : UserControl, IPage
{
    private Person? _selected;

    private (TextBox Box, bool Required)[] Fields =>
        [(Number, true), (First, true), (Last, true), (Position, false), (Department, false), (Email, false)];

    public DirectoryPage()
    {
        InitializeComponent();
        Search.TextChanged += (_, _) => Refresh();
        ShowArchived.IsCheckedChanged += (_, _) => Refresh();
        List.SelectionChanged += (_, _) => { if (List.SelectedItem is Person p) Select(p); };
        Refresh();
        NewPerson();
    }

    public void OnShow() => Refresh();

    /// <summary>Filtered, sorted list; keeps the selection when the selected person is still shown.</summary>
    private void Refresh()
    {
        var q = (Search.Text ?? "").Trim();
        var shown = SampleData.People
            .Where(p => (!p.Archived || ShowArchived.IsChecked == true)
                        && (q.Length == 0 || p.DisplayName.Contains(q, StringComparison.OrdinalIgnoreCase) || p.Number.Contains(q)))
            .OrderBy(p => p.Last).ToList();
        var keep = _selected;
        List.SelectedItem = null;
        List.ItemsSource = shown;
        if (keep is not null && shown.Contains(keep)) List.SelectedItem = keep;
    }

    private void Select(Person p)
    {
        _selected = p;
        (Number.Text, First.Text, Last.Text, Position.Text, Department.Text, Email.Text) =
            (p.Number, p.First, p.Last, p.Position, p.Department, p.Email);
        foreach (var (box, _) in Fields) box.Classes.Set("invalid", false);
        DetailTitle.Text = $"{p.First} {p.Last}";
        SaveButton.Content = "Update";
        ArchiveButton.Content = p.Archived ? "Restore" : "Archive";
        ArchiveButton.IsEnabled = DeleteButton.IsEnabled = true;
    }

    private void NewPerson()
    {
        _selected = null;
        List.SelectedItem = null;
        foreach (var (box, _) in Fields) { box.Text = ""; box.Classes.Set("invalid", false); }
        DetailTitle.Text = "New person";
        SaveButton.Content = "Add";
        ArchiveButton.Content = "Archive";
        ArchiveButton.IsEnabled = DeleteButton.IsEnabled = false;
    }

    private void New_Click(object? sender, RoutedEventArgs e) => NewPerson();

    private void Save_Click(object? sender, RoutedEventArgs e)
    {
        var missing = false;
        foreach (var (box, req) in Fields)
        {
            var bad = req && string.IsNullOrWhiteSpace(box.Text);
            box.Classes.Set("invalid", bad);
            missing |= bad;
        }
        if (missing)
        {
            MainWindow.Shell.Status("Fill in the required fields", "danger");
            return;
        }
        var adding = _selected is null;
        var p = _selected ?? new Person();
        static string T(TextBox b) => (b.Text ?? "").Trim();
        (p.Number, p.First, p.Last, p.Position, p.Department, p.Email) =
            (T(Number), T(First), T(Last), T(Position), T(Department), T(Email));
        if (adding) SampleData.People.Add(p);
        _selected = p;
        Refresh();
        Select(p);
        MainWindow.Shell.Status($"{(adding ? "Added" : "Updated")} {p.First} {p.Last}");
    }

    private void Archive_Click(object? sender, RoutedEventArgs e)
    {
        if (_selected is not { } p) return;
        p.Archived = !p.Archived;
        MainWindow.Shell.Status($"{(p.Archived ? "Archived" : "Restored")} {p.First}", "warning");
        Refresh();
        Select(p);
    }

    private async void Delete_Click(object? sender, RoutedEventArgs e)
    {
        if (_selected is not { } p) return;
        if (!await ConfirmDialog.Ask("Delete person?", $"{p.First} {p.Last} will be permanently removed.", "Delete", danger: true))
            return;
        SampleData.People.Remove(p);
        MainWindow.Shell.Status($"Deleted {p.First} {p.Last}", "warning");
        NewPerson();
        Refresh();
    }
}
