# Refaz o gerente inteiro na ordem (cada passo recria as suas peças do zero)
for _n in ['util.py', 'p02_cabeca.py', 'p03_olhos_nariz.py', 'p04_boca_barba.py', 'p05_cabelo.py', 'p06_oculos.py']:
    exec(open(P + _n).read(), globals())
for _o in bpy.data.objects:          # desfaz esconder/girar/escalar acidentais
    _o.hide_set(False); _o.hide_viewport = False
    if _o.name.startswith('Ref_'):
        continue
    _o.location = (0, 0, 0) if _o.type != 'EMPTY' else _o.location
print("Tudo refeito")
