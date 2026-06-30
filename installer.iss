[Setup]
AppName=Minecraft Mod Manager
AppVersion=1.0.0
AppPublisher=JadonFranklin
DefaultDirName={autopf}\Minecraft Mod Manager
DefaultGroupName=Minecraft Mod Manager
OutputBaseFilename=MinecraftModManagerSetup
Compression=lzma
SolidCompression=yes
DisableProgramGroupPage=yes
WizardStyle=modern

[Files]
Source: "dist\MinecraftModManager.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Minecraft Mod Manager"; Filename: "{app}\MinecraftModManager.exe"
Name: "{commondesktop}\Minecraft Mod Manager"; Filename: "{app}\MinecraftModManager.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop icon"; GroupDescription: "Additional icons:"; Flags: unchecked

[Run]
Filename: "{app}\MinecraftModManager.exe"; Description: "Launch Minecraft Mod Manager"; Flags: nowait postinstall skipifsilent
