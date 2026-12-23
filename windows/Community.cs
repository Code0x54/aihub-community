using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Windows.Forms;
using System.Net;

partial class Community : Form {
    const string Product = "AI Hub Community";
    const string Stamp = "AIHub.Community.0.2.3";
    static string[] tags = { "en","ko","ja","zh-CN","de","fr","es","pt-BR" };
    static string[][] catalog = CATALOG_DATA;
    string[] L { get { return catalog[language.SelectedIndex]; } }
    ComboBox language = new ComboBox();
    TextBox folder = new TextBox();
    Label policy = new Label(), help = new Label(), result = new Label(), caution = new Label();
    CheckBox desktop = new CheckBox();
    Button browse = new Button(), install = new Button(), remove = new Button(), recover = new Button(), launch = new Button();
    ProgressBar progress = new ProgressBar();
    bool running;
    int message = -1;

    [STAThread] static int Main() {
        AppContext.SetSwitch("Switch.System.IO.UseLegacyPathHandling",false);
        AppContext.SetSwitch("Switch.System.IO.BlockLongPaths",false);
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
#if SETUP
        var args=Environment.GetCommandLineArgs();
        if(args.Length>1){
            try{
                if(args[1]!="--silent" || !(args.Length==2 || (args.Length==4 && args[2]=="--install-dir")))return 87;
                using(var mutex=new Mutex(false,@"Local\AIHubCommunitySetup")){
                    try{if(!mutex.WaitOne(0))return 1618;}catch(AbandonedMutexException){}
                    try{
                        using(var form=new Community()){
                            if(args.Length==4){
                                if(!Regex.IsMatch(args[3],@"^[a-zA-Z]:[\\/]"))return 87;
                                form.folder.Text=args[3];
                            }else form.folder.Text=SingleHome(form.folder.Text);
                            var target=Path.GetFullPath(form.folder.Text.Trim()).TrimEnd('\\');
                            CheckLocation(target);
                            if(Owned(target))WaitUntilIdle(target);
                            form.Execute("install");
                            return form.message==10 && Owned(target)?0:form.message==13?112:1603;
                        }
                    }finally{mutex.ReleaseMutex();}
                }
            }catch(Exception){return 1603;}
        }
        Application.Run(new Community());
        return 0;
#else
        if(Environment.GetCommandLineArgs().Length==2 && Environment.GetCommandLineArgs()[1]=="--prepare-window")return PrepareWindow();
        try {
            string[] args=Environment.GetCommandLineArgs();
            if(args.Length>1)return Maintenance(args);
            Open(AppDomain.CurrentDomain.BaseDirectory); return 0; }
        catch(Exception e) { if(Array.Exists(Environment.GetCommandLineArgs(),a=>a.StartsWith("--quiet-")))return 1603; MessageBox.Show(e.Message,Product);return 2; }
#endif
    }

static int PrepareWindow() {
        try{
            string home=AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\');
            CheckLocation(home);
            string folder=".desktop-updates/window-WINDOW_DIGEST";
            using(var raw=Assembly.GetExecutingAssembly().GetManifestResourceStream("workspace")){
                if(Digest(raw)!="WINDOW_DIGEST")return 3;
                raw.Position=0;
                using(var z=new ZipArchive(raw,ZipArchiveMode.Read)){
                    foreach(var e in z.Entries){
                        if(e.Name!=e.FullName)throw new IOException();
                        var dest=EntryPath(home,folder+"/"+e.Name);
                        Directory.CreateDirectory(Path.GetDirectoryName(dest));
                        if(!File.Exists(dest)){
                            string tmp=dest+"."+Guid.NewGuid().ToString("N")+".tmp";
                            using(var input=e.Open())using(var output=new FileStream(tmp,FileMode.CreateNew))input.CopyTo(output);
                            File.Move(tmp,dest);
                        }
                        using(var input=e.Open())using(var disk=File.OpenRead(dest))
                            if(Digest(input)!=Digest(disk))return 4;
                    }
                }
            }
            Console.WriteLine("WINDOW_DIGEST");
            return 0;
        } catch(Exception){return 5;}
    }

    static void Open(string dir) {
        dir=Path.GetFullPath(dir).TrimEnd('\\');
        CheckLocation(dir);
        if(File.Exists(EntryPath(dir,".aihub-removing")))return;
        var info = new ProcessStartInfo(Path.Combine(dir,@"MyHub\runtime\Scripts\python.exe"),"-I -B -X utf8 updates.py launch");
        info.WorkingDirectory=dir; info.UseShellExecute=false; info.CreateNoWindow=true;
        Process.Start(info);
    }
    static void CheckLocation(string dir) {
        if(dir.StartsWith(@"\\") || dir.Length>116 || Path.GetPathRoot(dir)==dir ||
           new DriveInfo(Path.GetPathRoot(dir)).DriveType!=DriveType.Fixed)throw new IOException();
        for(var p=new DirectoryInfo(dir);p!=null;p=p.Parent)
            if(p.Exists && (p.Attributes & FileAttributes.ReparsePoint)!=0)throw new IOException();
    }
    static string Digest(Stream s) {
        using(var alg=SHA256.Create())return BitConverter.ToString(alg.ComputeHash(s)).Replace("-","");
    }
    static string EntryPath(string dir,string name){
        string p=Path.GetFullPath(Path.Combine(dir,name));
        if(!p.StartsWith(dir+Path.DirectorySeparatorChar,StringComparison.OrdinalIgnoreCase))throw new InvalidDataException();
        for(var parent=new DirectoryInfo(Path.GetDirectoryName(p));parent!=null;parent=parent.Parent)
            if(parent.Exists && (parent.Attributes & FileAttributes.ReparsePoint)!=0)throw new InvalidDataException();
        if(File.Exists(p)&&(File.GetAttributes(p)&FileAttributes.ReparsePoint)!=0)throw new InvalidDataException();
        return p;
    }
    void Advance(int value) {
        if(message==15)help.Text=L[15]+"   "+value+"%";
        progress.Value=value;progress.Refresh();Application.DoEvents();
    }
#if ONLINE
    // Each public dependency is pinned at build time. Never execute a partial download.
    static string[][] packages = PACKAGE_DATA;
    void Fetch(string dir,string relative,string url,string sha) {
        string path=EntryPath(dir,relative);
        if(File.Exists(path)){
            using(var f=File.OpenRead(path))if(Digest(f)==sha)return;
            throw new InvalidDataException();
        }
        Directory.CreateDirectory(Path.GetDirectoryName(path));
        string temp=path+"."+Guid.NewGuid().ToString("N")+".part";
        try {
            using(var wc=new WebClient()){
                var job=wc.DownloadFileTaskAsync(new Uri(url),temp);
                while(!job.IsCompleted){ Application.DoEvents(); System.Threading.Thread.Sleep(35); }
                job.GetAwaiter().GetResult();
            }
            using(var f=File.OpenRead(temp))if(Digest(f)!=sha)throw new InvalidDataException();
            File.Move(temp,path);
        } finally {if(File.Exists(temp))File.Delete(temp);}
    }
    void PrepareRuntime(string dir) {
        int files=0;
        const string name="python.nupkg";
        const string sha="0EB85C2DFCCCCF1B17352DE4C397F69194035B7D37149EACC16F1147D93DE3B8";
        string archive=EntryPath(dir,name);
        ServicePointManager.SecurityProtocol=SecurityProtocolType.Tls12;
        Fetch(dir,name,"https://api.nuget.org/v3-flatcontainer/python/3.12.10/python.3.12.10.nupkg",sha);
        using(var raw=File.OpenRead(archive)){
            if(Digest(raw)!=sha)throw new InvalidDataException();
            raw.Position=0;
            using(var zip=new ZipArchive(raw,ZipArchiveMode.Read)){
                foreach(var e in zip.Entries){
                    if(!e.FullName.StartsWith("tools/",StringComparison.Ordinal)||e.Name=="")continue;
                    string path=EntryPath(dir,"Python/"+e.FullName.Substring(6));
                    if(File.Exists(path)){
                        using(var local=File.OpenRead(path))using(var source=e.Open())
                            if(Digest(local)!=Digest(source))throw new InvalidDataException();
                    } else{
                        Directory.CreateDirectory(Path.GetDirectoryName(path));
                        string temp=path+"."+Guid.NewGuid().ToString("N")+".part";
                        using(var dest=File.OpenWrite(temp))using(var source=e.Open())source.CopyTo(dest);
                        File.Move(temp,path);
                    }
                    if(++files%50==0)Application.DoEvents();
                }
            }
        }
        int count=0;
        foreach(var item in packages){
            Fetch(dir,item[0],item[1],item[2]);
            Advance(53+32*++count/packages.Length);
        }
    }
#endif
    void RunManager(string dir,string action) {
        var info=new ProcessStartInfo(Path.Combine(dir,@"Python\python.exe"),"-I -B -X utf8 manage.py "+action+" MyHub");
        info.WorkingDirectory=dir; info.CreateNoWindow=true; info.UseShellExecute=false;
        info.EnvironmentVariables["PIP_NO_INDEX"]="1";
        using(var p=Process.Start(info)) {
            while(!p.WaitForExit(125)) Application.DoEvents();
            if(p.ExitCode!=0)throw new IOException();
        }
    }
    // Accept only published bytes or this build. Never enumerate user data.
    // After interruption each destination is either the old or the new file.
    bool Upgrade(string dir,ZipArchive zip) {
        var previous=OLD_FILES;
        var later=VERSION_024; var recent=VERSION_025; var last=VERSION_026; var current27=VERSION_027; var current28=VERSION_028; var current30=VERSION_030;
        var changes=new List<ZipArchiveEntry>();
        foreach(var e in zip.Entries){
            string path=EntryPath(dir,e.FullName);
            if(Directory.Exists(path))throw new InvalidDataException();
            if(File.Exists(path)){
                string current,old;
                using(var f=File.OpenRead(path))current=Digest(f);
                using(var f=e.Open())if(Digest(f)==current)continue;
                if((!previous.TryGetValue(e.FullName,out old)||current!=old) &&
                   (!later.TryGetValue(e.FullName,out old)||current!=old) && (!recent.TryGetValue(e.FullName,out old)||current!=old) && (!last.TryGetValue(e.FullName,out old)||current!=old) && (!current27.TryGetValue(e.FullName,out old)||current!=old) && (!current28.TryGetValue(e.FullName,out old)||current!=old) &&
                   (!current30.TryGetValue(e.FullName,out old)||current!=old))
                    throw new InvalidDataException();
                previous[e.FullName]=current;
            }
            changes.Add(e);
        }
        if(changes.Count==0)return false;
        string backup=Path.Combine(dir,"Previous-"+Guid.NewGuid().ToString("N"));
        var undo=new Stack<Action>();
        try {
            foreach(var e in changes){
                string path=EntryPath(dir,e.FullName),copy=EntryPath(backup,e.FullName);
                string temp=path+"."+Guid.NewGuid().ToString("N")+".tmp";
                Directory.CreateDirectory(Path.GetDirectoryName(path));
                try{
                    using(var source=e.Open())using(var f=new FileStream(temp,FileMode.CreateNew))source.CopyTo(f);
                    using(var f=File.OpenRead(temp))using(var source=e.Open())
                        if(Digest(f)!=Digest(source))throw new InvalidDataException();
                    if(File.Exists(path)){
                        Directory.CreateDirectory(Path.GetDirectoryName(copy));
                        using(var f=File.OpenRead(path))if(Digest(f)!=previous[e.FullName])throw new InvalidDataException();
                        File.Replace(temp,path,copy);
                        undo.Push(()=>File.Replace(copy,path,null));
                    }else{
                        File.Move(temp,path);
                        undo.Push(()=>File.Delete(path));
                    }
                }finally{if(File.Exists(temp))File.Delete(temp);}
            }
        } catch {
            while(undo.Count>0)undo.Pop()();
            throw;
        }
        return true;
    }
    void Execute(string mode) {
        if(running)return;
        string dir;
        try{dir=Path.GetFullPath(folder.Text.Trim()).TrimEnd('\\');CheckLocation(dir);}
        catch{ShowStatus(11);return;}
        if(mode=="remove"){
            try{
                running=true;
                if(RemoveDialog(dir,L)){ShowStatus(-1);launch.Visible=false;CloseAfterRemoval();}
            }catch(Exception){ShowStatus(11);}
            finally{running=false;}
            return;
        }
        running=true;
        foreach(Control c in new Control[]{install,remove,recover,launch,browse,desktop,folder,language})c.Enabled=false;
        launch.Visible=false;
        ShowStatus(15);Advance(1);
        try {
            string marker=EntryPath(dir,"Community.id");
            if(File.Exists(EntryPath(dir,".aihub-removing")))throw new IOException();
            var alias=EntryPath(dir,"aihub.cmd");
            if(File.Exists(alias) && File.ReadAllText(alias)!=CliText){ShowStatus(12);return;}
            bool existing=Directory.Exists(dir);
            if(File.Exists(dir) || (existing&&(!File.Exists(marker)||File.ReadAllText(marker)!=Stamp)) ||
               (!existing&&mode!="install")){ShowStatus(12);return;}
            if(mode=="install"&&new DriveInfo(Path.GetPathRoot(dir)).AvailableFreeSpace<1073741824L){ShowStatus(13);return;}
            using(var raw=Assembly.GetExecutingAssembly().GetManifestResourceStream("payload")){
                if(Digest(raw)!="ARCHIVE_DIGEST")throw new InvalidDataException();
                raw.Position=0;
                using(var zip=new ZipArchive(raw,ZipArchiveMode.Read)){
                    if(existing && mode=="install" &&
                       File.Exists(EntryPath(dir,"MyHub/installation.json")) &&
                       File.Exists(EntryPath(dir,"MyHub/runtime/Scripts/python.exe")) &&
                       File.Exists(EntryPath(dir,"Python/python.exe")) &&
                       !File.Exists(EntryPath(dir,"MyHub/update.pending")) && Upgrade(dir,zip)){
                        Register(dir,desktop.Checked);ShowStatus(10);Advance(100);return;
                    }
                    string stage=existing?dir:dir+"."+Guid.NewGuid().ToString("N")+".part";
                    if(!existing)Directory.CreateDirectory(stage);
                    CheckLocation(dir);
                    int n=0;
                    foreach(var e in zip.Entries){
                        string path=EntryPath(stage,e.FullName);
                        if(File.Exists(path)){
                            using(var source=e.Open())using(var local=File.OpenRead(path))
                                if(Digest(source)!=Digest(local)){ShowStatus(12);return;}
                        } else {
                            Directory.CreateDirectory(Path.GetDirectoryName(path));
                            using(var source=e.Open())using(var dest=new FileStream(path,FileMode.CreateNew))source.CopyTo(dest);
                        }
                        if(++n%20==0)Advance(5+40*n/zip.Entries.Count);
                    }
                    if(!existing){
                        File.WriteAllText(Path.Combine(stage,"Community.id"),Stamp);
                        Directory.Move(stage,dir);
                    }
                    Advance(50);
#if ONLINE
                    PrepareRuntime(dir);
#endif
                    Advance(90);progress.Style=ProgressBarStyle.Marquee;
                    RunManager(dir,mode);
                    Register(dir,desktop.Checked);
                    ShowStatus(10);
                    Advance(100);
                }
            }
        } catch(Exception e){
            ShowStatus(11);
            result.Text+="  ("+e.GetType().Name+")";
        } finally{
            progress.Style=ProgressBarStyle.Blocks;
            running=false;
            foreach(Control c in new Control[]{install,remove,recover,launch,browse,desktop,folder,language})c.Enabled=true;
            Page();
        }
    }
    void CloseAfterRemoval(){BeginInvoke((Action)Close);}
    Label title=new Label(),brand=new Label();
    Button more=new Button(),cancel=new Button();
    FlowLayoutPanel options=new FlowLayoutPanel(), body=new FlowLayoutPanel(), actions=new FlowLayoutPanel();
    bool expanded=false;
    bool Found(){
        try{return File.ReadAllText(EntryPath(Path.GetFullPath(folder.Text.Trim()),"Community.id"))==Stamp;}
        catch{return false;}
    }
    void ShowStatus(int key){
        message=key; result.Text=key<0?"":L[key];Page();
    }
    void Page(){
        bool busy=message==15, complete=message==10, idle=!busy&&!complete, found=Found();
        bool installed=found && File.Exists(Path.Combine(folder.Text.Trim(),"Start.exe"));
        bool pending=found && File.Exists(Path.Combine(folder.Text.Trim(),"MyHub","update.pending"));
        bool failed=message>=11 && message<=13;
        SuspendLayout();body.SuspendLayout();actions.SuspendLayout();
        title.Text=complete?"✓  "+L[26]:busy?L[25]:failed?L[31]:found?L[30]:L[24];
        title.ForeColor=complete?Color.FromArgb(16,119,86):ForeColor;
        help.Text=complete?L[32]:busy?L[15]:found?folder.Text:L[3];
        help.Visible=!failed;
        result.Visible=failed;
        progress.Visible=busy;
        more.Visible=idle;more.Text=(expanded?"−  ":"+  ")+L[27];
        options.Visible=idle&&expanded;
        policy.Visible=idle&&expanded;
        caution.Visible=idle;
        install.Visible=idle&&!pending&&(!installed||expanded||failed);
        install.Text=found?L[5]:L[28];
        remove.Visible=idle&&found&&expanded&&File.Exists(Path.Combine(folder.Text.Trim(),"MyHub","installation.json"));
        recover.Visible=idle&&pending;
        launch.Visible=complete||(installed&&idle&&!pending&&!failed&&!expanded);
        cancel.Visible=!busy;cancel.Text=complete?L[29]:L[17];
        language.Enabled=!busy;
        AcceptButton=complete||installed&&!pending&&!expanded&&!failed?launch:pending?recover:install;
        if(complete){
            if(WindowState==FormWindowState.Normal)
                Height=Math.Min(Screen.FromControl(this).WorkingArea.Height,Height-ClientSize.Height+314*head.Height/70);
            launch.Focus();
        }
        actions.ResumeLayout();body.ResumeLayout();ResumeLayout();
    }
    void Translate(){
        policy.Text=L[2];caution.Text=L[19];desktop.Text=L[7];remove.Text=L[8];
        recover.Text=L[14];launch.Text=L[10];browse.Text=L[18];folder.AccessibleName=L[4];
        ShowStatus(message);
    }
    Panel head;
    Community(){
        Text=Product+" · "+Release;Font=new Font("Segoe UI",10);
        AutoScaleDimensions=new SizeF(96,96);AutoScaleMode=AutoScaleMode.Dpi;
        StartPosition=FormStartPosition.CenterScreen;
        ClientSize=new Size(680,386);MinimumSize=new Size(480,320);BackColor=Color.White;ForeColor=Color.FromArgb(24,35,59);
        var blue=Color.FromArgb(67,64,193);
        head=new Panel{Dock=DockStyle.Top,Width=680,Height=70,BackColor=Color.FromArgb(242,244,253)};
        brand.Text="◆  AI Hub   ·   Community";brand.Font=new Font("Segoe UI",13,FontStyle.Bold);brand.ForeColor=blue;brand.AutoSize=true;brand.Location=new Point(30,21);
        language.DropDownStyle=ComboBoxStyle.DropDownList;language.SetBounds(484,21,160,30);language.AccessibleName="Language";
        head.Controls.AddRange(new Control[]{brand,language});language.Anchor=AnchorStyles.Right|AnchorStyles.Top;
        foreach(var row in catalog)language.Items.Add(row[0]);
        body.Dock=DockStyle.Fill;body.AutoScroll=true;body.Padding=new Padding(29,18,12,12);body.WrapContents=false;body.FlowDirection=FlowDirection.TopDown;
        foreach(var label in new[]{title,help,caution,result,policy}){
            label.UseMnemonic=false;label.AutoSize=true;label.MaximumSize=new Size(599,0);label.Margin=new Padding(3,5,3,8);
            label.ForeColor=Color.FromArgb(67,79,105);
        }
        title.Font=new Font("Segoe UI",18,FontStyle.Bold);
        caution.Font=policy.Font=new Font("Segoe UI",9);result.ForeColor=Color.Maroon;
        options.AutoSize=true;options.FlowDirection=FlowDirection.TopDown;options.WrapContents=false;
        var path=new FlowLayoutPanel{AutoSize=true,WrapContents=false};
        folder.Width=440;folder.Text=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),Product);
        folder.Margin=new Padding(3,9,5,3);
        path.Controls.AddRange(new Control[]{folder,browse});
        desktop.AutoSize=true;options.Controls.AddRange(new Control[]{path,desktop,policy});
        progress.Width=582;progress.Height=9;progress.Margin=new Padding(3,20,3,8);
        actions.FlowDirection=FlowDirection.RightToLeft;actions.Dock=DockStyle.Bottom;
        actions.Padding=new Padding(10,12,23,9);actions.Height=78;actions.AutoScroll=true;actions.BackColor=Color.FromArgb(247,248,252);
        foreach(var btn in new[]{install,recover,remove,browse,launch,more,cancel}){
            btn.AutoSize=true;btn.FlatStyle=FlatStyle.Flat;btn.Padding=new Padding(11,5,11,5);btn.BackColor=Color.White;btn.Cursor=Cursors.Hand;
            btn.FlatAppearance.BorderColor=Color.FromArgb(211,217,232);btn.Margin=new Padding(5,4,5,4);
        }
        foreach(var btn in new[]{install,recover,launch}){
            btn.BackColor=blue;btn.ForeColor=Color.White;btn.FlatAppearance.BorderSize=0;
        }
        more.FlatAppearance.BorderSize=0;more.ForeColor=blue;more.Padding=new Padding(0,3,3,3);
        remove.ForeColor=Color.Maroon;
        actions.Controls.AddRange(new Control[]{launch,recover,install,cancel});
        body.Controls.AddRange(new Control[]{title,help,result,progress,more,options,caution,remove});
        Controls.Add(body);Controls.Add(actions);Controls.Add(head);
        more.Click+=(s,e)=>{
            expanded=!expanded;
            if(WindowState==FormWindowState.Normal){
                var area=Screen.FromControl(this).WorkingArea;
                int goal=(expanded?580:386)*head.Height/70;
                Height=Math.Min(area.Height,Height-ClientSize.Height+goal);
                Top=Math.Max(area.Top,Math.Min(Top,area.Bottom-Height));
            }
            Page();
            if(expanded){folder.Focus();body.ScrollControlIntoView(desktop);}
        };
        cancel.Click+=(s,e)=>Close();CancelButton=cancel;
        folder.TextChanged+=(s,e)=>{if(language.SelectedIndex>=0)ShowStatus(-1);};
        language.SelectedIndexChanged+=(s,e)=>Translate();
        string code=CultureInfo.CurrentUICulture.TwoLetterISOLanguageName;
        language.SelectedIndex=Math.Max(0,Array.FindIndex(tags,x=>x.Split('-')[0]==code));
        browse.Click+=(s,e)=>{using(var dialog=new FolderBrowserDialog()){
            dialog.Description=L[4];if(dialog.ShowDialog()==DialogResult.OK)folder.Text=
                File.Exists(Path.Combine(dialog.SelectedPath,"Community.id"))?dialog.SelectedPath:Path.Combine(dialog.SelectedPath,Product);
        }};
        install.Click+=(s,e)=>Execute("install");remove.Click+=(s,e)=>Execute("remove");
        recover.Click+=(s,e)=>Execute("recover");launch.Click+=(s,e)=>{try{Open(folder.Text.Trim());Close();}catch{ShowStatus(11);}};
        FormClosing+=(s,e)=>{if(running)e.Cancel=true;};
        Shown+=(s,e)=>{var area=Screen.FromControl(this).WorkingArea;Size=new Size(Math.Min(Width,area.Width),Math.Min(Height,area.Height));CenterToScreen();};
    }
}
