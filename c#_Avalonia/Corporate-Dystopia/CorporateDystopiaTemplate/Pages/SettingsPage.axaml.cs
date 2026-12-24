using Avalonia;
using Avalonia.Controls;
using Avalonia.Media;
using CorporateDystopiaTemplate.Theme;

namespace CorporateDystopiaTemplate.Pages;

public record Swatch(string Hex, IBrush Brush);

public partial class SettingsPage : UserControl, IPage
{
    private static readonly string[] BrandKeys =
    [
        "BrandEerieBlack", "BrandMineShaft", "BrandBoulder", "BrandQuickSilver", "BrandAlto", "BrandMercury",
        "BrandCongressBlue", "BrandAzure", "BrandCeruleanFrost", "BrandPoloBlue", "BrandPeriwinkle", "BrandCatskillWhite",
        "BrandTerracotta", "BrandYellowOrange", "BrandCorvette", "BrandCornflower", "BrandViola", "BrandSoap",
        "BrandMonza", "BrandLightningYellow", "BrandApple", "BrandLime",
    ];

    private bool _syncing;

    public SettingsPage()
    {
        InitializeComponent();
        Swatches.ItemsSource = BrandKeys.Select(k =>
        {
            var c = Application.Current!.FindResource(k) is Color col ? col : Colors.Transparent;
            return new Swatch($"#{c.R:X2}{c.G:X2}{c.B:X2}", new SolidColorBrush(c));
        }).ToList();
        ThemeBox.SelectionChanged += (_, _) => Theme_Changed();
    }

    public void OnShow()
    {
        _syncing = true;
        ThemeBox.SelectedIndex = ThemeManager.IsDark ? 1 : 0;
        _syncing = false;
    }

    private void Theme_Changed()
    {
        if (_syncing) return;
        ThemeManager.Apply(ThemeBox.SelectedIndex == 1);
        MainWindow.Shell.Status($"{(ThemeManager.IsDark ? "Dark" : "Light")} theme applied");
    }
}
