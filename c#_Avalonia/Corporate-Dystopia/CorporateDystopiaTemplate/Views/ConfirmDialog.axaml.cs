using Avalonia.Controls;
using Avalonia.Input;

namespace CorporateDystopiaTemplate.Views;

/// <summary>Modal confirm.
/// Usage: if (await ConfirmDialog.Ask("Delete record?", "This cannot be undone.", "Delete", danger: true)) ...</summary>
public partial class ConfirmDialog : Window
{
    public ConfirmDialog()
    {
        InitializeComponent();
        CancelButton.Click += (_, _) => Close(false);
        ConfirmButton.Click += (_, _) => Close(true);
        KeyDown += (_, e) => { if (e.Key == Key.Escape) Close(false); else if (e.Key == Key.Enter) Close(true); };
    }

    /// <summary>Raised when a dialog opens (used by the --snapshot check).</summary>
    public static event Action<ConfirmDialog>? Shown;

    public static Task<bool> Ask(string title, string message, string confirmText = "Confirm", bool danger = false)
    {
        var dlg = new ConfirmDialog { Title = title };
        dlg.TitleText.Text = title;
        dlg.MessageText.Text = message;
        dlg.ConfirmButton.Content = confirmText;
        if (danger) dlg.ConfirmButton.Classes.Add("danger");
        dlg.Opened += (_, _) => Shown?.Invoke(dlg);
        return dlg.ShowDialog<bool>(MainWindow.Shell);
    }
}
