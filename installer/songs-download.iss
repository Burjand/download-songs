; songs-download.iss - the Windows installer (compiled by Inno Setup 6).
; Saved as UTF-8 WITH a BOM: without it, Inno Setup misreads the Spanish texts.
;
; Built by tools/build_release.py, which prepares BuildDir with:
;   python\   a private Python (with pip, without the app's packages)
;   app\      the app's files (the same as the ZIP)
;   bin\      ffmpeg, ffprobe, Deno
;
; yt-dlp and the other Python packages are NOT inside the installer: while
; installing, pip downloads them from PyPI (app\requirements.txt). If that
; fails (no internet), the app offers to download them when it opens.
;
; Installs for the current user only (no administrator rights needed), into
; AppData\Local\Programs\Songs download. It asks where the songs and
; links.txt should go (default: Music\Songs download) and writes that into
; app\installed.json, which machinery\paths.py reads. Uninstalling removes
; the program but never the songs, links.txt or settings.

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#ifndef BuildDir
  #define BuildDir "..\build\installer"
#endif
#define AppName "Songs download"
#define AppUserModelID "Burjand.SongsDownload"

[Setup]
; AppId identifies the app for upgrades and uninstalling: never change it.
AppId={{004B6824-7104-4C10-A1E9-AD2F434AD936}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=Burjand
AppPublisherURL=https://github.com/Burjand/download-songs
AppSupportURL=https://github.com/Burjand/download-songs/issues
AppUpdatesURL=https://github.com/Burjand/download-songs/releases
PrivilegesRequired=lowest
DefaultDirName={autopf}\{#AppName}
DisableProgramGroupPage=yes
UsedUserAreasWarning=no
LicenseFile=..\LICENSE
SetupIconFile=..\machinery\assets\icon.ico
UninstallDisplayIcon={app}\app\machinery\assets\icon.ico
UninstallDisplayName={#AppName}
OutputBaseFilename=Songs-download-setup-{#AppVersion}
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes
ShowLanguageDialog=auto

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[CustomMessages]
en.SongsCaption=Where should your songs go?
en.SongsDescription=Your songs and your links file (links.txt) will be kept here.
en.SongsText=The app creates a "music" folder for the songs and a links.txt file inside this folder. Uninstalling the app never deletes them.
es.SongsCaption=¿Dónde quieres guardar tus canciones?
es.SongsDescription=Aquí se guardarán tus canciones y tu archivo de enlaces (links.txt).
es.SongsText=La app crea dentro de esta carpeta una carpeta "music" para las canciones y un archivo links.txt. Desinstalar la app nunca los borra.
en.Downloading=Downloading yt-dlp and the other parts the app needs from PyPI (about a minute)...
es.Downloading=Descargando de PyPI yt-dlp y las demás partes que la app necesita (cerca de un minuto)...
en.DownloadFailed=The parts the app needs couldn't be downloaded. Is the internet connected?%n%nRetry: try again now.%nCancel: finish without them; the app offers to download them when it opens.
es.DownloadFailed=No se pudieron descargar las partes que la app necesita. ¿Hay conexión a internet?%n%nReintentar: intentarlo otra vez ahora.%nCancelar: terminar sin ellas; la app ofrece descargarlas al abrirse.

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[InstallDelete]
; An update replaces the program completely, so no old file (for example an
; older yt-dlp left by pip) can be mixed with the new ones.
Type: filesandordirs; Name: "{app}\python"
Type: filesandordirs; Name: "{app}\app"
Type: filesandordirs; Name: "{app}\bin"

[Files]
Source: "{#BuildDir}\python\*"; DestDir: "{app}\python"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#BuildDir}\app\*"; DestDir: "{app}\app"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#BuildDir}\bin\*"; DestDir: "{app}\bin"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\app\songs download.pyw"""; WorkingDir: "{app}\app"; IconFilename: "{app}\app\machinery\assets\icon.ico"; AppUserModelID: "{#AppUserModelID}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\app\songs download.pyw"""; WorkingDir: "{app}\app"; IconFilename: "{app}\app\machinery\assets\icon.ico"; AppUserModelID: "{#AppUserModelID}"; Tasks: desktopicon

[Run]
Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\app\songs download.pyw"""; WorkingDir: "{app}\app"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Files the app or pip created after installing (caches, updated packages).
; The songs, links.txt and settings live elsewhere and are kept.
Type: filesandordirs; Name: "{app}\python"
Type: filesandordirs; Name: "{app}\app"
Type: filesandordirs; Name: "{app}\bin"

[Code]
var
  SongsPage: TInputDirWizardPage;

function DefaultSongsFolder: String;
begin
  { $000D = CSIDL_MYMUSIC: the user's Music folder, wherever Windows keeps it }
  Result := GetShellFolderByCSIDL($000D, False);
  if Result = '' then
    Result := ExpandConstant('{userdocs}');
  Result := AddBackslash(Result) + 'Songs download';
end;

procedure InitializeWizard;
begin
  SongsPage := CreateInputDirPage(wpSelectDir, CustomMessage('SongsCaption'),
    CustomMessage('SongsDescription'), CustomMessage('SongsText'), False, '');
  SongsPage.Add('');
  { an update proposes the folder chosen last time }
  SongsPage.Values[0] := GetPreviousData('SongsFolder', DefaultSongsFolder);
end;

procedure RegisterPreviousData(PreviousDataKey: Integer);
begin
  SetPreviousData(PreviousDataKey, 'SongsFolder', SongsPage.Values[0]);
end;

function JsonText(const Value: String): String;
begin
  { inside JSON quotes a backslash must be written twice }
  Result := Value;
  StringChangeEx(Result, '\', '\\', True);
  Result := '"' + Result + '"';
end;

function DownloadPackages: Boolean;
var
  ResultCode: Integer;
begin
  { pip, run by the installed Python: the same command the ZIP version uses }
  Result := Exec(ExpandConstant('{app}\python\python.exe'),
    '-m pip install --disable-pip-version-check --no-warn-script-location -r "' +
    ExpandConstant('{app}\app\requirements.txt') + '"',
    ExpandConstant('{app}'), SW_HIDE, ewWaitUntilTerminated, ResultCode) and (ResultCode = 0);
end;

procedure InstallPackages;
begin
  WizardForm.StatusLabel.Caption := CustomMessage('Downloading');
  WizardForm.ProgressGauge.Style := npbstMarquee;
  try
    while not DownloadPackages do
      { in a silent install the answer is Cancel: the app will offer the download }
      if SuppressibleMsgBox(CustomMessage('DownloadFailed'), mbError, MB_RETRYCANCEL, IDCANCEL) = IDCANCEL then
        Break;
  finally
    WizardForm.ProgressGauge.Style := npbstNormal;
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Lines: TArrayOfString;
begin
  if CurStep = ssPostInstall then
  begin
    ForceDirectories(SongsPage.Values[0]);
    SetArrayLength(Lines, 5);
    Lines[0] := '{';
    Lines[1] := '  "library": ' + JsonText(SongsPage.Values[0]) + ',';
    Lines[2] := '  "data": ' + JsonText(ExpandConstant('{localappdata}\Songs download')) + ',';
    Lines[3] := '  "programs": ' + JsonText(ExpandConstant('{app}\bin'));
    Lines[4] := '}';
    { UTF-8: folder names can have accents (for example C:\Users\Andrés) }
    SaveStringsToUTF8File(ExpandConstant('{app}\app\installed.json'), Lines, False);
    InstallPackages;
  end;
end;
