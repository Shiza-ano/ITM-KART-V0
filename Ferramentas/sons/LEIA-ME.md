# Sons (v0.9v)

Feito a partir do zip `ITM_Kart_SoundTracks.zip` do Augusto (extraído em `/home/claude/sons_zip/x/`).

- `seg2.py` corta cada ficheiro de falas pelos silêncios; `trans2.py` transcreve cada pedaço (Whisper small do
  sherpa-onnx, modelo descarregado de github.com/k2-fsa/sherpa-onnx/releases) e mede o som; `flags.py` marca roncos e
  sons de pássaro; `vozes.py` escolhe os pedaços para cada momento e aplica o efeito de cada personagem
  (`VOZES` = pasta -> ficheiro mãe + efeito; `EFEITOS` = cadeias de filtros do ffmpeg; `TIRAR` = pedaços tirados à mão).
- `escolhas.json`: que pedaço (segundos do ficheiro mãe) foi para cada momento (`esc`, `cor`, `dan`, `vit`).
- No jogo: `ITMVozes.cs` (vozes), `ITMMusica.cs` (músicas por tipo de mapa), `ITMSons.cs` (clique, kart partido,
  power-ups em `Resources/ITM_Sons/Poderes/<item>.ogg`).

## V2 (23/11/2026)
- Música a 100 %, nunca baixa (falas, power-ups e drift já não a abafam); fade de 0,6 s a sair e 0,8 s a entrar entre músicas;
  fanfarra dos semáforos (`intro`) a 45 %; drift do kart 85 % mais baixo (`ArcadeEngineAudio`).
- **Música própria de cada mapa** (opcional): pôr em `Assets/ITM_Jogo/Resources/ITM_Musica/` com o nome `mapa_<nome>.mp3`.
  O mapa de 3 voltas e o A-B usam a mesma: `mapa_colgaia`, `mapa_porto`, `mapa_pizzaria`, `mapa_monaco`, `mapa_galactico`,
  `mapa_natal` (Lapónia), `mapa_canyon`, `mapa_mecha` (Base Mecha), `mapa_espectro`, `mapa_batalha`, `mapa_descida`…
  (o nome é o da cena sem `ITM_` e sem `AB`, em minúsculas). O Rio continua com `rio.mp3`.
- **Pódio**: `podio.mp3` toca depois do jingle de vitória (se não existir, volta a música do mapa a 70 %).
- Sons novos dos poderes (Onda, Trovoada, Fumo, Laser, Lava, Muro) cortados para 0,7–4 s com fade e volume igualado.
- Voz nova da Mei Vox (serve também a Mei Sakura) cortada em 13 falas; tirado o `esc_0` da Paula; Mecha Paulo +8,5 dB.
