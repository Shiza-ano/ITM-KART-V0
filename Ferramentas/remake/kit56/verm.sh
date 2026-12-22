# verm.sh "MAPA luz i,j,k,l" ... -> /tmp/v_MAPA.jpg
for t in "$@"; do set -- $t; LUZ=$2 python3 prev56.py mapa ITM_$1 $3 /tmp/v_$1.jpg >/tmp/v.log 2>&1 || tail -3 /tmp/v.log; done
