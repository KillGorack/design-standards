using Avalonia;
using Avalonia.Controls.ApplicationLifetimes;
using Avalonia.Markup.Xaml;

namespace DaveTemplate;

public partial class App : Application
{
    public override void Initialize() => AvaloniaXamlLoader.Load(this);

    public override void OnFrameworkInitializationCompleted()
    {
        if (ApplicationLifetime is IClassicDesktopStyleApplicationLifetime desktop)
        {
            Dev.Snapshot.Prepare();
            desktop.MainWindow = new MainWindow();
            desktop.Exit += (_, _) => Dev.Snapshot.Cleanup();
        }
        base.OnFrameworkInitializationCompleted();
    }
}
