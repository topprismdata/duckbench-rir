import re, subprocess, sys
def q(sub):
    out = subprocess.run(['C:/Windows/System32/powercfg.exe','/q','SCHEME_CURRENT','SUB_SLEEP',sub],
                         capture_output=True)
    t = out.stdout.decode('gbk', errors='replace')
    ac = re.search(r'0x([0-9a-f]+)\s*\n?\s*.*?交流', t)  # fallback
    vals = re.findall(r'0x([0-9a-f]{8})', t)
    # the query lists 直流 then 交流 in this locale; read both by position
    return [int(v,16) for v in vals]
for sub in ('STANDBYIDLE','HIBERNATEIDLE'):
    v = q(sub)
    print(f'  {sub}: raw={v} -> ' + ', '.join(f'{x}秒({x//60}分)' for x in v))
