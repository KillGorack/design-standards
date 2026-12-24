using System.Windows.Input;
using Avalonia;
using Avalonia.Controls;
using Avalonia.Input;
using Avalonia.Input.Platform;
using Avalonia.Interactivity;
using Avalonia.Platform.Storage;
using Avalonia.Threading;
using DaveTemplate.Data;
using DaveTemplate.Theme;

namespace DaveTemplate;

/// <summary>One entry as shown in the content panel.</summary>
public record EntryView(Entry Entry, string When, string Text);

public partial class MainWindow : Window
{
    // ======================= APP CONFIG — edit these =======================
    // Also the data folder name (see Settings). Give every app its own, unique name. Two apps sharing
    // a folder overwrite each other's files (the Python template uses "DaveTemplate").
    public const string AppName = "DaveTemplateAvalonia";
    public const string AppTitle = "Logbook";
    // =======================================================================

    public static string DataFolderOverride = "";      // used by --snapshot to keep test data separate

    private readonly Settings _settings;
    private readonly string _dataFile;
    private readonly List<Log> _logs;
    private Log? _current;
    private (Log Log, Button Btn)? _armed;
    private readonly DispatcherTimer _noteTimer = new() { Interval = TimeSpan.FromSeconds(3) };
    private bool _loaded;

    public MainWindow()
    {
        InitializeComponent();
        _settings = new Settings(DataFolderOverride.Length > 0 ? DataFolderOverride : AppName);
        _dataFile = Path.Combine(_settings.Folder, "logs.json");

        ThemeManager.Apply(_settings.Get("theme", "dark") == "dark");
        ThemeManager.SetFontSize(_settings.Get("font_size", ThemeManager.DefaultFontSize));
        UpdateThemeButton();
        SortBox.SelectedIndex = _settings.Get("sort", "Newest first") == "Oldest first" ? 1 : 0;
        SetSidebar(!_settings.Get("sidebar_hidden", false));

        _noteTimer.Tick += (_, _) => { StatusNote.Text = ""; _noteTimer.Stop(); };
        Search.TextChanged += (_, _) => RefreshList();
        Search.KeyDown += (_, e) => { if (e.Key == Key.Escape) { Search.Text = ""; Input.Focus(); } };
        LogList.SelectionChanged += (_, _) => { if (LogList.SelectedItem is Log log && log != _current) Open(log); };
        SortBox.SelectionChanged += (_, _) => Sort_Changed();
        // Tunnel: see Enter before the text box inserts a newline (Shift+Enter keeps the newline).
        Input.AddHandler(KeyDownEvent, Input_KeyDown, RoutingStrategies.Tunnel);

        _logs = LogStore.Load(_dataFile);
        RefreshList();
        if (_logs.Count > 0) LogList.SelectedItem = _logs[0];
        else Render();

        AddKey(Key.N, NewLog);
        AddKey(Key.B, () => SetSidebar(!Sidebar.IsVisible));
        AddKey(Key.F, FocusSearch);
        AddKey(Key.OemComma, OpenSettings);
        AddKey(Key.OemPlus, () => Zoom(1));
        AddKey(Key.Add, () => Zoom(1));
        AddKey(Key.OemMinus, () => Zoom(-1));
        AddKey(Key.Subtract, () => Zoom(-1));
        AddKey(Key.D0, () => Zoom(0));
        Closing += (_, _) => _settings.Set("window", new[] { Position.X, Position.Y, Width, Height });
        Opened += (_, _) => { _loaded = true; RestoreWindowBounds(); Input.Focus(); Dev.Snapshot.RunIfRequested(this); };
    }

    private void AddKey(Key key, Action run) =>
        KeyBindings.Add(new KeyBinding { Gesture = new KeyGesture(key, KeyModifiers.Control), Command = new RelayCommand(run) });

    // ------------------------------------------------------------- sidebar
    private void RefreshList()
    {
        var words = (Search.Text ?? "").ToLowerInvariant().Split(' ', StringSplitOptions.RemoveEmptyEntries);
        var shown = _logs.Where(l => words.All(w =>
            (l.Title + " " + l.Description + " " + string.Join(" ", l.Entries.Select(e => e.Text)))
            .Contains(w, StringComparison.OrdinalIgnoreCase))).ToList();
        _armed = null;
        LogList.SelectedItem = null;      // Avalonia keeps the old selection across an ItemsSource swap
        LogList.ItemsSource = shown;
        LogList.SelectedItem = _current is not null && shown.Contains(_current) ? _current : null;
        ListEmpty.Text = words.Length > 0 ? "No matches" : "No logs yet. Ctrl+N starts one.";
        ListEmpty.IsVisible = shown.Count == 0;
    }

    /// <summary>Two-click delete: first click arms the trash (red), second deletes; disarms after 3s.</summary>
    internal void Trash_Click(object? sender, RoutedEventArgs e)
    {
        var btn = (Button)sender!;
        var log = (Log)btn.DataContext!;
        e.Handled = true;
        if (_armed is { } a && a.Log == log)
        {
            _armed = null;
            DeleteLog(log);
            return;
        }
        if (_armed is { } prev) Disarm(prev.Btn);
        _armed = (log, btn);
        btn.Classes.Add("danger");
        ToolTip.SetTip(btn, "Click again to delete");
        DispatcherTimer.RunOnce(() => { if (_armed is { } cur && cur.Log == log) { _armed = null; Disarm(btn); } },
                                TimeSpan.FromSeconds(3));
    }

    private static void Disarm(Button btn)
    {
        btn.Classes.Remove("danger");
        ToolTip.SetTip(btn, "Delete (click twice)");
    }

    private void Rename_Click(object? sender, RoutedEventArgs e)
    {
        var log = (Log)((Control)sender!).DataContext!;
        WindowToggle.Toggle(this, "rename", () =>
        {
            var w = new FormWindow("Rename log", v =>
            {
                if (v["title"] is string s && s.Length > 0) { log.Title = s; Save(); RefreshList(); if (log == _current) Open(log); }
            });
            w.Section("Rename");
            w.Field("Name", w.Text("title", log.Title, width: 260));
            w.Finish();
            return w;
        });
    }

    private async void Export_Click(object? sender, RoutedEventArgs e)
    {
        var log = (Log)((Control)sender!).DataContext!;
        var file = await StorageProvider.SaveFilePickerAsync(new FilePickerSaveOptions
        {
            Title = "Export log", SuggestedFileName = log.Title + ".txt", DefaultExtension = "txt",
            FileTypeChoices = [new FilePickerFileType("Text") { Patterns = ["*.txt"] }],
        });
        if (file is null) return;
        var lines = new List<string> { log.Title, new('=', log.Title.Length), "" };
        foreach (var en in log.Entries) lines.AddRange([en.At.ToString("s"), en.Text, ""]);
        await using var stream = await file.OpenWriteAsync();
        await using var writer = new StreamWriter(stream);
        await writer.WriteAsync(string.Join(Environment.NewLine, lines));
        Note("Exported");
    }

    // ------------------------------------------------------------- content
    private void Open(Log log)
    {
        _current = log;
        Title = $"{AppTitle} - {log.Title}";
        Render();
    }

    private void Render()
    {
        var log = _current;
        LogTitle.Text = log?.Title ?? "";
        LogDescription.Text = log?.Description ?? "";
        LogDescription.IsVisible = !string.IsNullOrEmpty(log?.Description);
        if (log is null)
        {
            ContentEmpty.Text = "Nothing open. Pick a log on the left or press Ctrl+N.";
            ContentEmpty.IsVisible = true;
            Entries.ItemsSource = null;
            return;
        }
        var fmt = _settings.Get("date_format", "ddd MMM dd, HH:mm");
        var list = log.Entries.Select(en => new EntryView(en, en.At.ToString(fmt), en.Text));
        if (SortBox.SelectedIndex == 0) list = list.Reverse();
        Entries.ItemsSource = list.ToList();
        ContentEmpty.Text = "No entries yet. Type below and press Enter.";
        ContentEmpty.IsVisible = log.Entries.Count == 0;
    }

    private void Input_KeyDown(object? sender, KeyEventArgs e)
    {
        if (e.Key != Key.Enter || e.KeyModifiers.HasFlag(KeyModifiers.Shift)) return;
        e.Handled = true;
        AddEntry(Input.Text ?? "");
    }

    internal void AddEntry(string text)
    {
        text = text.Trim();
        if (text.Length == 0) return;
        if (_current is null) NewLog();
        _current!.Entries.Add(new Entry { Text = text });
        Save();
        Input.Text = "";
        Render();
        if (SortBox.SelectedIndex == 1) ContentScroll.ScrollToEnd(); else ContentScroll.ScrollToHome();
    }

    private async void CopyEntry_Click(object? sender, RoutedEventArgs e)
    {
        if (Clipboard is null) return;
        await Clipboard.SetTextAsync(((EntryView)((Control)sender!).DataContext!).Text);
        Note("Copied");
    }

    private async void DeleteEntry_Click(object? sender, RoutedEventArgs e)
    {
        var en = ((EntryView)((Control)sender!).DataContext!).Entry;
        if (_settings.Get("confirm_delete", true) &&
            !await FormWindow.Ask(this, "Delete entry?", "This entry will be removed from the log.", "Delete", danger: true))
            return;
        _current!.Entries.Remove(en);
        Save();
        Render();
    }

    // ------------------------------------------------------------- actions
    internal void NewLog()
    {
        var log = new Log { Title = DateTime.Now.ToString("'Log' MMM dd") };
        _logs.Insert(0, log);
        Save();
        _current = log;
        RefreshList();
        Open(log);
        Input.Focus();
        Note("New log started");
    }

    private void DeleteLog(Log log)
    {
        _logs.Remove(log);
        Save();
        if (_current == log) { _current = null; Title = AppTitle; Render(); }
        RefreshList();
        Note($"Deleted “{log.Title}”");
    }

    private void Save() => LogStore.Save(_dataFile, _logs);

    /// <summary>Brief message in the toolbar's middle; clears itself after 3s.</summary>
    public void Note(string text, string brush = "MutedBrush")
    {
        StatusNote.Text = text;
        StatusNote[!Avalonia.Controls.TextBlock.ForegroundProperty] = StatusNote.GetResourceObservable(brush).ToBinding();
        _noteTimer.Stop();
        _noteTimer.Start();
    }

    private void Description_Click(object? sender, RoutedEventArgs e)
    {
        if (_current is null) { Note("Open a log first", "ErrorBrush"); return; }
        var log = _current;
        WindowToggle.Toggle(this, "description", () =>
        {
            var w = new FormWindow("Log description", v => { log.Description = (string)v["description"]!; Save(); Render(); });
            w.Section("Description");
            w.Field("Text", w.Text("description", log.Description, "What this log is for", 320));
            w.Finish();
            return w;
        });
    }

    private void Settings_Click(object? sender, RoutedEventArgs e) => OpenSettings();

    /// <summary>Gear button / Ctrl+,: opens Settings, or closes it if it's already open.</summary>
    private void OpenSettings() => WindowToggle.Toggle(this, "settings", BuildSettings);

    internal Window BuildSettings()
    {
        var w = new FormWindow("Settings", v =>
        {
            Zoom((double)v["font_size"]! - ThemeManager.FontSize);
            _settings.Set("date_format", (string)v["date_format"]!);
            _settings.Set("confirm_delete", (bool)v["confirm_delete"]!);
            Render();
            Note("Settings saved");
        });
        w.Section("Display");
        w.Field("Text size", w.Slider("font_size", ThemeManager.MinFontSize, ThemeManager.MaxFontSize, 1,
                                      ThemeManager.FontSize, v => $"{v:0}"), "Ctrl + and Ctrl − change it too.");
        w.Field("Dates", w.Menu("date_format", [("Mon Jan 05, 14:30", "ddd MMM dd, HH:mm"),
                                                ("2026-01-05 14:30", "yyyy-MM-dd HH:mm"),
                                                ("01/05/2026 2:30 PM", "MM/dd/yyyy h:mm tt")],
                                _settings.Get("date_format", "ddd MMM dd, HH:mm")));
        w.Section("Behavior");
        w.Field("", w.Check("confirm_delete", "Ask before deleting an entry", _settings.Get("confirm_delete", true)));
        w.Field("Data", Ui.Text(_settings.Folder, "muted"), "Logs and settings are saved here.");
        w.Finish();
        return w;
    }

    private void Sort_Changed()
    {
        if (!_loaded) return;
        _settings.Set("sort", SortBox.SelectedIndex == 1 ? "Oldest first" : "Newest first");
        Render();
    }

    // ------------------------------------------------------------- shell
    internal void Theme_Click(object? sender, RoutedEventArgs e)
    {
        ThemeManager.Apply(!ThemeManager.IsDark);
        _settings.Set("theme", ThemeManager.IsDark ? "dark" : "light");
        UpdateThemeButton();
    }

    /// <summary>Shows the theme you'd switch to: sun while dark, moon while light.</summary>
    private void UpdateThemeButton()
    {
        ThemeButton.Tag = ThemeManager.IsDark ? "sun" : "moon";
        ToolTip.SetTip(ThemeButton, ThemeManager.IsDark ? "Light theme" : "Dark theme");
    }

    private void ToggleSidebar_Click(object? sender, RoutedEventArgs e) => SetSidebar(!Sidebar.IsVisible);

    private void SetSidebar(bool show)
    {
        Sidebar.IsVisible = show;
        Root.ColumnDefinitions[0].Width = new GridLength(show ? 260 : 0);
        ToolTip.SetTip(SidebarButton, show ? "Hide logs (Ctrl+B)" : "Show logs (Ctrl+B)");
        _settings.Set("sidebar_hidden", !show);
    }

    private void FocusSearch()
    {
        if (!Sidebar.IsVisible) SetSidebar(true);
        Search.Focus();
        Search.SelectAll();
    }

    private void Zoom(double step)
    {
        var size = step == 0 ? ThemeManager.DefaultFontSize : ThemeManager.FontSize + step;
        size = ThemeManager.SetFontSize(size);
        _settings.Set("font_size", size);
        var limit = size >= ThemeManager.MaxFontSize ? " (largest)" : size <= ThemeManager.MinFontSize ? " (smallest)" : "";
        Note($"Text size {size}{limit}  ·  Ctrl+0 resets to {ThemeManager.DefaultFontSize}");
    }

    private void RestoreWindowBounds()
    {
        var b = _settings.Get<double[]?>("window", null);
        if (b is not { Length: 4 }) return;
        var pos = new PixelPoint((int)b[0], (int)b[1]);
        if (Screens.All.All(s => !s.WorkingArea.Contains(pos))) return;   // off-screen
        Position = pos;
        (Width, Height) = (b[2], b[3]);
    }

    private void NewLog_Click(object? sender, RoutedEventArgs e) => NewLog();
}

/// <summary>Minimal ICommand for key bindings.</summary>
public sealed class RelayCommand(Action run) : ICommand
{
    public event EventHandler? CanExecuteChanged { add { } remove { } }
    public bool CanExecute(object? parameter) => true;
    public void Execute(object? parameter) => run();
}
