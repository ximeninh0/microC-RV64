"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness
from ir import FunctionIR
import ir

BRANCHES = (ir.Beq, ir.Bne, ir.Blt, ir.Bge, ir.Beqz, ir.Bnez)

def build_cfg(function: FunctionIR) -> CFG:
    instructions = function.instructions

    if not instructions:
        return CFG(function, {}, None)

    # definindo índices para cada label
    label_index = {}
    for index, instr in enumerate(instructions):
        if isinstance(instr, ir.LabelInstr):
            label_index[instr.label] = index


    # líderes dos blocos, (1a instrucao, labels, instrucao depois de salto ou return)
    leaders = {0}
    for index, instr in enumerate(instructions):
        if isinstance(instr, ir.LabelInstr):
            leaders.add(index)
        elif isinstance(instr, (ir.Jump, *BRANCHES, ir.Return)):
            if index + 1 < len(instructions):
                leaders.add(index + 1)


    # criar os blocos de acordo com os limites dos líderes
    leaders = sorted(leaders)
    blocks = {}
    for i, start in enumerate(leaders):
        if i + 1 < len(leaders):
            stop = leaders[i + 1]
        else:
            stop = len(instructions)
        blocks[start] = BasicBlock(start, stop) #criando blocos de acordo com o start stop


    # sucessores para cada caso (branch, jump, return ou normal)
    for block in blocks.values():
        last_instr = instructions[block.stop - 1]
        has_next = block.stop in blocks   # existe próximo bloco?

        if isinstance(last_instr,BRANCHES): #bloco dst + proxbloc
            block.successors.add(label_index[last_instr.target]) 
            if has_next:
                block.successors.add(block.stop)

        elif isinstance(last_instr, ir.Jump): # bloco dst
            block.successors.add(label_index[last_instr.target])

        elif isinstance(last_instr,ir.Return):
            pass #num tem

        elif has_next: #prox bloc
            block.successors.add(block.stop)


    # preencher predecessors
    for block in blocks.values():
        for s in block.successors:
            blocks[s].predecessors.add(block.start)

    return CFG(function,blocks,0)

