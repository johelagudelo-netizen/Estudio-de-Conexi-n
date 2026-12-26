; Instalador de un solo archivo a partir de dist\AplicativoEDC. Uso: ISCC.exe instalador.iss (Inno Setup 6 o 7)
; Se instala solo para el usuario actual: no pide permisos de administrador.
[Setup]
AppId=AplicativoEDC
AppName=Aplicativo de EDC
AppVersion={#GetDateTimeString('yyyy.mm.dd', '', '')}
DefaultDirName={autopf}\AplicativoEDC
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DisableDirPage=yes
DisableProgramGroupPage=yes
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\AplicativoEDC.exe
OutputDir=dist
OutputBaseFilename=Instalar_AplicativoEDC

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[InstallDelete]
; Al actualizar no quedan archivos de la version anterior
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\AplicativoEDC\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autodesktop}\Aplicativo de EDC"; Filename: "{app}\AplicativoEDC.exe"
Name: "{autoprograms}\Aplicativo de EDC"; Filename: "{app}\AplicativoEDC.exe"

[Run]
Filename: "{app}\AplicativoEDC.exe"; Description: "Abrir el Aplicativo de EDC"; Flags: nowait postinstall skipifsilent
