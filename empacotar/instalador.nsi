; Instalador do Windows. Instala só para o usuário atual, sem pedir administrador.
; Uso: makensis /DVERSAO=1.0.0 empacotar\instalador.nsi (depois do pyinstaller)
Unicode true
!include "MUI2.nsh"

!ifndef VERSAO
  !define VERSAO "0.0.0"
!endif
!define NOME "Login Wi-Fi UFPI"
!define CHAVE "Software\Microsoft\Windows\CurrentVersion\Uninstall\ufpi-auth"

Name "${NOME}"
OutFile "..\dist\Instalar-Login-WiFi-UFPI.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\ufpi-auth"
SetCompressor /SOLID lzma

VIProductVersion "${VERSAO}.0"
VIAddVersionKey "ProductName" "${NOME}"
VIAddVersionKey "FileDescription" "Instalador do ${NOME}"
VIAddVersionKey "FileVersion" "${VERSAO}"
VIAddVersionKey "LegalCopyright" "Licença MIT"

!define MUI_ICON "icone.ico"
!define MUI_UNICON "icone.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\${NOME}.exe"
!define MUI_FINISHPAGE_RUN_PARAMETERS "--configurar"
!define MUI_FINISHPAGE_RUN_TEXT "Cadastrar meu usuário e senha agora"
!define MUI_FINISHPAGE_TEXT "Para conectar, abra o atalho ${NOME} na Área de Trabalho ou aperte Ctrl+Alt+L."
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "PortugueseBR"

Section
  ; Tira as bibliotecas da versão anterior antes de copiar as novas.
  RMDir /r "$INSTDIR\_internal"
  SetOutPath "$INSTDIR"
  File /r "..\dist\ufpi-auth\*.*"
  WriteUninstaller "$INSTDIR\Desinstalar.exe"

  CreateShortcut "$DESKTOP\${NOME}.lnk" "$INSTDIR\${NOME}.exe" "" "" 0 SW_SHOWNORMAL CONTROL|ALT|L "Conecta na rede da UFPI"
  CreateDirectory "$SMPROGRAMS\${NOME}"
  CreateShortcut "$SMPROGRAMS\${NOME}\${NOME}.lnk" "$INSTDIR\${NOME}.exe"
  CreateShortcut "$SMPROGRAMS\${NOME}\Trocar usuário e senha da UFPI.lnk" "$INSTDIR\${NOME}.exe" "--configurar"

  WriteRegStr HKCU "${CHAVE}" "DisplayName" "${NOME}"
  WriteRegStr HKCU "${CHAVE}" "DisplayVersion" "${VERSAO}"
  WriteRegStr HKCU "${CHAVE}" "DisplayIcon" "$INSTDIR\${NOME}.exe"
  WriteRegStr HKCU "${CHAVE}" "Publisher" "gabreudev"
  WriteRegStr HKCU "${CHAVE}" "UninstallString" '"$INSTDIR\Desinstalar.exe"'
  WriteRegDWORD HKCU "${CHAVE}" "NoModify" 1
  WriteRegDWORD HKCU "${CHAVE}" "NoRepair" 1
SectionEnd

Section "Uninstall"
  ; Apaga também a conta salva no Gerenciador de Credenciais.
  nsExec::Exec '"$INSTDIR\ufpi-auth.exe" --apagar'
  Pop $0
  Delete "$DESKTOP\${NOME}.lnk"
  RMDir /r "$SMPROGRAMS\${NOME}"
  RMDir /r "$INSTDIR\_internal"
  Delete "$INSTDIR\${NOME}.exe"
  Delete "$INSTDIR\ufpi-auth.exe"
  Delete "$INSTDIR\Desinstalar.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "${CHAVE}"
SectionEnd
