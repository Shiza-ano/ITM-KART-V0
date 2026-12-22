"""22/12: Clube de Literatura: as 263 casas (caixas brancas com uma tira a brilhar) passam a ter fachada com janelas."""
import json, os
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/ITM_Jogo/Editor/Mapas/ITM_ClubeLiteratura.json'); d = json.load(open(f)); n = 0
for o in d['objs']:
    if o['t'] == 'g_caixa' and o['c'] in (0x2d8d0c4, 0x2f0e8dc, 0x2f4efe4, 0x2e8e0d0) and 5 < o['s'][1] < 10 and o['s'][0] > 7: o['t'] = 'g_predio:residencial_t'; n += 1
a = len(d['objs']); d['objs'] = [o for o in d['objs'] if not (o['t'] == 'g_caixa' and o['c'] == 0x1fff0c8 and o['s'][1] == 1.6 and o['s'][2] == .1)]
json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':')); print(n, 'casas,', a - len(d['objs']), 'tiras tiradas')
