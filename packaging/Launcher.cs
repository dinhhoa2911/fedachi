// Small onedir launcher. Python runs isolated from the user's installed runtime.
using System;
using System.Diagnostics;
using System.IO;
using System.Text;
using System.Windows.Forms;
using System.Reflection;

[assembly: AssemblyTitle("FetiDachi")]
internal static class Launcher {
    private static string Quote(string argument) {
        StringBuilder result = new StringBuilder("\"");
        int slashes = 0;
        foreach (char character in argument) {
            if (character == '\\') { slashes++; continue; }
            if (character == '"') {
                result.Append('\\', slashes * 2 + 1).Append('"');
            } else {
                result.Append('\\', slashes).Append(character);
            }
            slashes = 0;
        }
        return result.Append('\\', slashes * 2).Append('"').ToString();
    }

    [STAThread]
    private static int Main(string[] args) {
        string root = AppDomain.CurrentDomain.BaseDirectory;
        string python = Path.Combine(root, "runtime", "pythonw.exe");
        string entry = Path.Combine(root, "app", "run_app.py");
        if (!File.Exists(python) || !File.Exists(entry)) {
            MessageBox.Show("Please extract the entire FetiDachi folder, including runtime and app.", "FetiDachi");
            return 2;
        }
        try {
            StringBuilder arguments = new StringBuilder("-I -B ").Append(Quote(entry));
            foreach (string argument in args) arguments.Append(" ").Append(Quote(argument));
            ProcessStartInfo start = new ProcessStartInfo(python, arguments.ToString());
            start.UseShellExecute = false;
            start.CreateNoWindow = true;
            start.WorkingDirectory = Environment.CurrentDirectory;
            string plugins = Path.Combine(root, "runtime", "Lib", "site-packages", "PySide6", "plugins");
            start.EnvironmentVariables["QT_PLUGIN_PATH"] = plugins;
            start.EnvironmentVariables["QT_QPA_PLATFORM_PLUGIN_PATH"] = Path.Combine(plugins, "platforms");
            using (Process child = Process.Start(start)) {
                child.WaitForExit();
                return child.ExitCode;
            }
        } catch {
            MessageBox.Show("Unable to start the bundled runtime. Extract the full folder again and try the portable checks.", "FetiDachi");
            return 3;
        }
    }
}
