# Sons (v0.9v)

Feito a partir do zip `ITM_Kart_SoundTracks.zip` do Augusto (extraído em `/home/claude/sons_zip/x/`).

- `seg2.py` corta cada ficheiro de falas pelos silêncios; `trans2.py` transcreve cada pedaço (Whisper small do
  sherpa-onnx, modelo descarregado de github.com/k2-fsa/sherpa-onnx/releases) e mede o som; `flags.py` marca roncos e
  sons de pássaro; `vozes.py` escolhe os pedaços para cada momento e aplica o efeito de cada personagem
  (`VOZES` = pasta -> ficheiro mãe + efeito; `EFEITOS` = cadeias de filtros do ffmpeg; `TIRAR` = pedaços tirados à mão).
- `escolhas.json`: que pedaço (segundos do ficheiro mãe) foi para cada momento (`esc`, `cor`, `dan`, `vit`).
- No jogo: `ITMVozes.cs` (vozes), `ITMMusica.cs` (músicas por tipo de mapa), `ITMSons.cs` (clique, kart partido,
  power-ups em `Resources/ITM_Sons/Poderes/<item>.ogg`).
