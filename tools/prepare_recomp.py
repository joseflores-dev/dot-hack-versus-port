"""Deja el código que escribe ppu_lifter.py (recomp/, fuera del repo) como lo espera el runtime de este port.
Idempotente: lo corren build_apk.sh y build_win.sh antes de los ganchos (tools/apply_recomp_hooks.py).
  - fin de línea LF: en Windows el lifter escribe CRLF y las anclas de apply_recomp_hooks.py (con \\n) no coinciden.
  - fase 19: ppu_context* __restrict ctx en cada función traducida (el lifter no lo emite; las anclas lo llevan) y la
    copia PPU_MM_SNAP publicada una sola vez: ppu_mm_compute() la calcula, ppu_mm_publish (ppu_loader.cpp, llamado por
    main.cpp) la guarda en g_ppu_mm y ppu_mm_take() solo la lee. Sin esto ppu_loader.cpp no compila
    ("use of undeclared identifier 'ppu_mm_compute'").
  - fase 33: tools/decomp/patch_ppu_mm.py sobre ppu_recomp.h (g_ppu_store_watch, spu_coh_bitmap_publish).
uso: python tools/prepare_recomp.py [carpeta recomp]
"""
import glob
import os
import subprocess
import sys

here = os.path.dirname(os.path.abspath(__file__))
recomp = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'recomp')

n = 0
for p in sorted(glob.glob(os.path.join(recomp, '*.c')) + glob.glob(os.path.join(recomp, '*.cpp')) +
                glob.glob(os.path.join(recomp, '*.h'))):
    s = open(p, 'rb').read()
    t = s.replace(b'\r\n', b'\n').replace(b'(ppu_context* ctx)', b'(ppu_context* __restrict ctx)')
    if t != s:
        open(p, 'wb').write(t)
        n += 1
print('%d archivos pasados a LF / __restrict' % n, flush=True)

h = os.path.join(recomp, 'ppu_recomp.h')
s = open(h, encoding='utf-8').read()
if 'ppu_mm_compute' in s:
    print('ppu_recomp.h: ya tiene ppu_mm_compute', flush=True)
else:
    take = 'static inline ppu_mm ppu_mm_take(void)\n{\n'
    end = '    return m;\n}\n'
    assert s.count(take) == 1, 'ppu_recomp.h: no se encontró ppu_mm_take (¿otra versión del lifter?)'
    i = s.index(take)
    j = s.index(end, i) + len(end)
    published = ('/* The copy ppu_mm_publish (ppu_loader.cpp) stores once vm_base and ppu_vm_size are final: zero spans '
                 'before. */\n'
                 '#ifdef __cplusplus\nextern "C" {\n#endif\nextern ppu_mm g_ppu_mm;\n#ifdef __cplusplus\n}\n#endif\n'
                 'static inline ppu_mm ppu_mm_take(void) { return g_ppu_mm; }\n')
    s = s[:i] + s[i:j].replace('ppu_mm_take', 'ppu_mm_compute', 1) + published + s[j:]
    open(h, 'w', encoding='utf-8', newline='\n').write(s)
    print('ppu_recomp.h: ppu_mm_compute + g_ppu_mm', flush=True)

subprocess.run([sys.executable, '-I', os.path.join(here, 'decomp', 'patch_ppu_mm.py'), h], check=True)
