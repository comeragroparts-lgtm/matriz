; Script de instalación para Sistema Matriz AGROPARTS
; Generado con Inno Setup

#define MyAppName "Sistema Matriz AGROPARTS"
#define MyAppVersion "1.9.12"
#define MyAppPublisher "AGROPARTS"
#define MyAppURL "https://github.com/comeragroparts-lgtm/matriz"
#define MyAppExeName "Lector de planos.exe"

[Setup]
; Información de la aplicación
AppId={{A3F8D901-2B4C-4E5A-9F7D-8C6E5A4B3D2E}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}

; Configuración de instalación
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes

; Directorio de salida
OutputDir=..\installer\output
OutputBaseFilename=Sistema_Matriz_AGROPARTS_v{#MyAppVersion}_Setup

; Iconos y gráficos
SetupIconFile=..\assets\images\dddddd.ico
WizardStyle=modern

; Privilegios de administrador
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=dialog

; Compresión
Compression=lzma2/max
SolidCompression=yes

; Configuración de desinstalación
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName}

; Arquitectura
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "Crear icono en el Escritorio"; GroupDescription: "Iconos adicionales:"
Name: "quicklaunchicon"; Description: "Crear icono en Inicio rápido"; GroupDescription: "Iconos adicionales:"; Flags: unchecked

[Files]
; Archivos del programa
Source: "..\dist\Lector de planos\Lector de planos.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Lector de planos\_internal\*"; DestDir: "{app}\_internal"; Flags: ignoreversion recursesubdirs createallsubdirs

; Plantillas necesarias para EXIROS, SUPLOS, SIDOC
Source: "..\templates\*.xlsx"; DestDir: "{app}\templates"; Flags: ignoreversion
Source: "..\templates\*.docx"; DestDir: "{app}\templates"; Flags: ignoreversion
Source: "..\templates\*.json"; DestDir: "{app}\templates"; Flags: ignoreversion

; Recursos para sistema de ayuda (instructivos)
Source: "..\assets\images\instructivo exiros\*"; DestDir: "{app}\assets\images\instructivo exiros"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\assets\images\instructivo suplos\*"; DestDir: "{app}\assets\images\instructivo suplos"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\assets\images\instructivo sidoc\*"; DestDir: "{app}\assets\images\instructivo sidoc"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\assets\images\instructivo riopaila\*"; DestDir: "{app}\assets\images\instructivo riopaila"; Flags: ignoreversion recursesubdirs createallsubdirs

; Documentación
Source: "..\INSTRUCCIONES_PLANTILLA_WORD.md"; DestDir: "{app}\docs"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}\docs"; Flags: ignoreversion

[Icons]
; Acceso directo en Menú Inicio
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Desinstalar {#MyAppName}"; Filename: "{uninstallexe}"

; Acceso directo en Escritorio
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

; Acceso directo en Inicio rápido
Name: "{userappdata}\Microsoft\Internet Explorer\Quick Launch\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: quicklaunchicon

[Registry]
; Registrar en Panel de Control
Root: HKLM; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\{#MyAppName}"; Flags: uninsdeletekeyifempty

[Run]
; Ejecutar al finalizar instalación
Filename: "{app}\{#MyAppExeName}"; Description: "Ejecutar {#MyAppName}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Limpiar archivos generados
Type: filesandordirs; Name: "{app}\_internal"

[Code]
// Verificar si Python está instalado (opcional, pero recomendado para Riopaila/Manuelita)
function IsPythonInstalled(): Boolean;
var
  ResultCode: Integer;
begin
  Result := Exec('python', '--version', '', SW_HIDE, ewWaitUntilTerminated, ResultCode) and (ResultCode = 0);
end;

// Mensaje personalizado al finalizar
procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    if not IsPythonInstalled() then
    begin
      MsgBox('ADVERTENCIA: Python no está instalado en este equipo.' + #13#10 + #13#10 +
             'Los módulos RIOPAILA y MANUELITA requieren Python para funcionar correctamente.' + #13#10 + #13#10 +
             'Los módulos EXIROS, SUPLOS y SIDOC funcionarán sin problemas.' + #13#10 + #13#10 +
             'NUEVO: Sistema de ayuda integrado disponible en SUPLOS y SIDOC con el botón "? Modo Ayuda".', 
             mbInformation, MB_OK);
    end
    else
    begin
      MsgBox('Instalación completada exitosamente.' + #13#10 + #13#10 +
             'NUEVO en v1.9.12:' + #13#10 +
             '• Configuración de Plantilla Word en EXIROS' + #13#10 +
             '• Nueva barra verde para personalizar plantilla de solicitudes' + #13#10 +
             '• Botones: "Configurar Plantilla Word..." y "Abrir Plantilla"' + #13#10 +
             '• Mejora en cierre de aplicación (se puede reabrir sin problemas)' + #13#10 +
             '• Carga automática de Excel y Plantillas al iniciar' + #13#10 +
             '• Sistema de ayuda interactivo en SUPLOS' + #13#10#13#10 +
             'Consulta INSTRUCCIONES_PLANTILLA_WORD.md en la carpeta docs para más información.', 
             mbInformation, MB_OK);
    end;
  end;
end;

