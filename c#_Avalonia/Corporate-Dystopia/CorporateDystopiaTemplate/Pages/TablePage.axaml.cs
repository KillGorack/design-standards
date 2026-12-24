using Avalonia.Collections;
using Avalonia.Controls;
using Avalonia.Interactivity;
using CorporateDystopiaTemplate.Data;
using CorporateDystopiaTemplate.Views;

namespace CorporateDystopiaTemplate.Pages;

public partial class TablePage : UserControl, IPage
{
    private const string AllStatuses = "All statuses";
    private readonly DataGridCollectionView _view;

    public TablePage()
    {
        InitializeComponent();
        StatusFilter.ItemsSource = new[] { AllStatuses }.Concat(SampleData.Statuses).ToList();
        StatusFilter.SelectedIndex = 0;
        _view = new DataGridCollectionView(SampleData.Records) { Filter = Matches };
        Grid.ItemsSource = _view;
        Search.TextChanged += (_, _) => Refresh();
        StatusFilter.SelectionChanged += (_, _) => Refresh();
    }

    public void OnShow() => Refresh();

    private bool Matches(object o)
    {
        var r = (RecordItem)o;
        var q = (Search.Text ?? "").Trim();
        var f = StatusFilter.SelectedItem as string ?? AllStatuses;
        return (q.Length == 0 || r.Name.Contains(q, StringComparison.OrdinalIgnoreCase)
                              || r.Id.Contains(q, StringComparison.OrdinalIgnoreCase))
               && (f == AllStatuses || r.Status == f);
    }

    private void Refresh()
    {
        _view.Refresh();
        Count.Text = $"{_view.Count} of {SampleData.Records.Count} records";
    }

    private async void Delete_Click(object? sender, RoutedEventArgs e)
    {
        var rec = (RecordItem)((Control)sender!).DataContext!;
        if (!await ConfirmDialog.Ask("Delete record?",
                                     $"{rec.Id} ({rec.Name}) will be removed. This cannot be undone.", "Delete", danger: true))
            return;
        SampleData.Records.Remove(rec);
        Refresh();
        MainWindow.Shell.Status($"Deleted {rec.Id}", "warning");
    }
}
