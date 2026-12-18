#!/bin/bash
# Compila os scripts do ITM Kart contra stubs da API do Unity (sem abrir o Unity).
# Apanha erros de compilação (nomes repetidos CS0136, tipos e métodos que não existem...) antes de abrir o projeto
# e evitar o "safe mode". Uso: bash Ferramentas/compilacao/compilar.sh
#  - com o Roslyn (.NET SDK: "apt-get install dotnet-sdk-8.0") compila o JOGO e os scripts de EDITOR (C# 9, como o Unity 6.3);
#  - sem ele, usa o mcs (mono) e só verifica os scripts de jogo (o mcs não conhece funções locais, que o Editor usa).
D=$(cd "$(dirname "$0")" && pwd)
R="$D/../../Assets"
AVISOS=0618,0414,0649,0169,0219,0168,0162,0067,0108,0114,8632
FS=$(find "$R/ITM_Jogo" "$R/ITM_Personagens" "$R/ITM_Remake" -name "*.cs" -not -path "*/Editor/*")
FE=$(find "$R/ITM_Jogo" "$R/ITM_Personagens" "$R/ITM_Remake" -path "*/Editor/*" -name "*.cs")
KART="$R/Karting/Scripts/AI/KartAgent.cs $R/Karting/Scripts/KartSystems/ArcadeKart.cs $R/Karting/Scripts/KartSystems/Inputs/BaseInput.cs $R/Karting/Scripts/KartSystems/Inputs/KeyboardInput.cs $R/Karting/Scripts/KartSystems/Inputs/ITMTeclas.cs $R/Karting/Scripts/KartSystems/KartAudio/ArcadeEngineAudio.cs"
CSCDLL=$(ls /usr/lib/dotnet/sdk/*/Roslyn/bincore/csc.dll /usr/share/dotnet/sdk/*/Roslyn/bincore/csc.dll 2>/dev/null | tail -1)
M=/usr/lib/mono/4.5
if [ -n "$CSCDLL" ] && [ -f "$M/mscorlib.dll" ]; then
  CSC="dotnet $CSCDLL -nologo -noconfig -nostdlib -langversion:9 -target:library -nowarn:$AVISOS -r:$M/mscorlib.dll -r:$M/System.dll -r:$M/System.Core.dll"
  $CSC -out:/tmp/itm_verificacao.dll "$D/UnityStub.cs" "$D/KartStub.cs" "$D/NetcodeStub.cs" $KART $FS 2>&1 | grep -E "error"
  echo "[jogo] verificado com o Roslyn"
  if [ -f /tmp/itm_verificacao.dll ]; then
    $CSC -r:/tmp/itm_verificacao.dll -out:/tmp/itm_verificacao_editor.dll "$D/EditorStub.cs" $FE 2>&1 | grep -E "error"
    echo "[editor] verificado com o Roslyn"
  fi
else
  mcs -target:library -nowarn:$AVISOS -out:/tmp/itm_verificacao.dll "$D/UnityStub.cs" "$D/KartStub.cs" "$D/NetcodeStub.cs" $KART $FS 2>&1 | grep -v "^Compilation"
  echo "[jogo] verificado com o mcs (instala o dotnet-sdk-8.0 para verificar também o Editor)"
fi
echo "(sem linhas 'error' = compila)"
