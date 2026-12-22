using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Text.RegularExpressions;
using System.Threading;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

sealed class Workspace : Form {
    readonly string url;
    readonly bool pro;
    readonly WebView2 view = new WebView2();
    bool ready, shuttingDown;
    [System.Runtime.InteropServices.DllImport("user32.dll")]
    static extern bool SetProcessDPIAware();
    [STAThread] static int Main() {
        SetProcessDPIAware();
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        string address = Console.ReadLine();
        if (address == null || !Regex.IsMatch(address, @"^http://127\.0\.0\.1:\d{1,5}/#[\w-]{43}$")) return 2;
        using(var window = new Workspace(address)) {
            Application.Run(window);
            return window.ready ? 0 : 3;
        }
    }
    Workspace(string address) {
        url=address;
        pro=Environment.GetCommandLineArgs().Length==2 && Environment.GetCommandLineArgs()[1]=="--pro";
        Text=pro?"AI Hub Pro":"AI Hub Community";
        using(var image=new Bitmap(64,64)){
            using(var canvas=Graphics.FromImage(image)){
                canvas.SmoothingMode=System.Drawing.Drawing2D.SmoothingMode.AntiAlias;
                canvas.Clear(Color.Transparent);
                using(var brush=new SolidBrush(Color.FromArgb(81,55,184)))canvas.FillEllipse(brush,1,1,62,62);
                using(var pen=new Pen(Color.White,3.5f)){
                    canvas.DrawPolygon(pen,new[]{new Point(14,24),new Point(32,14),new Point(50,24),new Point(32,34)});
                    canvas.DrawLines(pen,new[]{new Point(14,32),new Point(32,42),new Point(50,32)});
                    canvas.DrawLines(pen,new[]{new Point(14,40),new Point(32,50),new Point(50,40)});
                }
            }
            Icon=Icon.FromHandle(image.GetHicon());
        }
        StartPosition=FormStartPosition.CenterScreen;
        var area=Screen.FromPoint(Cursor.Position).WorkingArea;
        MinimumSize=new Size(Math.Min(540,area.Width),Math.Min(490,area.Height));
        Size=new Size(Math.Min(1350,area.Width), Math.Min(900,area.Height));
        BackColor=Color.FromArgb(245,246,250);
        view.CreationProperties=new CoreWebView2CreationProperties {
            UserDataFolder=Path.GetFullPath(Path.Combine(Environment.CurrentDirectory,".desktop-updates","WebView")),
            IsInPrivateModeEnabled=true
        };
        view.Dock=DockStyle.Fill;
        Controls.Add(view);
        Shown+=LoadView;
        FormClosing+=(s,e)=>{shuttingDown=true;};
    }
    void CommandLoop(){
        try {
            while(!shuttingDown) {
                var line=Console.ReadLine();
                if(line=="activate"){
                    BeginInvoke((Action)(()=>{
                        if(WindowState==FormWindowState.Minimized)WindowState=FormWindowState.Normal;
                        Show(); Activate(); BringToFront(); view.Focus();
                    }));
                } else if(line==null || line=="quit"){BeginInvoke((Action)Close);return;}
            }
        }catch(InvalidOperationException){}catch(IOException){}
    }
    async void LoadView(object sender, EventArgs args) {
        try {
            await view.EnsureCoreWebView2Async(null);
            if(shuttingDown)return;
            var core=view.CoreWebView2;
            core.Settings.AreDevToolsEnabled=false;
            core.Settings.IsStatusBarEnabled=false;
            core.Settings.AreHostObjectsAllowed=false;
            core.Settings.AreDefaultContextMenusEnabled=false;
            core.Settings.IsPasswordAutosaveEnabled=false;
            core.Settings.IsGeneralAutofillEnabled=false;
            var local=new Uri(url).GetLeftPart(UriPartial.Authority);
            core.PermissionRequested+=(s,e)=>{e.State=CoreWebView2PermissionState.Deny;};
            core.DownloadStarting+=(s,e)=>{
                if(!e.DownloadOperation.Uri.StartsWith("blob:"+local+"/",StringComparison.Ordinal))e.Cancel=true;
            };
            core.NavigationStarting+=(s,e)=>{
                if(!e.Uri.StartsWith(local+"/",StringComparison.Ordinal))e.Cancel=true;
            };
            core.NewWindowRequested+=(s,e)=>{
                e.Handled=true;
                if(!e.IsUserInitiated)return;
                if(e.Uri.StartsWith("https://aihub.centurymin.com/",StringComparison.Ordinal) ||
                   e.Uri.StartsWith(local+"/upgrade#",StringComparison.Ordinal)){
                    try{Process.Start(new ProcessStartInfo(e.Uri){UseShellExecute=true});}catch(Exception){MessageBox.Show(this,"Could not open your default browser.","AI Hub");}
                }
            };
            core.WebMessageReceived+=(s,e)=>{
                if(e.Source.StartsWith(local+"/",StringComparison.Ordinal) && e.WebMessageAsJson=="\"exit\"")
                    BeginInvoke((Action)Close);
                if(!pro && e.Source.StartsWith(local+"/",StringComparison.Ordinal) && e.WebMessageAsJson=="\"activatePro\""){
                    var path=local+"/upgrade#"+new Uri(url).Fragment.Substring(1)+"."+Culture();
                    try{Process.Start(new ProcessStartInfo(path){UseShellExecute=true});}catch(Exception){MessageBox.Show(this,"Could not open the sign-in page.","AI Hub");}
                }
            };
            // Start the local request loop before navigating to the first page.
            ready=true;
            Console.WriteLine("ready"); Console.Out.Flush();
            new Thread(CommandLoop){IsBackground=true}.Start();
            core.Navigate(url);
        }catch(Exception){if(!shuttingDown)Close();}
    }
    static string Culture(){
        string key=System.Globalization.CultureInfo.CurrentUICulture.TwoLetterISOLanguageName;
        if(key=="zh")return "zh-CN";
        if(key=="pt")return "pt-BR";
        return Regex.IsMatch(key,"^(ko|ja|de|es|fr)$")?key:"en";
    }
}
