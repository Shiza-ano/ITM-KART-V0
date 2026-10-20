#!/bin/bash
# Compila os scripts de jogo do ITM Kart contra stubs da API do Unity (sem abrir o Unity), com o mcs (mono).
# Apanha erros de compilação (nomes repetidos CS0136, tipos e métodos que não existem...) antes de abrir o projeto
# e evitar o "safe mode". Uso: bash Ferramentas/compilacao/compilar.sh
D=$(cd "$(dirname "$0")" && pwd)
R="$D/../../Assets"
FS=$(find "$R/ITM_Jogo" "$R/ITM_Personagens" -name "*.cs" -not -path "*/Editor/*")
mcs -target:library -nowarn:0618,0414,0649,0169,0219,0168,0162,0067,0108,0114 -out:/tmp/itm_verificacao.dll "$D/UnityStub.cs" "$D/KartStub.cs" \
  "$R/Karting/Scripts/KartSystems/ArcadeKart.cs" "$R/Karting/Scripts/KartSystems/Inputs/BaseInput.cs" "$R/Karting/Scripts/KartSystems/Inputs/KeyboardInput.cs" $FS 2>&1 | grep -v "^Compilation"
echo "(sem linhas 'error' = compila)"
