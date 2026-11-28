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
- **Músicas dos mapas (V2.1r)**: tudo em **Ogg** (sem silêncio no início/fim, para o loop não ter buraco) em
  `Assets/ITM_Jogo/Resources/ITM_Musica/`: `geral_*` (qualquer mapa), `mapa_<mapa>_<n>` (exclusivas), `boss_historia`,
  `boss_final`. A lista de cada mapa está no dicionário `Listas` do `ITMMusica.cs` (os mapas sem lista usam as gerais
  de 3 voltas ou A-B) e o título do HUD em `ITMMusicas.Info` (ITMHud.cs). Tabela completa: zip `ITM_Kart_Musicas_Mapas`.
  Converter uma nova: `ffmpeg -i x.mp3 -af "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse" -c:a libvorbis -q:a 6 mapa_x_1.ogg`.
- **Pódio**: `podio.ogg` toca depois do jingle de vitória (se não existir, volta a música do mapa a 70 %).
- Sons novos dos poderes (Onda, Trovoada, Fumo, Laser, Lava, Muro) cortados para 0,7–4 s com fade e volume igualado.
- Voz nova da Mei Vox (serve também a Mei Sakura) cortada em 13 falas; tirado o `esc_0` da Paula; Mecha Paulo +8,5 dB.
