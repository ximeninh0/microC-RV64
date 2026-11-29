"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness, InstructionLiveness
import ir


def solve_liveness(cfg):
    instructions = cfg.function.instructions

    if not cfg.blocks:
        return Liveness({}, {})

    # fazendo use e def de cada bloco
    use, def_ = {}, {}
    for block_id,block in cfg.blocks.items():
        use[block_id] = set()
        def_[block_id] = set()
        for instr in instructions[block.start:block.stop]:
            use[block_id] |= ir.uses(instr) - def_[block_id] # |= : união dos conjuntos
            def_[block_id] |= ir.defs(instr)

    # iniciando livein e liveout de cada bloco (vazio)
    live_in, live_out = {}, {}
    for block_id,block in cfg.blocks.items():
        live_in[block_id] = set()
        live_out[block_id] = set()


    # preenchendo livein e liveout
    changed = True
    while changed:
        changed = False
        for block_id in sorted(cfg.blocks, reverse=True):
            block = cfg.blocks[block_id]

            new_out = set()
            for s in block.successors:
                new_out |= live_in[s]

            new_in = use[block_id] | (new_out - def_[block_id])

            if new_in != live_in[block_id] or new_out != live_out[block_id]:
                live_in[block_id] = new_in
                live_out[block_id] = new_out
                changed = True

    return Liveness(live_in, live_out)


def solve_instruction_liveness(cfg, liveness):
    """Retorne os conjuntos antes e depois de cada instrução."""
    instructions = cfg.function.instructions
    before, after = {}, {}

    for block_id, block in cfg.blocks.items():
        live = set(liveness.live_out[block_id])

        instructions_in_block = range(block.stop - 1, block.start - 1, -1)
        for i in instructions_in_block:
            after[i] = set(live)
            live = ir.uses(instructions[i]) | (live - ir.defs(instructions[i]))
            before[i] = set(live)

    return InstructionLiveness(before, after)