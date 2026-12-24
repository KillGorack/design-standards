using Avalonia;
using Avalonia.Controls;
using Avalonia.Interactivity;
using Avalonia.Media.Imaging;
using Avalonia.Threading;
using Avalonia.VisualTree;
using CorporateDystopiaTemplate.Theme;
using CorporateDystopiaTemplate.Views;

namespace CorporateDystopiaTemplate.Dev;

/// <summary>
/// Visual check: `dotnet run -- --snapshot /some/dir` renders the launcher and every page (light), the form with
/// failed validation, the confirm dialog, then dark versions of two pages, to PNGs, and exits.
/// Popups (ComboBox lists, tooltips) are separate windows and are not captured. Safe to delete in real apps.
/// </summary>
public static class Snapshot
{
    public static void RunIfRequested(MainWindow w)
    {
        var args = Environment.GetCommandLineArgs();
        var i = Array.IndexOf(args, "--snapshot");
        if (i < 0 || i + 1 >= args.Length) return;
        var dir = args[i + 1];
        Directory.CreateDirectory(dir);
        Window? dialog = null;
        ConfirmDialog.Shown += d => dialog = d;

        var steps = new List<(string? name, Action act)> { ("launcher", w.Home) };
        foreach (var s in MainWindow.Sections)
            foreach (var p in s.Pages)
                steps.Add((p.Key, () => w.Go(s.Key, p.Key)));
        steps.Add(("form_invalid", () =>
        {
            w.Go("records", "form");
            var save = w.GetVisualDescendants().OfType<Button>().First(b => (b.Content as string) == "Save");
            save.RaiseEvent(new RoutedEventArgs(Button.ClickEvent));
        }));
        steps.Add((null, () =>
        {
            w.Go("records", "table");
            var del = w.GetVisualDescendants().OfType<Button>().First(b => (b.Content as string) == "Delete");
            del.RaiseEvent(new RoutedEventArgs(Button.ClickEvent));
        }));
        steps.Add(("confirm_dialog", () => { }));
        steps.Add((null, () => dialog?.Close(false)));
        var first = MainWindow.Sections[0];
        var last = MainWindow.Sections[^2];
        steps.Add(("dark_" + last.Pages[0].Key, () => { ThemeManager.Apply(true); w.Go(last.Key); }));
        steps.Add(("dark_" + first.Pages[0].Key, () => w.Go(first.Key)));
        steps.Add(("dark_table", () => w.Go("records", "table")));

        var n = 0;
        var timer = new DispatcherTimer { Interval = TimeSpan.FromMilliseconds(700) };
        timer.Tick += (_, _) =>
        {
            if (n > 0 && steps[n - 1].name is { } name)
                Save(name == "confirm_dialog" && dialog is not null ? dialog : w, Path.Combine(dir, name + ".png"));
            if (n == steps.Count) { timer.Stop(); w.Close(); return; }
            steps[n++].act();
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
