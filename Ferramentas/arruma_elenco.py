"""Peças que o gerador deixou depois do 'return' de uma personagem passam para antes do Rig (senão nunca eram criadas). Corre no fim do personagens_hd.py."""
import re,os
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../Assets/ITM_Personagens/Scripts/ITMElencoHD.cs'); s=open(p,encoding='utf-8',newline='').read(); n=0
def f(m):
    global n; n+=1; return m[2]+m[1]
s=re.sub(r'( {12}ITMKit\.Rig\(raiz[^\n]*\n(?: {12}[^\n]*\n)*? {12}return raiz\.gameObject;\r?\n)((?: {12}ITMKit\.Parte\([^\n]*\n)+)',f,s)
open(p,'w',encoding='utf-8',newline='').write(s); print('arrumadas',n)
