using Microsoft.Win32;
using System.Text.RegularExpressions;
using System.Threading;
using System.Runtime.InteropServices;

// Compiled into both the installer and the existing signed desktop payload.
// Never use a directory supplied by the registry as a recursive deletion target.
partial class Community {
    const string Release = "0.3.1";
    const string ProgramsKey = @"Software\Microsoft\Windows\CurrentVersion\Uninstall\";
    static string InstallId(string home) {
        using(var stream=new MemoryStream(Encoding.UTF8.GetBytes(home.ToUpperInvariant())))
            return Digest(stream).Substring(0,20);
    }
    static string KeyName(string home){return ProgramsKey+"AIHubCommunity-"+InstallId(home);}
    static bool Same(string a,string b){return String.Equals(a,b,StringComparison.OrdinalIgnoreCase);}
    static string SingleHome(string fallback){
        string found=null;
        using(var list=Registry.CurrentUser.OpenSubKey(ProgramsKey.TrimEnd('\\'))){
            if(list==null)return fallback;
            foreach(string name in list.GetSubKeyNames()){
                if(!name.StartsWith("AIHubCommunity-",StringComparison.OrdinalIgnoreCase))continue;
                using(var key=list.OpenSubKey(name)){
                    string path=key.GetValue("InstallLocation") as string;
                    if(path==null || !Same(KeyName(path),ProgramsKey+name) || found!=null)throw new InvalidDataException();
                    Validate(path);
                    found=path;
                }
            }
        }
        return found??fallback;
    }
    static string StartPath(string dir){return EntryPath(dir,"Start.exe");}
    static void Validate(string home,bool retained=false) {
        CheckLocation(home);
        if(!Same(home,Path.GetFullPath(home)) ||
           File.ReadAllText(EntryPath(home,"Community.id"))!=Stamp ||
           !File.Exists(EntryPath(home,@"MyHub\installation.json")) ||
           (!retained && !File.Exists(StartPath(home))))throw new InvalidDataException();
    }
    [ComImport,Guid("000214F9-0000-0000-C000-000000000046"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    interface IShellLinkW {
        void GetPath([Out,MarshalAs(UnmanagedType.LPWStr)] StringBuilder p,int n,IntPtr data,uint flags);
        void GetIDList(out IntPtr p);
        void SetIDList(IntPtr p);
        void GetDescription([Out,MarshalAs(UnmanagedType.LPWStr)] StringBuilder p,int n);
        void SetDescription([MarshalAs(UnmanagedType.LPWStr)] string text);
        void GetWorkingDirectory([Out,MarshalAs(UnmanagedType.LPWStr)] StringBuilder p,int n);
        void SetWorkingDirectory([MarshalAs(UnmanagedType.LPWStr)] string path);
        void GetArguments([Out,MarshalAs(UnmanagedType.LPWStr)] StringBuilder p,int n);
        void SetArguments([MarshalAs(UnmanagedType.LPWStr)] string text);
        void GetHotkey(out short key);
        void SetHotkey(short key);
        void GetShowCmd(out int cmd);
        void SetShowCmd(int cmd);
        void GetIconLocation([Out,MarshalAs(UnmanagedType.LPWStr)] StringBuilder p,int n,out int i);
        void SetIconLocation([MarshalAs(UnmanagedType.LPWStr)] string path,int i);
        void SetRelativePath([MarshalAs(UnmanagedType.LPWStr)] string path,uint flags);
        void Resolve(IntPtr window,uint flags);
        void SetPath([MarshalAs(UnmanagedType.LPWStr)] string path);
    }
    static bool Shortcut(string dir,Environment.SpecialFolder where,string name,bool remove) {
        string location=Environment.GetFolderPath(where,remove ? Environment.SpecialFolderOption.DoNotVerify : Environment.SpecialFolderOption.Create);
        if(String.IsNullOrEmpty(location))return false;
        string path=Path.Combine(location,name+".lnk");
        bool exists=File.Exists(path);
        if(!exists && remove)return true;
        if(exists && (File.GetAttributes(path)&FileAttributes.ReparsePoint)!=0)return false;
        var item=(IShellLinkW)Activator.CreateInstance(Type.GetTypeFromCLSID(new Guid("00021401-0000-0000-C000-000000000046")));
        var file=(System.Runtime.InteropServices.ComTypes.IPersistFile)item;
        if(exists) {
            var target=new StringBuilder(1024);var desc=new StringBuilder(1024);var args=new StringBuilder(1024);
            try {
                file.Load(path,0);
                item.GetPath(target,1024,IntPtr.Zero,4);item.GetDescription(desc,1024);item.GetArguments(args,1024);
            }catch(COMException){return false;}
            if(desc.ToString()!=Stamp || !Same(target.ToString(),StartPath(dir)) || args.Length!=0)return false;
            if(remove)File.Delete(path);
        } else {
            item.SetPath(StartPath(dir));item.SetWorkingDirectory(dir);item.SetDescription(Stamp);file.Save(path,true);
        }
        return true;
    }
    const string CliText="@echo off\r\nsetlocal DisableDelayedExpansion\r\n\"%~dp0Python\\python.exe\" -I -B -X utf8 \"%~dp0desktop.py\" --cli %*\r\nexit /b %errorlevel%\r\n";
    static void Register(string dir,bool desktopLink) {
        Validate(dir);
        if(File.Exists(EntryPath(dir,".aihub-removing")))return;
        string start=StartPath(dir);
        var cli=EntryPath(dir,"aihub.cmd");
        if(File.Exists(cli) && File.ReadAllText(cli)!=CliText)throw new InvalidDataException();
        if(!File.Exists(cli)){
            using(var output=new FileStream(cli,FileMode.CreateNew,FileAccess.Write)){
                var bytes=Encoding.ASCII.GetBytes(CliText);
                output.Write(bytes,0,bytes.Length);
            }
        }
        using(var k=Registry.CurrentUser.CreateSubKey(KeyName(dir))) {
            string existing=k.GetValue("InstallLocation") as string;
            if(existing!=null && !Same(existing,dir))throw new IOException();
            k.SetValue("InstallLocation",dir);
            k.SetValue("UninstallString","\""+start+"\" --uninstall");
            k.SetValue("QuietUninstallString","\""+start+"\" --quiet-uninstall");
            k.SetValue("DisplayIcon","\""+start+"\",0");
            k.SetValue("DisplayVersion",Release);
            k.SetValue("Publisher","Centurymin");
            k.SetValue("URLInfoAbout","https://aihub.centurymin.com/");
            k.SetValue("NoModify",1);k.SetValue("NoRepair",1);
            if(k.GetValue("InstallDate")==null)k.SetValue("InstallDate",DateTime.Now.ToString("yyyyMMdd",System.Globalization.CultureInfo.InvariantCulture));
            k.SetValue("DisplayName",Product);
        }
        string alt=Product+" ("+InstallId(dir).Substring(0,6)+")";
        if(!Shortcut(dir,Environment.SpecialFolder.Programs,Product,false)){
            if(!Shortcut(dir,Environment.SpecialFolder.Programs,alt,false))throw new IOException();
        }else Shortcut(dir,Environment.SpecialFolder.Programs,alt,true);
        if(desktopLink)Shortcut(dir,Environment.SpecialFolder.DesktopDirectory,Product,false);
    }
    static void Unregister(string dir) {
        Shortcut(dir,Environment.SpecialFolder.DesktopDirectory,Product,true);
        Shortcut(dir,Environment.SpecialFolder.Programs,Product,true);
        Shortcut(dir,Environment.SpecialFolder.Programs,Product+" ("+InstallId(dir).Substring(0,6)+")",true);
        using(var k=Registry.CurrentUser.OpenSubKey(KeyName(dir))) {
            if(k==null || !Same(k.GetValue("InstallLocation") as string,dir))return;
        }
        Registry.CurrentUser.DeleteSubKey(KeyName(dir),false);
    }
    static bool Owned(string dir){
        using(var k=Registry.CurrentUser.OpenSubKey(KeyName(dir)))
            return k!=null && Same(k.GetValue("InstallLocation") as string,dir);
    }
    static int Maintenance(string[] args) {
        string here=AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\');
        if(args.Length==2 && args[1]=="--register"){Register(here,false);return 0;}
        bool silent=args.Length==2 && args[1]=="--quiet-uninstall";
        if(silent || (args.Length==2 && args[1]=="--uninstall")){
            Validate(here);
            if(!Owned(here))throw new IOException();
            // The bootstrapper must leave the install tree before its own removal.
            string tmp=Path.Combine(Path.GetTempPath(),"AIHub-Remove-"+Guid.NewGuid().ToString("N")+".exe");
            File.Copy(Application.ExecutablePath,tmp,false);
            if(silent){
                string id=Guid.NewGuid().ToString("N");
                using(var done=new EventWaitHandle(false,EventResetMode.ManualReset,@"Local\AIHubDone-"+id))
                using(var worker=Process.Start(new ProcessStartInfo(tmp,"--quiet-remove \""+here+"\" "+id){
                    UseShellExecute=false,WorkingDirectory=Path.GetTempPath()})){
                    while(!done.WaitOne(100))if(worker.HasExited)return worker.ExitCode;
                    return 0;
                }
            }
            Process.Start(new ProcessStartInfo(tmp,"--remove-from \""+here+"\""){UseShellExecute=false,WorkingDirectory=Path.GetTempPath()});
            return 0;
        }
        bool quiet=args.Length==4 && args[1]=="--quiet-remove" && Regex.IsMatch(args[3],"^[a-f0-9]{32}$");
        if(!quiet && (args.Length!=3 || args[1]!="--remove-from"))return 2;
        string dir=args[2];
        Validate(dir);
        if(!Owned(dir) || Same(dir,here))throw new IOException();
        using(var own=File.OpenRead(Application.ExecutablePath))using(var target=File.OpenRead(StartPath(dir)))
            if(Digest(own)!=Digest(target))throw new IOException();
        if(quiet){
            using(var done=EventWaitHandle.OpenExisting(@"Local\AIHubDone-"+args[3])){
                RemoveOwned(dir,false,done);
            }
            return 0;
        }
        int index=Array.IndexOf(tags,System.Globalization.CultureInfo.CurrentUICulture.TwoLetterISOLanguageName);
        if(index<0)index=Array.FindIndex(tags,x=>x.Split('-')[0]==System.Globalization.CultureInfo.CurrentUICulture.TwoLetterISOLanguageName);
        return RemoveDialog(dir,catalog[Math.Max(0,index)])?0:1;
    }
    static bool RemoveDialog(string dir,string[] t) {
        using(var f=new Form {Text=Product+" · "+t[8],Font=new Font("Segoe UI",10),AutoScaleMode=AutoScaleMode.Dpi,
            StartPosition=FormStartPosition.CenterScreen,FormBorderStyle=FormBorderStyle.FixedDialog,
            MaximizeBox=false,MinimizeBox=false,AutoSize=true,AutoSizeMode=AutoSizeMode.GrowAndShrink,BackColor=Color.White}){
            var layout=new FlowLayoutPanel {AutoSize=true,FlowDirection=FlowDirection.TopDown,WrapContents=false,Padding=new Padding(22)};
            f.Controls.Add(layout);
            layout.Controls.Add(new Label {Text=Product+"  "+Release,Font=new Font("Segoe UI",15,FontStyle.Bold),AutoSize=true});
            foreach(string value in new[]{dir,t[9]})layout.Controls.Add(new Label{Text=value,UseMnemonic=false,AutoSize=true,MaximumSize=new Size(508,0),Margin=new Padding(3,9,3,9)});
            var wipe=new CheckBox{Text=t[20],AutoSize=true,MaximumSize=new Size(508,0),Margin=new Padding(3,9,3,9)};
            layout.Controls.Add(wipe);
            var status=new Label{AutoSize=true,MaximumSize=new Size(508,0),ForeColor=Color.Maroon};
            layout.Controls.Add(status);
            var buttons=new FlowLayoutPanel{AutoSize=true,FlowDirection=FlowDirection.RightToLeft,WrapContents=false};
            var cancel=new Button{Text=t[17],AutoSize=true,Padding=new Padding(8,4,8,4),DialogResult=DialogResult.Cancel};
            var go=new Button{Text=t[8],AutoSize=true,Padding=new Padding(8,4,8,4),BackColor=Color.FromArgb(74,58,191),ForeColor=Color.White,FlatStyle=FlatStyle.Flat};
            buttons.Controls.Add(cancel);buttons.Controls.Add(go);layout.Controls.Add(buttons);
            f.CancelButton=cancel;f.AcceptButton=cancel;
            bool working=false;
            f.FormClosing+=(s,e)=>{if(working)e.Cancel=true;};
            go.Click+=(s,e)=>{
                if(wipe.Checked && MessageBox.Show(f,t[21]+"\n\n"+Path.Combine(dir,"MyHub"),Product,MessageBoxButtons.YesNo,MessageBoxIcon.Warning,MessageBoxDefaultButton.Button2)!=DialogResult.Yes)return;
                working=true;buttons.Enabled=wipe.Enabled=false;status.Text=t[15];f.Refresh();
                try {
                    RemoveOwned(dir,wipe.Checked);
                    working=false;
                    MessageBox.Show(f,wipe.Checked?t[22]:t[16],Product,MessageBoxButtons.OK,MessageBoxIcon.Information);
                    f.DialogResult=DialogResult.OK;
                }catch(Exception ex) {
                    status.Text=t[23]+" ("+ex.GetType().Name+", "+ex.HResult.ToString("X8")+")";
                }finally{working=false;buttons.Enabled=wipe.Enabled=true;}
            };
            return f.ShowDialog()==DialogResult.OK;
        }
    }
    [DllImport("kernel32.dll",CharSet=CharSet.Unicode,SetLastError=true)]
    static extern Microsoft.Win32.SafeHandles.SafeFileHandle CreateFile(string path,uint access,uint share,IntPtr sa,uint disposition,uint flags,IntPtr template);
    static void EnsureTree(string p) {
        // Staging adds 41 characters. Preserve the extended path on every recursive call.
        if(!p.StartsWith(@"\\?\"))p=@"\\?\"+p;
        var a=File.GetAttributes(p);
        if((a&FileAttributes.ReparsePoint)!=0)throw new IOException();
        if((a&FileAttributes.Directory)!=0){
            foreach(var child in Directory.EnumerateFileSystemEntries(p))EnsureTree(child);
        }else{
            // A directory rename alone does not prove its children can be removed.
            // Ask for DELETE access without deleting, including for long paths.
            if((a&FileAttributes.ReadOnly)!=0)throw new UnauthorizedAccessException();
            using(var h=CreateFile(p,0x10000,7,IntPtr.Zero,3,0x00200000,IntPtr.Zero))
                if(h.IsInvalid)throw new IOException("File in use",Marshal.GetLastWin32Error());
        }
    }
    static void WaitUntilIdle(string dir) {
        var clock=Stopwatch.StartNew();
        do{
            Thread.Sleep(180);Application.DoEvents();
            try{
                foreach(string name in new[]{".desktop-updates/instance",".desktop-updates/windows",".desktop-updates/network",
                    "MyHub/maintenance.lock","MyHub/data/lock","Python/python.exe","Python/python312.dll","MyHub/runtime/Scripts/python.exe"}){
                    string p=EntryPath(dir,name);
                    if(File.Exists(p))using(File.Open(p,FileMode.Open,FileAccess.Read,FileShare.None)){}
                }
                if(File.Exists(EntryPath(dir,".desktop-updates/transaction")) || File.Exists(EntryPath(dir,"MyHub/update.pending")))throw new InvalidDataException();
                return;
            }catch(IOException){if(clock.Elapsed.TotalSeconds>18)throw;}
        }while(true);
    }
    static void RemoveOwned(string dir,bool wipe,EventWaitHandle done=null) {
        Validate(dir,wipe && !Owned(dir) && !File.Exists(StartPath(dir)));
        using(var signal=new FileStream(EntryPath(dir,".aihub-removing"),FileMode.CreateNew,FileAccess.Write,FileShare.Read,1,FileOptions.DeleteOnClose)){
            WaitUntilIdle(dir);
            var list=new List<string>();
            foreach(string name in Payload)if(File.Exists(EntryPath(dir,name)))list.Add(name);
            var cli=EntryPath(dir,"aihub.cmd");
            if(File.Exists(cli) && File.ReadAllText(cli)==CliText)list.Add("aihub.cmd");
            // Release the calling EXE only after the rest of the removal commits.
            if(done!=null)list.Remove("Start.exe");
            foreach(string name in new[]{"python.nupkg","Python","wheels",".desktop-updates","Pro-024","MyHub/runtime"})
                if(Directory.Exists(EntryPath(dir,name)) || File.Exists(EntryPath(dir,name)))list.Add(name);
            foreach(var path in Directory.GetDirectories(dir,"Previous-*")){
                string name=Path.GetFileName(path);
                if(Regex.IsMatch(name,@"^Previous-[a-fA-F0-9]{32}$"))list.Add(name);
            }
            foreach(var path in Directory.GetDirectories(EntryPath(dir,"MyHub"),"update-*")){
                string name=Path.GetFileName(path);
                if(Regex.IsMatch(name,@"^update-[a-fA-F0-9]{32}$") && File.Exists(EntryPath(dir,"MyHub/"+name+"/committed.json")) &&
                    Directory.Exists(EntryPath(dir,"MyHub/"+name+"/previous/Scripts")))list.Add("MyHub/"+name+"/previous");
            }
            if(wipe){
                list.RemoveAll(n=>n.StartsWith("MyHub/"));
                list.Add("MyHub");
                if(File.Exists(EntryPath(dir,"MyHub.language.json")))list.Add("MyHub.language.json");
                list.Add("Community.id");
            }
            var clock=Stopwatch.StartNew();
            for(;;){
                try{
                    foreach(var n in list)EnsureTree(EntryPath(dir,n));
                    break;
                }catch(IOException){
                    if(clock.Elapsed.TotalSeconds>12)throw;
                    Thread.Sleep(300);Application.DoEvents();
                }
            }
            // Move only owned paths, on the same volume. Roll back locked files before deleting anything.
            string stage=EntryPath(dir,".remove-"+Guid.NewGuid().ToString("N"));
            Directory.CreateDirectory(stage);
            var undo=new Stack<Action>();
            try{
                foreach(var n in list){
                    string from=EntryPath(dir,n),to=EntryPath(stage,n);
                    Directory.CreateDirectory(Path.GetDirectoryName(to));
                    if(Directory.Exists(from)){
                        for(int retry=0;;retry++){
                            try{Directory.Move(from,to);break;}
                            catch(IOException){if(retry==12)throw;Thread.Sleep(250);Application.DoEvents();}
                        }
                        undo.Push(()=>Directory.Move(to,from));
                    }else{
                        File.Move(from,to);
                        undo.Push(()=>File.Move(to,from));
                    }
                }
                EnsureTree(stage);
                Unregister(dir);
            } catch {
                while(undo.Count>0)undo.Pop()();
                Directory.Delete(@"\\?\"+stage,true);
                throw;
            }
            // Only this validated, private staging folder contains removal targets.
            Directory.Delete(@"\\?\"+stage,true);
            foreach(var sub in new[]{"ui","Notices/aihub_community-0.2.3-py3-none-any","Notices"}){
                var p=EntryPath(dir,sub);
                if(Directory.Exists(p)&&Directory.GetFileSystemEntries(p).Length==0)Directory.Delete(p);
            }
            if(done!=null){
                // The caller's mapped image can remain locked briefly after exit.
                done.Set();
                for(int retry=0;;retry++){
                    Thread.Sleep(120);
                    try{
                        using(var own=File.OpenRead(Application.ExecutablePath))
                        using(var target=File.OpenRead(StartPath(dir)))
                            if(Digest(own)!=Digest(target))throw new InvalidDataException();
                        File.Delete(StartPath(dir));
                        break;
                    }catch(UnauthorizedAccessException){if(retry==80)throw;}
                    catch(IOException){if(retry==80)throw;}
                }
            }
        }
        if(wipe){
            if(Directory.GetFileSystemEntries(dir).Length==0)Directory.Delete(dir);
            // Multiple installations may share device activation. Never erase a
            // file here. Only retire empty directories on a full uninstall.
            try {
                string local=Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
                if(!String.IsNullOrEmpty(local)){
                    foreach(var name in new[]{"AIHub/Billing","AIHub"}){
                        string path=EntryPath(local,name);
                        if(Directory.Exists(path) && (File.GetAttributes(path)&FileAttributes.ReparsePoint)==0 &&
                           Directory.GetFileSystemEntries(path).Length==0)Directory.Delete(path,false);
                    }
                }
            }catch(IOException){}catch(UnauthorizedAccessException){}
        }
    }
    static readonly string[] Payload=OWNED_PATHS;
}
