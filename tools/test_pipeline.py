#!/usr/bin/env python3
"""Complete translation of a small program made for this test, without any game data: writes a .neo cartridge,
translates it with tools/recomp_ngcd.py, runs the library and compares work RAM with values computed here.
Shows that the C compiler, the linker and the loading of game libraries work on a system.

usage: tools/test_pipeline.py <folder with neogeo-launcher and m68krecomp> [<installed tools/recomp_ngcd.py>]
"""
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

FRAMES = 600

USER = '''
4a39 0010fdae           tst.b  $10fdae          BIOS request: 0 = first start
6606                    bne.s  main
4ef9 00c00444           jmp    $c00444          SYSTEM_RETURN
46fc 2000               main:  move #$2000,sr
42b9 00100004           clr.l  $100004
4279 00100008           clr.w  $100008
4279 00100002           loop:  clr.w $100002
13c0 00300001           wait:  move.b d0,$300001    watchdog
4a79 00100002           tst.w  $100002
67f2                    beq.s  wait
52b9 00100004           addq.l #1,$100004       frame counter
33f9 00100006 00401ffe  move.w $100006,$401ffe  background colour
3239 00100008           move.w $100008,d1
c2fc 4e6d               mulu   #$4e6d,d1
d279 00100006           add.w  $100006,d1
33c1 00100008           move.w d1,$100008
60c4                    bra.s  loop
'''
VBLANK = '''
33fc 0004 003c000c      move.w #4,$3c000c       acknowledge
33fc 0001 00100002      move.w #1,$100002
4e73                    rte
'''


def code(listing):
    out = b''
    for line in listing.strip().splitlines():
        out += bytes.fromhex(line[:24])
    return out


def program():
    p = bytearray(b'\xff' * 0x80000)

    def put(at, data): p[at:at + len(data)] = data
    put(0, struct.pack('>II', 0x10F300, 0xC00402) + struct.pack('>I', 0x400) * 62)
    put(0x64, struct.pack('>I', 0x300))                          # vertical blank
    put(0x100, b'NEO-GEO\0' + struct.pack('>HIIH', 0x9999, len(p), 0x100020, 4) + b'\2\0')
    put(0x116, struct.pack('>III', 0x500, 0x500, 0x500))         # settings: a name, no options
    for at, target in ((0x122, 0x200), (0x128, 0x410), (0x12E, 0x410), (0x134, 0x410)):
        put(at, b'\x4e\xf9' + struct.pack('>I', target))
    put(0x200, code(USER))
    put(0x300, code(VBLANK))
    put(0x400, b'\x4e\x73')                                      # other exceptions: RTE
    put(0x410, b'\x4e\x75')
    put(0x500, b'PIPELINE TEST   ' + b'\xff\xff\xff\xff\xff\xff' + bytes(10))
    return bytes(p)


def cartridge(path):
    p = bytearray(program())
    p[0::2], p[1::2] = p[1::2], p[0::2]
    z80 = bytearray(0x10000)
    z80[0:3] = b'\xf3\x18\xfe'                                   # DI; endless loop
    z80[0x66:0x68] = b'\xed\x45'                                 # RETN
    parts = [bytes(p), bytes(0x20000), bytes(z80), bytes(0x10000), b'', bytes(0x80000)]
    head = b'NEO\1' + struct.pack('<6I', *map(len, parts)) + struct.pack('<4I', 2025, 0, 0, 0x9999)
    path.write_bytes((head + b'Pipeline test').ljust(4096, b'\0') + b''.join(parts))


def main():
    bins = Path(sys.argv[1]).resolve()
    script = Path(sys.argv[2] if len(sys.argv) > 2 else Path(__file__).with_name('recomp_ngcd.py')).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp).resolve()
        env = dict(os.environ, NGL_BIN_DIR=str(bins),
                   **{f'XDG_{k}_HOME': str(tmp / k.lower()) for k in ('CACHE', 'CONFIG', 'DATA')})
        rom = tmp / 'pipeline.neo'
        cartridge(rom)
        subprocess.run([sys.executable, '-I', script, rom, '--media-only', '--work', tmp / 'work'], env=env, check=True)
        subprocess.run([bins / 'neogeo-launcher', rom, '--headless', str(FRAMES + 1), '--no-card', '--aes',
                        '--aot-strict-68k', '--recomp', tmp / 'work' / 'game.so', '--dump', f'{FRAMES}:{tmp}/end'],
                       env=env, cwd=tmp, check=True)
        ram = (tmp / 'end.ram').read_bytes()
    count, value = struct.unpack_from('>IH', ram, 0x100004)   # the dump starts at address 0
    want = 0
    for frame in range(1, count + 1):
        want = (want * 0x4E6D + frame) & 0xFFFF
    if count < FRAMES // 4 or value != want:
        raise SystemExit(f'wrong result: {count} frames, {value:#06x} instead of {want:#06x}')
    print(f'translated program ran {count} frames, result correct')


if __name__ == '__main__':
    main()
