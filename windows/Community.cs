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

class Community : Form {
    const string Product = "AI Hub Community";
    const string Stamp = "AIHub.Community.0.2.3";
    static string[] tags = { "en","ko","ja","zh-CN","de","fr","es","pt-BR" };
    static string[][] catalog = CATALOG_DATA;
    string[] L { get { return catalog[language.SelectedIndex]; } }
    ComboBox language = new ComboBox();
    TextBox folder = new TextBox();
    Label policy = new Label(), help = new Label(), result = new Label(), caution = new Label();
    CheckBox menu = new CheckBox(), desktop = new CheckBox();
    Button browse = new Button(), install = new Button(), remove = new Button(), recover = new Button(), launch = new Button();
    ProgressBar progress = new ProgressBar();
    bool running;
    int message = -1;

    [STAThread] static int Main() {
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
#if SETUP
        Application.Run(new Community());
        return 0;
#else
        if(Environment.GetCommandLineArgs().Length==2 && Environment.GetCommandLineArgs()[1]=="--prepare-window")return PrepareWindow();
        try { Open(AppDomain.CurrentDomain.BaseDirectory); return 0; }
        catch(Exception e) { MessageBox.Show(e.Message,Product);return 2; }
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
        CheckLocation(dir);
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
    void PrepareRuntime(string dir,bool deleting,List<string> files) {
        const string name="python.nupkg";
        const string sha="0EB85C2DFCCCCF1B17352DE4C397F69194035B7D37149EACC16F1147D93DE3B8";
        string archive=EntryPath(dir,name);
        ServicePointManager.SecurityProtocol=SecurityProtocolType.Tls12;
        if(!deleting)Fetch(dir,name,"https://api.nuget.org/v3-flatcontainer/python/3.12.10/python.3.12.10.nupkg",sha);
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
                    } else if(!deleting){
                        Directory.CreateDirectory(Path.GetDirectoryName(path));
                        string temp=path+"."+Guid.NewGuid().ToString("N")+".part";
                        using(var dest=File.OpenWrite(temp))using(var source=e.Open())source.CopyTo(dest);
                        File.Move(temp,path);
                    }
                    files.Add(path);
                    if(files.Count%50==0)Application.DoEvents();
                }
            }
        }
        files.Add(archive);
        int count=0;
        foreach(var item in packages){
            string path=EntryPath(dir,item[0]);
            if(!deleting)Fetch(dir,item[0],item[1],item[2]);
            else if(File.Exists(path))using(var f=File.OpenRead(path))if(Digest(f)!=item[2])throw new InvalidDataException();
            files.Add(path);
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
    void Links(string dir,bool deleting) {
        string target=Path.Combine(dir,"Start.exe");
        foreach(var choice in new[]{menu,desktop}){
            if(!deleting&&!choice.Checked)continue;
            string home=Environment.GetFolderPath(choice==menu?Environment.SpecialFolder.Programs:Environment.SpecialFolder.DesktopDirectory);
            if(String.IsNullOrEmpty(home))continue;
            string link=Path.Combine(home,Product+".lnk");
            if(deleting&&!File.Exists(link))continue;
            if(!deleting&&File.Exists(link))continue;
            dynamic shell=Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
            dynamic item=shell.CreateShortcut(link);
            if(deleting){
                if(item.Description==Stamp && String.Equals((string)item.TargetPath,target,StringComparison.OrdinalIgnoreCase)
                    && String.IsNullOrEmpty((string)item.Arguments))File.Delete(link);
            } else {
                item.TargetPath=target;item.WorkingDirectory=dir;item.Description=Stamp;item.Save();
            }
        }
    }
    // Accept only published bytes or this build. Never enumerate user data.
    // After interruption each destination is either the old or the new file.
    bool Upgrade(string dir,ZipArchive zip) {
        var previous=OLD_FILES;
        var later=VERSION_024; var recent=VERSION_025; var last=VERSION_026;
        var changes=new List<ZipArchiveEntry>();
        foreach(var e in zip.Entries){
            string path=EntryPath(dir,e.FullName);
            if(Directory.Exists(path))throw new InvalidDataException();
            if(File.Exists(path)){
                string current,old;
                using(var f=File.OpenRead(path))current=Digest(f);
                using(var f=e.Open())if(Digest(f)==current)continue;
                if((!previous.TryGetValue(e.FullName,out old)||current!=old) &&
                   (!later.TryGetValue(e.FullName,out old)||current!=old) && (!recent.TryGetValue(e.FullName,out old)||current!=old) && (!last.TryGetValue(e.FullName,out old)||current!=old))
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
        bool deleting=mode=="remove";
        if(deleting&&MessageBox.Show(this,L[8]+"?\n"+dir+"\n\n"+L[9],Product,MessageBoxButtons.YesNo,
            MessageBoxIcon.Question,MessageBoxDefaultButton.Button2)!=DialogResult.Yes)return;
        running=true;
        foreach(Control c in new Control[]{install,remove,recover,launch,browse,menu,desktop,folder,language})c.Enabled=false;
        launch.Visible=false;
        ShowStatus(15);Advance(1);
        try {
            string marker=Path.Combine(dir,"Community.id");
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
                        ShowStatus(10);launch.Visible=true;Advance(100);return;
                    }
                    string stage=existing?dir:dir+"."+Guid.NewGuid().ToString("N")+".part";
                    if(!existing)Directory.CreateDirectory(stage);
                    CheckLocation(dir);
                    var files=new List<string>();
                    int n=0;
                    foreach(var e in zip.Entries){
                        string path=EntryPath(stage,e.FullName);
                        if(File.Exists(path)){
                            using(var source=e.Open())using(var local=File.OpenRead(path))
                                if(Digest(source)!=Digest(local)){ShowStatus(12);return;}
                        } else if(!deleting) {
                            Directory.CreateDirectory(Path.GetDirectoryName(path));
                            using(var source=e.Open())using(var dest=new FileStream(path,FileMode.CreateNew))source.CopyTo(dest);
                        }
                        files.Add(path);
                        if(++n%20==0)Advance(5+40*n/zip.Entries.Count);
                    }
                    if(!existing){
                        File.WriteAllText(Path.Combine(stage,"Community.id"),Stamp);
                        Directory.Move(stage,dir);
                    }
                    Advance(50);
#if ONLINE
                    PrepareRuntime(dir,deleting,files);
#endif
                    progress.Style=ProgressBarStyle.Marquee;
                    if(deleting){
                        if(File.Exists(Path.Combine(dir,@"MyHub\runtime\Lib\site-packages\aihub\__init__.py")))RunManager(dir,"remove");
                        Links(dir,true);
                        foreach(string file in files)if(File.Exists(file))File.Delete(file);
                        ShowStatus(16);
                    } else {
                        RunManager(dir,mode);
                        if(mode=="install")Links(dir,false);
                        ShowStatus(10); launch.Visible=true;
                    }
                    Advance(100);
                }
            }
        } catch(Exception e){
            ShowStatus(11);
            result.Text+="  ("+e.GetType().Name+")";
        } finally{
            progress.Style=ProgressBarStyle.Blocks;
            running=false;
            foreach(Control c in new Control[]{install,remove,recover,launch,browse,menu,desktop,folder,language})c.Enabled=true;
        }
    }
    void ShowStatus(int key){message=key;result.Text=key<0?"":L[key];}
    void Translate(){
        policy.Text=L[2]; help.Text=L[4]+"\n"+L[3];caution.Text=L[19]+"\n"+L[9];
        install.Text=L[5];menu.Text=L[6];desktop.Text=L[7];remove.Text=L[8];
        recover.Text=L[14];launch.Text=L[10];browse.Text=L[18];folder.AccessibleName=L[4];
        ShowStatus(message);
    }
    Community(){
        Text=Product+" · 0.2.7"; Font=new Font("Segoe UI",10);
        AutoScaleMode=AutoScaleMode.Dpi; StartPosition=FormStartPosition.CenterScreen;
        ClientSize=new Size(680,620); BackColor=Color.White; ForeColor=Color.FromArgb(26,38,70);
        var panel=new FlowLayoutPanel{Dock=DockStyle.Fill,AutoScroll=true,Padding=new Padding(22),WrapContents=false,FlowDirection=FlowDirection.TopDown};
        Controls.Add(panel);
        var heading=new Label{Text=Product,Font=new Font("Segoe UI",18,FontStyle.Bold),AutoSize=true};
        panel.Controls.Add(heading);
        language.DropDownStyle=ComboBoxStyle.DropDownList;language.Width=230;language.AccessibleName="Language";
        foreach(var row in catalog)language.Items.Add(row[0]);
        panel.Controls.Add(language);
        foreach(var label in new[]{policy,help,caution,result}){
            label.AutoSize=true;label.MaximumSize=new Size(596,0);label.Margin=new Padding(4,9,4,6);
        }
        panel.Controls.Add(policy);panel.Controls.Add(help);
        folder.Width=466;folder.Text=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),Product);
        folder.TextChanged+=(s,e)=>{launch.Visible=false;ShowStatus(-1);};
        foreach(var c in new Control[]{browse,menu,desktop,install,remove,recover,launch}){
            c.AutoSize=true;c.Padding=new Padding(6,4,6,4);
        }
        foreach(var btn in new[]{launch,install}){
            btn.BackColor=Color.FromArgb(74,58,191);btn.ForeColor=Color.White;btn.FlatStyle=FlatStyle.Flat;
        }
        foreach(var row in new[]{new Control[]{folder,browse},new Control[]{menu,desktop},new Control[]{install,remove},new Control[]{recover}}){
            var group=new FlowLayoutPanel{AutoSize=true,MaximumSize=new Size(608,0)};
            group.Controls.AddRange(row);panel.Controls.Add(group);
            if(row[0]==menu)panel.Controls.Add(caution);
        }
        progress.Width=580;progress.Height=12;panel.Controls.Add(progress);panel.Controls.Add(result);
        panel.Controls.Add(launch);launch.Visible=false;
        language.SelectedIndexChanged+=(s,e)=>Translate();
        string code=CultureInfo.CurrentUICulture.TwoLetterISOLanguageName;
        language.SelectedIndex=Math.Max(0,Array.FindIndex(tags,x=>x.Split('-')[0]==code));
        browse.Click+=(s,e)=>{using(var dialog=new FolderBrowserDialog()){
            dialog.Description=L[4];if(dialog.ShowDialog()==DialogResult.OK)folder.Text=
                File.Exists(Path.Combine(dialog.SelectedPath,"Community.id"))?dialog.SelectedPath:Path.Combine(dialog.SelectedPath,Product);
        }};
        install.Click+=(s,e)=>Execute("install");remove.Click+=(s,e)=>Execute("remove");
        recover.Click+=(s,e)=>Execute("recover");launch.Click+=(s,e)=>{try{Open(folder.Text);Close();}catch{ShowStatus(11);}};
        FormClosing+=(s,e)=>{if(running)e.Cancel=true;};
        var area=Screen.FromControl(this).WorkingArea;
        Size=new Size(Math.Min(Width,area.Width),Math.Min(Height,area.Height));
    }
}
