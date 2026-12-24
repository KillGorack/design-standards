using System.Globalization;
using System.Text.Json;
using Avalonia;
using Avalonia.Controls;
using Avalonia.Controls.Primitives;
using Avalonia.Data.Converters;
using Avalonia.Input;
using Avalonia.Layout;
using Avalonia.Media.Imaging;
using Avalonia.Platform;
using Avalonia.Styling;

namespace DaveTemplate.Theme;

/// <summary>Icon name ("settings") -> Bitmap from Icons/settings.png. Used as an opacity mask,
/// so the icon takes the button's Foreground color and follows the theme.</summary>
public sealed class IconConverter : IValueConverter
{
    private static readonly Dictionary<string, Bitmap> Cache = new();
    private static readonly string Assembly = typeof(IconConverter).Assembly.GetName().Name!;

    public static Bitmap Load(string name)
    {
        if (!Cache.TryGetValue(name, out var bmp))
            Cache[name] = bmp = new Bitmap(AssetLoader.Open(new Uri($"avares://{Assembly}/Icons/{name}.png")));
        return bmp;
    }

    public object? Convert(object? value, Type targetType, object? parameter, CultureInfo culture)
        => value is string s && s.Length > 0 ? Load(s) : AvaloniaProperty.UnsetValue;

    public object ConvertBack(object? value, Type targetType, object? parameter, CultureInfo culture)
        => throw new NotSupportedException();
}

/// <summary>Light/dark switch and text zoom.</summary>
public static class ThemeManager
{
    public const double DefaultFontSize = 13, MinFontSize = 9, MaxFontSize = 24;

    public static bool IsDark => Application.Current!.ActualThemeVariant == ThemeVariant.Dark;
    public static double FontSize { get; private set; } = DefaultFontSize;

    /// <summary>Switches the Dark/Light dictionaries in Styles/Colors.axaml.</summary>
    public static void Apply(bool dark) =>
        Application.Current!.RequestedThemeVariant = dark ? ThemeVariant.Dark : ThemeVariant.Light;

    /// <summary>Body text size; small (notes, links) = body - 2, headings = body + 4.</summary>
    public static double SetFontSize(double size)
    {
        size = Math.Clamp(size, MinFontSize, MaxFontSize);
        var r = Application.Current!.Resources;
        r["BodyFontSize"] = size;
        r["SmallFontSize"] = size - 2;
        r["HeadingFontSize"] = size + 4;
        FontSize = size;
        return size;
    }
}

/// <summary>Settings that save themselves to &lt;data folder&gt;/&lt;app&gt;/settings.json.
/// Data folder: %APPDATA% on Windows, $XDG_DATA_HOME (~/.local/share) on Linux, the same place as the Python template.</summary>
public sealed class Settings
{
    private readonly Dictionary<string, JsonElement> _values;
    public string Folder { get; }
    private string FilePath => Path.Combine(Folder, "settings.json");

    public static string DataRoot => Environment.GetFolderPath(OperatingSystem.IsWindows()
        ? Environment.SpecialFolder.ApplicationData
        : Environment.SpecialFolder.LocalApplicationData);

    public Settings(string appName)
    {
        Folder = Path.Combine(DataRoot, appName);
        try { _values = JsonSerializer.Deserialize<Dictionary<string, JsonElement>>(File.ReadAllText(FilePath)) ?? new(); }
        catch { _values = new(); }
    }

    public T Get<T>(string key, T fallback)
    {
        if (!_values.TryGetValue(key, out var el)) return fallback;
        try { return el.Deserialize<T>() ?? fallback; } catch { return fallback; }
    }

    public void Set<T>(string key, T value)
    {
        _values[key] = JsonSerializer.SerializeToElement(value);
        Directory.CreateDirectory(Folder);
        File.WriteAllText(FilePath, JsonSerializer.Serialize(_values, new JsonSerializerOptions { WriteIndented = true }));
    }
}

/// <summary>A button that opens a window toggles it: the first click opens it, the next click
/// closes it. A button never stacks up copies.
///   WindowToggle.Toggle(this, "settings", BuildSettings);   // BuildSettings returns the (unshown) window</summary>
public static class WindowToggle
{
    private static readonly Dictionary<(object, string), Window> Open = new();

    public static Window? Toggle(Window owner, string key, Func<Window> build)
    {
        if (Open.TryGetValue((owner, key), out var w))
        {
            w.Close();               // Closed handler removes it
            return null;
        }
        w = build();
        Open[(owner, key)] = w;
        w.Closed += (_, _) => Open.Remove((owner, key));
        w.Show(owner);
        return w;
    }

    public static Window? Get(object owner, string key) => Open.GetValueOrDefault((owner, key));
}

/// <summary>Small helpers so code-built UI uses the same classes as XAML.</summary>
public static class Ui
{
    public static TextBlock Text(string text, string cls = "body")
    {
        var t = new TextBlock { Text = text, VerticalAlignment = VerticalAlignment.Center };
        t.Classes.Add(cls);
        return t;
    }

    public static Border Panel(Control child, Thickness padding)
    {
        var b = new Border { Child = child, Padding = padding };
        b.Classes.Add("panel");
        return b;
    }
}

/// <summary>
/// Settings-style dialog built in code (port of the Python FormWindow / LULIM settings window):
/// stacked panels ("sections"), labels left, controls right, muted note under a control,
/// Cancel/Save bottom right.
///   var w = new FormWindow("Settings", values => ...);
///   w.Section("Display");
///   w.Field("Text size", w.Slider("font_size", 9, 24, 1, 13, v => $"{v:0}"), "Ctrl + / Ctrl - too.");
///   w.Field("", w.Check("compact", "Compact rows", false));
///   w.Finish();   // then WindowToggle.Toggle(...) or Show(owner)
/// </summary>
public class FormWindow : Window
{
    private readonly StackPanel _root = new();
    private readonly Dictionary<string, Func<object?>> _get = new();
    private readonly Action<Dictionary<string, object?>> _onSave;
    private readonly double _labelWidth;
    private Grid? _sec;

    protected override Type StyleKeyOverride => typeof(Window);

    public FormWindow(string title, Action<Dictionary<string, object?>> onSave, double labelWidth = 110)
    {
        Title = title;
        _onSave = onSave;
        _labelWidth = labelWidth;
        SizeToContent = SizeToContent.WidthAndHeight;
        CanResize = false;
        ShowInTaskbar = false;
        WindowStartupLocation = WindowStartupLocation.CenterOwner;
        MinWidth = 360;
        Content = new Border { Padding = new Thickness(10, 0, 10, 0), Child = _root };
        KeyDown += (_, e) => { if (e.Key == Key.Escape) Close(); };
    }

    public Grid Section(string title)
    {
        _sec = new Grid { ColumnDefinitions = new ColumnDefinitions($"{_labelWidth + 26},Auto") };
        var panel = Ui.Panel(_sec, new Thickness(14, 8, 14, 8));
        panel.Margin = new Thickness(0, 10, 0, 0);
        _root.Children.Add(panel);
        AddRow(Ui.Text(title, "section"), 0, span: 2, margin: new Thickness(0, 0, 0, 4), newRow: true);
        return _sec;
    }

    public void Field(string label, Control control, string note = "")
    {
        AddRow(Ui.Text(label), 0, margin: new Thickness(0, 4, 12, 4), newRow: true);
        AddRow(control, 1, margin: new Thickness(0, 4, 0, 4));
        if (note.Length > 0) AddRow(Ui.Text(note, "note"), 1, margin: new Thickness(0, 0, 0, 4), newRow: true);
    }

    // ---- value builders (each registers how its value is read back on Save)
    public ComboBox Menu(string key, (string Label, object? Value)[] choices, object? current, double width = 220)
    {
        var cb = new ComboBox { Width = width, ItemsSource = choices.Select(c => c.Label).ToList() };
        cb.SelectedIndex = Math.Max(0, Array.FindIndex(choices, c => Equals(c.Value, current)));
        _get[key] = () => choices[Math.Max(0, cb.SelectedIndex)].Value;
        return cb;
    }

    public Control Slider(string key, double min, double max, double step, double current, Func<double, string> fmt)
    {
        var s = new Slider { Minimum = min, Maximum = max, Value = current, Width = 170, TickFrequency = step, IsSnapToTickEnabled = true };
        var val = Ui.Text(fmt(current));
        val.Width = 44;
        val.Margin = new Thickness(8, 0, 0, 0);
        s.PropertyChanged += (_, e) => { if (e.Property == RangeBase.ValueProperty) val.Text = fmt(s.Value); };
        _get[key] = () => Math.Round(s.Value, 2);
        return new StackPanel { Orientation = Orientation.Horizontal, Children = { s, val } };
    }

    public CheckBox Check(string key, string text, bool current)
    {
        var c = new CheckBox { Content = text, IsChecked = current };
        _get[key] = () => c.IsChecked == true;
        return c;
    }

    public TextBox Text(string key, string current, string placeholder = "", double width = 220)
    {
        var t = new TextBox { Text = current, Width = width, PlaceholderText = placeholder };
        _get[key] = () => (t.Text ?? "").Trim();
        return t;
    }

    public void Finish()
    {
        var cancel = new Button { Content = "Cancel", Margin = new Thickness(0, 0, 6, 0) };
        cancel.Click += (_, _) => Close();
        var save = new Button { Content = "Save" };
        save.Click += (_, _) => { _onSave(_get.ToDictionary(kv => kv.Key, kv => kv.Value())); Close(); };
        _root.Children.Add(new StackPanel
        {
            Orientation = Orientation.Horizontal, HorizontalAlignment = HorizontalAlignment.Right,
            Margin = new Thickness(0, 10, 0, 10), Children = { cancel, save },
        });
    }

    private void AddRow(Control el, int col, int span = 1, Thickness? margin = null, bool newRow = false)
    {
        if (_sec is null) throw new InvalidOperationException("Call Section() first.");
        if (newRow) _sec.RowDefinitions.Add(new RowDefinition(GridLength.Auto));
        el.Margin = margin ?? new Thickness(0);
        el.HorizontalAlignment = HorizontalAlignment.Left;
        Grid.SetRow(el, _sec.RowDefinitions.Count - 1);
        Grid.SetColumn(el, col);
        Grid.SetColumnSpan(el, span);
        _sec.Children.Add(el);
    }

    /// <summary>Small modal yes/no in the same style. True on OK.</summary>
    public static Task<bool> Ask(Window owner, string title, string message, string ok = "OK", bool danger = false)
    {
        var w = new Window
        {
            Title = title, SizeToContent = SizeToContent.WidthAndHeight, CanResize = false,
            ShowInTaskbar = false, WindowStartupLocation = WindowStartupLocation.CenterOwner,
        };
        var msg = Ui.Text(message, "muted");
        msg.Margin = new Thickness(0, 2, 0, 0);
        var body = new StackPanel { MaxWidth = 340, Children = { Ui.Text(title, "section"), msg } };
        var panel = Ui.Panel(body, new Thickness(14, 10, 14, 12));
        panel.Margin = new Thickness(10, 10, 10, 0);
        var cancel = new Button { Content = "Cancel", Margin = new Thickness(0, 0, 6, 0) };
        var okb = new Button { Content = ok };
        if (danger) okb.Classes.Add("danger");
        cancel.Click += (_, _) => w.Close(false);
        okb.Click += (_, _) => w.Close(true);
        w.KeyDown += (_, e) => { if (e.Key == Key.Escape) w.Close(false); else if (e.Key == Key.Enter) w.Close(true); };
        var row = new StackPanel
        {
            Orientation = Orientation.Horizontal, HorizontalAlignment = HorizontalAlignment.Right,
            Margin = new Thickness(10), Children = { cancel, okb },
        };
        w.Content = new StackPanel { Children = { panel, row } };
        return w.ShowDialog<bool>(owner);
    }
}
