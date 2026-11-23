# Migração para o Unity 6.3 (6000.3.29f1) — o que foi feito no ramo `v2-unity6`

## 1. Versão e pacotes
- `ProjectSettings/ProjectVersion.txt` → 6000.3.29f1.
- `Packages/manifest.json`:
  - URP e Core → 17.3.0; uGUI → 2.0.0 (no Unity 6 o TextMeshPro faz parte do uGUI; a pasta `Assets/TextMesh Pro` fica).
  - **Tirados**: ML-Agents 2.0.1 e Barracuda (não funcionam no Unity 6), Connect Share (publicar no antigo Unity Play),
    Learn/IET (tutoriais do microgame), Collab Proxy (o projeto usa git), Feature Development, NUnit, AI Navigation e
    Visual Scripting (nenhum script nem cena os usa).
  - Ficam com a versão que tinham: Burst, Cinemachine 2.10, Editor Coroutines, Mathematics, ProBuilder (há 7 cenas/prefabs
    com malhas ProBuilder) e Timeline (a contagem do microgame usa-a). Se o Package Manager disser "Update available",
    pode atualizar-se depois, um de cada vez.
  - `Packages/packages-lock.json` apagado de propósito (o Unity refaz).

## 2. Código (API do Unity 6)
- `Rigidbody.velocity` → `linearVelocity` (81 linhas em 24 ficheiros; o `angularVelocity` não mudou de nome).
- `FindObjectOfType<T>()` → `FindFirstObjectByType<T>()` (25) e `FindObjectsOfType<T>()` →
  `FindObjectsByType<T>(FindObjectsSortMode.InstanceID)` (41) — com a mesma ordem de antes, para não mudar nada no jogo.
- `PhysicMaterial` → `PhysicsMaterial` (carroçaria sem atrito do `ITMConducao`).
- Stubs da verificação (`Ferramentas/compilacao/`) passaram para a API do Unity 6: quem voltar a escrever `velocity` ou
  `FindObjectOfType` num script recebe erro já na verificação.

## 3. Bots sem ML-Agents
O `KartAgent` (rede neuronal do microgame) foi reescrito como piloto clássico que segue os pontos do `ITMPista`
(o mesmo ficheiro e o mesmo GUID, por isso os prefabs e mapas continuam ligados). Detalhe no topo do
`Assets/Karting/Scripts/AI/KartAgent.cs`. Afinação no Inspector do prefab do bot, secção **Piloto (V2)**:
`OlharMin` 7 m, `OlharPorVel` 0,45, `GrausViragemMax` 28°, `VelCurvaFechada` 0,5 (50 % da velocidade máxima nas curvas
mais apertadas), `GrausCurvaFechada` 75°.
Os prefabs dos bots ainda têm os componentes do ML-Agents → aparecem como "Missing Script". Menu novo
**ITM > V2 > 1. Limpar scripts em falta** tira-os de todos os prefabs e cenas das Build Settings.

## 4. Contorno e pós-processamento (URP 17 / Render Graph)
- No Unity 6.3 o Render Graph é obrigatório (o "Compatibility Mode" saiu). Fui ver: o jogo **não tem Renderer Features
  nem passes próprios** (o renderer tem `m_RendererFeatures: []`), por isso não há nada a reescrever para o Render Graph.
- Contorno = casca invertida no próprio shader (passe `SRPDefaultUnlit`), que o URP 17 continua a desenhar. Ficou igual.
- Pós-processamento do `ITMLuz` = Volume com Bloom, Tonemapping, Color Adjustments, White Balance, Lift/Gamma/Gain e
  Vignette, criado por código: é a mesma API no URP 17. Ficou igual.
- O que foi mudado no `ITM_Toon.shader` para o URP 17: luzes extra também no **Forward+** (`_CLUSTER_LIGHT_LOOP` e
  `LIGHT_LOOP_BEGIN`), passes próprios de **ShadowCaster**, **DepthOnly** e **DepthNormals** (antes usava o `UsePass` do
  Lit, que parte o SRP Batcher, e sem DepthNormals os karts desapareciam do SSAO).

## 5. Restos do Karting Microgame
- Apagados: `Assets/Karting/Tutorials` (198 ficheiros, precisava do pacote Learn), `Assets/ML-Agents` (só tinha
  ficheiros de tempos do treino), `ModAssets/.../TemplateEditorDetection.cs` (detetava um template que não existe e usava
  API obsoleta) e `Karting/Scripts/Editor/ShaderBuildStripping.cs` (tirava palavras-chave de shaders nas builds, como
  `UNITY_INSTANCING_ENABLED` e `LOD_FADE_CROSSFADE` — no URP 17 isto dá materiais cor-de-rosa ou pretos nas builds).
- **Ficam** (o jogo depende deles): `ArcadeKart` (física dos karts), `KartAnimation`, inputs, `GameFlowManager`/
  `TimeManager` (os mapas ITM são feitos a partir da `MainScene` do microgame) e os prefabs `KartClassic_*`, `LapCheckpoint`
  e `ObjectiveLaps` (o construtor de mapas usa-os). Tirar isto é um trabalho à parte (trocar a cena-base dos mapas).

## 6. Física
- Não há mudanças no PhysX entre o 2022.3 e o 6.3 que estraguem a condução: as contas do `ArcadeKart`, `ITMConducao` e
  `ITMAderencia` ficam iguais (só os nomes da API).
- Suspeita para o "kart preso" (à espera dos vídeos): o passo de física é de 0,02 s (50 por segundo): a 140 km/h o kart
  anda 0,78 m entre passos e pode "bater" nas juntas entre peças da estrada. Teste a fazer quando houver vídeo:
  `Fixed Timestep` 0,01667 (60/s) e ver se acaba. Não mudei ainda para não mexer na sensação de condução sem prova.

## 7. Scripts de Editor (relatório)
17 scripts em `Assets/ITM_Jogo/Editor` (+ o novo `ITMV2Migracao.cs`). Usam só API estável do Editor (AssetDatabase,
EditorSceneManager, PrefabUtility, TextureImporter, EditorUtility, StaticEditorFlags.Batching/Occluder) — nada disto
mudou no Unity 6.3.
- `ITMConstrutorMapa` (2b): continua a partir da `Assets/Karting/Scenes/MainScene.unity` e do prefab
  `KartClassic_MLAgent` para os bots; a configuração do bot (`Colliders`, `InitCheckpointIndex`, `Mode`) continua a existir
  no `KartAgent` novo. Deve funcionar sem mudanças.
- `ITMKartsRegisto`, `ITMJogoMenu`: procuram o `KartAgent` pelo nome → continuam certos.
- `ITMBuildWeb`: no Unity 6 a plataforma chama-se "Web" em vez de "WebGL" no menu, mas o código (`BuildTarget.WebGL`)
  é o mesmo. A primeira build de browser no 6.3 vai demorar (recompila todos os shaders).
- `ITMFotosMapas` / `ITMCapa`: usam RenderTexture e câmara — iguais no 6.3.
- Avisos esperados (amarelos, não estragam nada): Cinemachine 2 e o Input Manager antigo (`Input.GetKey`) estão marcados
  como "antigos" no Unity 6, mas funcionam.

## 8. Limitações desta sessão
Esta sessão não conseguiu instalar o compilador de C# (o servidor bloqueou a instalação), por isso a migração foi
verificada só com o verificador de sintaxe (`verificar.py`: 0 erros) e revisão à mão. A verificação a sério é abrir no
Unity 6.3 e mandar o `Editor.log` (ver `V2/LEIA-ME.md`).
