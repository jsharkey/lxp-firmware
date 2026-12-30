"""The Unicorn C28x core from Python: a peripheral register and an interrupt."""
from unicorn import Uc, UC_ARCH_C28X, UC_MODE_LITTLE_ENDIAN
from unicorn.c28x_const import *

B = lambda word: word * 2           # Unicorn wants byte addresses, C28x registers hold word addresses
words = lambda *w: b''.join(x.to_bytes(2, 'little') for x in w)

uc = Uc(UC_ARCH_C28X, UC_MODE_LITTLE_ENDIAN)
uc.mem_map(0, B(0x2000))
log = []
uc.mmio_map(B(0x6000), 0x1000,
            lambda uc, offset, size, _: 0x1234, None,
            lambda uc, offset, size, value, _: log.append((0x6000 + offset // 2, size, value)), None)

# 0x100: OR IER,#1; CLRC INTM; 1: NOP; SB 1b
uc.mem_write(B(0x100), words(0x7623, 1, 0x2910, 0x7700, 0x6fff))
# INT1 handler: MOVW DP,#0x180; MOV AL,@5; MOV @6,AL; IRET
uc.mem_write(B(0x200), words(0x761f, 0x180, 0x9205, 0x9606, 0x7602))
uc.reg_write(UC_C28X_REG_VECBASE, 0x1000)
uc.mem_write(B(0x1000 + 2 * 1), (0x200).to_bytes(4, 'little'))
uc.reg_write(UC_C28X_REG_SP, 0x400)

uc.emu_start(B(0x100), 0, count=50)
uc.reg_write(UC_C28X_REG_IFR, 1)                                    # raise INT1
uc.emu_start(B(uc.reg_read(UC_C28X_REG_PC)), 0, count=50)
assert log == [(0x6006, 2, 0x1234)], log
assert uc.reg_read(UC_C28X_REG_SP) == 0x400 and uc.reg_read(UC_C28X_REG_IFR) == 0
print('ok')
