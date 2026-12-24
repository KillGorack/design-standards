using System.Globalization;
using Avalonia.Controls;
using Avalonia.Interactivity;
using CorporateDystopiaTemplate.Data;

namespace CorporateDystopiaTemplate.Pages;

public partial class FormPage : UserControl
{
    public FormPage()
    {
        InitializeComponent();
        Plant.ItemsSource = SampleData.Plants;
        Plant.SelectedIndex = 0;
    }

    private void Save_Click(object? sender, RoutedEventArgs e)
    {
        var errors = new List<string>();
        var nameOk = !string.IsNullOrWhiteSpace(NameBox.Text);
        NameBox.Classes.Set("invalid", !nameOk);
        if (!nameOk) errors.Add("Name is required.");

        var dueOk = DateTime.TryParseExact((Due.Text ?? "").Trim(), "MM/dd/yyyy", CultureInfo.InvariantCulture,
                                           DateTimeStyles.None, out var due);
        Due.Classes.Set("invalid", !dueOk);
        if (!dueOk) errors.Add("Due date must be MM/DD/YYYY.");

        if (errors.Count > 0)
        {
            Error.Text = string.Join("  ", errors);
            MainWindow.Shell.Status("Please fix the highlighted fields", "danger");
            return;
        }

        var rec = new RecordItem
        {
            Id = $"R-{Random.Shared.Next(2000, 9999)}", Name = NameBox.Text!.Trim(),
            Plant = (string)Plant.SelectedItem!, Status = "Open", Qty = (int)Qty.Value, Due = due,
        };
        SampleData.Records.Insert(0, rec);
        MainWindow.Shell.Status($"Saved {rec.Id} for {rec.Name}");
        Clear();
    }

    private void Clear_Click(object? sender, RoutedEventArgs e) => Clear();

    private void Clear()
    {
        foreach (var t in new[] { NameBox, Email, Due, Note })
        {
            t.Text = "";
            t.Classes.Set("invalid", false);
        }
        Qty.Value = 5;
        PrioMed.IsChecked = true;
        Error.Text = "";
    }
}
