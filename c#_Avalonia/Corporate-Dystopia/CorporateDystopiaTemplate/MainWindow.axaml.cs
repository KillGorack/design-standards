using System.Windows.Input;
using Avalonia;
using Avalonia.Controls;
using Avalonia.Controls.ApplicationLifetimes;
using Avalonia.Controls.Shapes;
using Avalonia.Input;
using Avalonia.Interactivity;
using Avalonia.Threading;
using CorporateDystopiaTemplate.Pages;
using CorporateDystopiaTemplate.Theme;

namespace CorporateDystopiaTemplate;

/// <summary>A page shown in the content area. Implement to refresh data each time it's shown.</summary>
public interface IPage
{
    void OnShow();
}

public record PageDef(string Key, string Label, string Icon, Func<Control> Create);
public record SectionDef(string Key, string Label, PageDef[] Pages);

public partial class MainWindow : Window
{
    // ======================= APP CONFIG — edit these =======================
    public const string AppName = "Product name";
    public const string AppTagline = "Manager tools for planning, records, and reviews";
    public static readonly bool ShowLauncher = true;

    /// <summary>Top nav = sections; side nav = pages inside the current section.</summary>
    public static readonly SectionDef[] Sections =
    [
        new("overview", "Overview", [new("dashboard", "Dashboard", Icons.Home, () => new DashboardPage())]),
        new("records", "Records", [
            new("form", "New record", Icons.Edit, () => new FormPage()),
            new("table", "All records", Icons.Table, () => new TablePage()),
        ]),
        new("people", "People", [new("directory", "Directory", Icons.People, () => new DirectoryPage())]),
        new("settings", "Settings", [new("appearance", "Appearance", Icons.Settings, () => new SettingsPage())]),
    ];
    // =======================================================================

    public static MainWindow Shell =>
        (MainWindow)((IClassicDesktopStyleApplicationLifetime)Application.Current!.ApplicationLifetime!).MainWindow!;

    private readonly Dictionary<string, Control> _pages = new();
    private readonly Dictionary<string, RadioButton> _topNav = new();
    private string _section = "";
    private bool _navigating;

    public MainWindow()
    {
        InitializeComponent();
        Title = ProductName.Text = LauncherTitle.Text = AppName;
        LauncherTagline.Text = AppTagline;

        foreach (var s in Sections)
        {
            var rb = new RadioButton { Content = s.Label, Tag = s.Key };
            rb.Classes.Add("topnav");
            rb.IsCheckedChanged += (_, _) => { if (rb.IsChecked == true && !_navigating) Go(s.Key); };
            TopNav.Children.Add(rb);
            _topNav[s.Key] = rb;
        }

        var clock = new DispatcherTimer { Interval = TimeSpan.FromSeconds(15) };
        clock.Tick += (_, _) => UpdateClock();
        clock.Start();
        UpdateClock();

        HomeButton.IsVisible = ShowLauncher;
        if (ShowLauncher) Home();
        else { LauncherPanel.IsVisible = false; Go(Sections[0].Key); }

        KeyBindings.Add(new KeyBinding { Gesture = new KeyGesture(Key.Q, KeyModifiers.Control), Command = new RelayCommand(Close) });
        Opened += (_, _) => Dev.Snapshot.RunIfRequested(this);
    }

    // ----------------------------- navigation -----------------------------
    public void Home() => LauncherPanel.IsVisible = true;

    public void Go(string sectionKey, string? pageKey = null)
    {
        LauncherPanel.IsVisible = false;
        var section = Sections.First(s => s.Key == sectionKey);
        if (_section != sectionKey)
        {
            _section = sectionKey;
            _navigating = true;                    // checking the top-nav item would re-enter Go()
            _topNav[sectionKey].IsChecked = true;
            _navigating = false;
            SideNav.Children.Clear();
            foreach (var p in section.Pages)
            {
                var rb = new RadioButton { Content = p.Label, Tag = p.Icon, DataContext = p };
                rb.Classes.Add("sidenav");
                rb.IsCheckedChanged += (_, _) => { if (rb.IsChecked == true) ShowPage(p); };
                SideNav.Children.Add(rb);
            }
        }
        var target = pageKey ?? section.Pages[0].Key;
        var item = SideNav.Children.OfType<RadioButton>().First(r => ((PageDef)r.DataContext!).Key == target);
        if (item.IsChecked == true) ShowPage(section.Pages.First(p => p.Key == target));
        else item.IsChecked = true;
    }

    private void ShowPage(PageDef p)
    {
        if (!_pages.TryGetValue(p.Key, out var page))
            _pages[p.Key] = page = p.Create();
        PageHost.Content = page;
        (page as IPage)?.OnShow();
    }

    // ------------------------------ feedback ------------------------------
    /// <summary>level: success | info | warning | danger</summary>
    public void Status(string message, string level = "success")
    {
        StatusText.Text = message;
        StatusDot[!Shape.FillProperty] = StatusDot.GetResourceObservable(char.ToUpper(level[0]) + level[1..] + "Brush").ToBinding();
    }

    private void UpdateClock() => ClockText.Text = DateTime.Now.ToString("ddd MM/dd/yyyy  h:mm tt");

    // ------------------------------ handlers ------------------------------
    private void Home_Click(object? sender, RoutedEventArgs e) => Home();
    private void Bell_Click(object? sender, RoutedEventArgs e) => Status("No new notifications", "info");
    private void Theme_Click(object? sender, RoutedEventArgs e) => ThemeManager.Toggle();
    private void Help_Click(object? sender, RoutedEventArgs e) => Status("Help: contact the tool owner", "info");
    private void Tile_Click(object? sender, RoutedEventArgs e) => Go((string)((Button)sender!).Tag!);
    private void Exit_Click(object? sender, RoutedEventArgs e) => Close();
}

/// <summary>Minimal ICommand for key bindings.</summary>
public sealed class RelayCommand(Action run) : ICommand
{
    public event EventHandler? CanExecuteChanged { add { } remove { } }
    public bool CanExecute(object? parameter) => true;
    public void Execute(object? parameter) => run();
}
