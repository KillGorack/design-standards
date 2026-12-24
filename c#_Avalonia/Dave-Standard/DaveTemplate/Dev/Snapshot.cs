using Avalonia;
using Avalonia.Controls;
using Avalonia.Interactivity;
using Avalonia.Media.Imaging;
using Avalonia.Threading;
using Avalonia.VisualTree;
using DaveTemplate.Theme;

namespace DaveTemplate.Dev;

/// <summary>
/// Visual check: `dotnet run -- --snapshot /some/dir` uses a throwaway data folder (in the temp folder), adds sample
/// entries, arms a trash can, then saves dark, light and Settings-window PNGs and exits.
/// Popups (ComboBox lists, tooltips, context menus) are separate windows and are not captured.
/// Safe to delete in real apps.
/// </summary>
public static class Snapshot
{
    private static string _probe = "";
    private static readonly string DataFolder = Path.Combine(Path.GetTempPath(), "DaveTemplate-snapshot");

    public static string? Dir()
    {
        var args = Environment.GetCommandLineArgs();
        var i = Array.IndexOf(args, "--snapshot");
        return i >= 0 && i + 1 < args.Length ? args[i + 1] : null;
    }

    /// <summary>Called before MainWindow loads its data. An absolute path makes Settings use it as the folder.</summary>
    public static void Prepare()
    {
        if (Dir() is null) return;
        if (Directory.Exists(DataFolder)) Directory.Delete(DataFolder, true);
        MainWindow.DataFolderOverride = DataFolder;
    }

    /// <summary>Called on exit: removes the throwaway data folder.</summary>
    public static void Cleanup()
    {
        if (Dir() is null) return;
        try { if (Directory.Exists(DataFolder)) Directory.Delete(DataFolder, true); } catch { }
    }

    public static void RunIfRequested(MainWindow w)
    {
        var dir = Dir();
        if (dir is null) return;
        Directory.CreateDirectory(dir);
        w.Width = 1143;
        w.Height = 620;
        Window? settings = null;

        var steps = new List<Action>
        {
            () =>
            {
                w.AddEntry("Checked the build: all green.\nNext: polish the toolbar spacing.");
                w.NewLog();
                w.AddEntry("Second log, first entry.");
                w.Note("Saved");
            },
            () =>   // separate step: the list has to build its rows first
            {
                var trash = w.LogList.GetVisualDescendants().OfType<Button>().Where(b => (string?)b.Tag == "trash-2").ToList();
                if (trash.Count > 1) trash[1].RaiseEvent(new RoutedEventArgs(Button.ClickEvent));
                _probe = $"trash buttons: {trash.Count}; armed: {(trash.Count > 1 && trash[1].Classes.Contains("danger"))}; ";
            },
            () => Save(w, Path.Combine(dir, "dark.png")),
            () => w.Theme_Click(w, new RoutedEventArgs()),
            () => Save(w, Path.Combine(dir, "light.png")),
            () => { settings = WindowToggle.Toggle(w, "settings", w.BuildSettings); },
            () =>
            {
                if (settings == null) return;
                _probe += $"settings window {settings.Bounds.Width}x{settings.Bounds.Height}; ";
                Save(settings, Path.Combine(dir, "settings_light.png"));
            },
            () => { WindowToggle.Toggle(w, "settings", w.BuildSettings); },   // toggles it closed
            () =>
            {
                File.WriteAllText(Path.Combine(dir, "result.txt"),
                    _probe + $"settings closed by toggle: {WindowToggle.Get(w, "settings") is null}");
                w.Theme_Click(w, new RoutedEventArgs());                       // back to dark
                w.Close();
            },
        };
        var n = 0;
        var timer = new DispatcherTimer { Interval = TimeSpan.FromMilliseconds(600) };
        timer.Tick += (_, _) =>
        {
            if (n >= steps.Count) { timer.Stop(); return; }
            steps[n++]();
        };
        timer.Start();
    }

    private static void Save(Window w, string path)
    {
        var size = new PixelSize((int)w.Bounds.Width, (int)w.Bounds.Height);
        using var bmp = new RenderTargetBitmap(size, new Vector(96, 96));
        bmp.Render(w);
        bmp.Save(path);
    }
}
