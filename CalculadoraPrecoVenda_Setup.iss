[Setup]
AppName=Calculadora de Preço de Venda
AppVersion=4.0
AppPublisher=Robério S Fernandes
DefaultDirName={autopf}\CalculadoraPrecoVenda
DefaultGroupName=Calculadora de Preço de Venda
OutputDir=F:\MeusProjetos\calcudora_preco_venda_v4\instalador
OutputBaseFilename=CalculadoraPrecoVenda_Setup_v4
Compression=lzma
SolidCompression=yes
PrivilegesRequired=admin

; Se possuir ícone, descomente e ajuste
; SetupIconFile=F:\MeusProjetos\calcudora_preco_venda_v4\icone.ico

[Files]
Source: "F:\MeusProjetos\calcudora_preco_venda_v4\calc_preco_venda_4.0.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Calculadora de Preço de Venda"; Filename: "{app}\calc_preco_venda_4.0.exe"
Name: "{commondesktop}\Calculadora de Preço de Venda"; Filename: "{app}\calc_preco_venda_4.0.exe"

[Run]
Filename: "{app}\calc_preco_venda_4.0.exe"; Description: "Executar a Calculadora de Preço de Venda"; Flags: nowait postinstall skipifsilent
