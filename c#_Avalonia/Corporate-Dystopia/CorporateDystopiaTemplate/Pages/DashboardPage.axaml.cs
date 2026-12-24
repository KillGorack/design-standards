using Avalonia;
using Avalonia.Controls;
using Avalonia.Controls.Shapes;
using Avalonia.Interactivity;
using Avalonia.Media;
using Avalonia.Threading;

namespace CorporateDystopiaTemplate.Pages;

public partial class DashboardPage : UserControl
{
    // Chart series order = brand palette CHART_SERIES (same as Python template)
    private static readonly string[] Series =
        ["BrandCongressBlue", "BrandYellowOrange", "BrandCornflower", "BrandTerracotta", "BrandViola", "BrandBoulder"];

    private readonly (string Label, int Value)[] _data =
        [("PLT-A", 42), ("PLT-B", 31), ("PLT-C", 27), ("PLT-D", 18), ("PLT-E", 10)];

    private readonly DispatcherTimer _job = new() { Interval = TimeSpan.FromMilliseconds(80) };
    private readonly Random _rnd = new();

    public DashboardPage()
    {
        InitializeComponent();
        Activity.ItemsSource = Enumerable.Range(0, 5).Select(i => $"Request #{1040 + i} approved by line manager").ToList();
        _job.Tick += (_, _) => TickJob();
        Chart.SizeChanged += (_, _) => DrawChart();
    }

    /// <summary>Simple bar chart. Text colors use resource bindings so they follow theme switches.</summary>
    private void DrawChart()
    {
        Chart.Children.Clear();
        double w = Chart.Bounds.Width, h = Chart.Bounds.Height, top = 18, bottom = 26;
        if (w < 50) return;
        var peak = _data.Max(d => d.Value);
        var slot = w / _data.Length;
        var bw = Math.Min(48, slot * 0.6);

        var axis = new Line { StartPoint = new Point(0, h - bottom), EndPoint = new Point(w, h - bottom), StrokeThickness = 1 };
        axis[!Shape.StrokeProperty] = axis.GetResourceObservable("LineBrush").ToBinding();
        Chart.Children.Add(axis);

        for (var i = 0; i < _data.Length; i++)
        {
            var (label, value) = _data[i];
            var barH = (h - top - bottom) * value / peak;
            var x = slot * i + (slot - bw) / 2;
            var color = Application.Current!.FindResource(Series[i % Series.Length]) is Color c ? c : Colors.Gray;
            var bar = new Rectangle { Width = bw, Height = barH, Fill = new SolidColorBrush(color) };
            Canvas.SetLeft(bar, x);
            Canvas.SetTop(bar, h - bottom - barH);
            Chart.Children.Add(bar);
            AddText(value.ToString(), x, h - bottom - barH - 16, bw, "TextWeakBrush");
            AddText(label, x - 10, h - bottom + 6, bw + 20, "TextWeakerBrush");
        }
    }

    private void AddText(string text, double x, double y, double width, string brushKey)
    {
        var t = new TextBlock { Text = text, FontSize = 11, Width = width, TextAlignment = TextAlignment.Center };
        t[!TextBlock.ForegroundProperty] = t.GetResourceObservable(brushKey).ToBinding();
        Canvas.SetLeft(t, x);
        Canvas.SetTop(t, y);
        Chart.Children.Add(t);
    }

    private void Run_Click(object? sender, RoutedEventArgs e)
    {
        JobBar.Value = 0;
        MainWindow.Shell.Status("Export running…", "info");
        _job.Start();
    }

    private void TickJob()
    {
        JobBar.Value = Math.Min(1, JobBar.Value + _rnd.NextDouble() * 0.06 + 0.03);
        JobText.Text = $"{JobBar.Value:P0} complete";
        if (JobBar.Value < 1) return;
        _job.Stop();
        MainWindow.Shell.Status("Export finished");
    }

    private void Reset_Click(object? sender, RoutedEventArgs e)
    {
        _job.Stop();
        JobBar.Value = 0;
        JobText.Text = "Idle";
        MainWindow.Shell.Status("Ready");
    }

    private void NewRecord_Click(object? sender, RoutedEventArgs e) => MainWindow.Shell.Go("records", "form");
    private void CloseBanner_Click(object? sender, RoutedEventArgs e) => Banner.IsVisible = false;
}
