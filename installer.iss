#define AppName "SubGen"
#define AppVersion "1.1.0"
#define AppPublisher "SubGen"
#define AppExeName "SubGen.exe"
#ifndef ReleaseMode
  #define ReleaseMode "standard"
#endif
#define LauncherName "Start_SubGen.bat"

[Setup]
AppId={{DDA6A4F0-8E3D-4C55-9F55-7D3D7E2E8A10}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
OutputDir=dist\installer
OutputBaseFilename=SubGen-Setup-{#ReleaseMode}
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\{#AppExeName}

[Languages]
Name: "chinesesimp"; MessagesFile: "compiler:Default.isl"

[Files]
Source: "dist\SubGen.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\release\{#ReleaseMode}\{#LauncherName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\COMMERCIAL_READINESS.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\THIRD_PARTY_NOTICES.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\RELEASE_CHECKLIST.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\EULA_TEMPLATE.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\PRIVACY_POLICY_TEMPLATE.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "ACTIVATION_GUIDE.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#LauncherName}"; IconFilename: "{app}\{#AppExeName}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#LauncherName}"; IconFilename: "{app}\{#AppExeName}"

[Run]
Filename: "{app}\{#LauncherName}"; Description: "启动 {#AppName} ({#ReleaseMode})"; Flags: nowait postinstall skipifsilent
