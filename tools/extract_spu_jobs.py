"""Saca del EBOOT los binarios de los trabajos SPURS (jobchain) y los guarda como ELF SPU en spu_jobs/, que
build_apk.sh y build_win.sh pasan al lifter de SPU (PORT_SPU_INPUTS).

Los trabajos no son ELF: el EBOOT los lleva en bruto (código + datos que spurs_job.c copia a LS 0), así que
extract_spu_images.py no los ve. Sin ellos el juego se queda en negro al arrancar, esperando un trabajo que el runtime
descarta (log.txt: "SPURS job dispatch of an SPU program with no lifted image"). Los cinco de .hack//Versus empiezan
con el mismo CRT (bytes 0x10-0x1F) y la TOC guarda la dirección de cada uno seguida de su tamaño. El runtime reconoce
un trabajo por el FNV-1a-64 de esos bytes y build_spu_workloads.py registra cada ELF también por el de su segmento
ejecutable, así que el ELF lleva exactamente esos bytes en un PT_LOAD en 0, con la entrada en 0.

--raw envuelve igual un volcado de SPU_DUMP_MISS (spujob_<fp>_<tamaño>.bin) de un trabajo que no se encuentre aquí.
uso: python tools/extract_spu_jobs.py [game/EBOOT.ELF] [spu_jobs] [--raw volcado.bin ...]
"""
import os
import struct
import sys

CRT = bytes.fromhex('44012850320000804401285032000280')   # bytes 0x10-0x1F de cada trabajo


def fnv1a64(b):
    h = 1469598103934665603
    for x in b:
        h = ((h ^ x) * 1099511628211) & 0xFFFFFFFFFFFFFFFF
    return h


def spu_elf(raw):
    """ELF32 big-endian EM_SPU: un PT_LOAD R+X con los bytes del trabajo en LS 0, entrada 0."""
    ehdr = b'\x7fELF' + bytes([1, 2, 1]) + bytes(9) + struct.pack(
        '>HHIIIIIHHHHHH', 2, 0x17, 1, 0, 0x34, 0, 0, 0x34, 0x20, 1, 0x28, 0, 0)
    phdr = struct.pack('>IIIIIIII', 1, 0x80, 0, 0, len(raw), len(raw), 5, 0x80)
    head = ehdr + phdr
    return head + bytes(0x80 - len(head)) + raw


def save(out, raw):
    path = os.path.join(out, 'job_%016X_%u.elf' % (fnv1a64(raw), len(raw)))
    open(path, 'wb').write(spu_elf(raw))
    print('%6u bytes  fp=%016X  -> %s' % (len(raw), fnv1a64(raw), path))


def main():
    args = sys.argv[1:]
    raws = []
    if '--raw' in args:
        k = args.index('--raw')
        args, raws = args[:k], args[k + 1:]
    elf = args[0] if len(args) > 0 else 'game/EBOOT.ELF'
    out = args[1] if len(args) > 1 else 'spu_jobs'
    os.makedirs(out, exist_ok=True)

    d = open(elf, 'rb').read()
    assert d[:4] == b'\x7fELF', '%s: no es un ELF (¿sin descifrar?)' % elf
    phoff, = struct.unpack_from('>Q', d, 0x20)
    phentsize, phnum = struct.unpack_from('>HH', d, 0x36)
    segs = []
    for i in range(phnum):
        ptype, _, off, vaddr, _, filesz, _ = struct.unpack_from('>IIQQQQQ', d, phoff + i * phentsize)
        if ptype == 1:
            segs.append((off, vaddr, filesz))

    found = 0
    at = d.find(CRT)
    while at >= 0:
        start = at - 0x10
        va = next((v + start - o for o, v, n in segs if o <= start < o + n), None)
        sizes = set()
        if va is not None:
            key = struct.pack('>I', va)
            ref = d.find(key)
            while ref >= 0:
                size, = struct.unpack_from('>I', d, ref + 4)
                if size and size % 16 == 0 and size <= 0x40000 and start + size <= len(d):
                    sizes.add(size)
                ref = d.find(key, ref + 4)
        if len(sizes) == 1:
            save(out, d[start:start + sizes.pop()])
            found += 1
        else:
            print('0x%X: trabajo sin tamaño claro en la TOC (%s), saltado' % (start, sorted(sizes) or 'ninguno'))
        at = d.find(CRT, at + 1)
    for p in raws:
        save(out, open(p, 'rb').read())
    print('%d trabajos del EBOOT, %d volcados' % (found, len(raws)))


if __name__ == '__main__':
    main()
