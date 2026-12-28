"""compila um .shader do URP fora do Unity, com os ficheiros verdadeiros do URP 6000.3 e o DXC. python3 shader_dxc.py ficheiro.shader
Precisa de /tmp/dxc/bin/dxc (GitHub: microsoft/DirectXShaderCompiler) e de /tmp/dxc/g (GitHub: Unity-Technologies/Graphics, ramo 6000.3/staging, só ShaderLibrary)."""
import sys,re,subprocess
s=open(sys.argv[1]).read(); inc=re.findall(r'HLSLINCLUDE(.*?)ENDHLSL',s,re.S); inc=inc[0] if inc else ''; mau=0
for i,p in enumerate(re.findall(r'HLSLPROGRAM(.*?)ENDHLSL',s,re.S)):
    vs=re.search(r'#pragma vertex (\w+)',p)[1]; fs=re.search(r'#pragma fragment (\w+)',p)[1]
    for est,ent,alvo in(('VERTEX',vs,'vs_6_0'),('FRAGMENT',fs,'ps_6_0')):
        for kw in([],['_MAIN_LIGHT_SHADOWS_CASCADE','_SHADOWS_SOFT','_ADDITIONAL_LIGHTS','FOG_LINEAR'],['_CLUSTER_LIGHT_LOOP','_MAIN_LIGHT_SHADOWS']):
            open('/tmp/_s.hlsl','w').write('#define UNITY_VERSION 60003000\n#define SHADER_API_D3D11 1\n#define SHADER_TARGET 45\n#define UNITY_COMPILER_DXC 1\n#define SHADER_STAGE_%s 1\n'%est+inc+p)
            r=subprocess.run(['/tmp/dxc/bin/dxc','-T',alvo,'-E',ent,'-I','/tmp/dxc/g','-HV','2018','-Fo','/dev/null',*sum((['-D',k+'=1'] for k in kw),[]),'/tmp/_s.hlsl'],capture_output=True,text=True,env={'LD_LIBRARY_PATH':'/tmp/dxc/lib'}); e=[l for l in r.stderr.split('\n') if 'error' in l]
            if r.returncode: mau+=1; print('PASSO',i,est,kw,(e or [r.stderr[:300]])[:4])
print('SHADER','OK' if not mau else f'{mau} erros')
