"""Construa os LRs globais da função. Consulte ENUNCIADO.pdf."""
import ir

def build_live_ranges(cfg, points):
    instructions = cfg.function.instructions
    parent = {}

    # adiciona novo ponto (i, phase, v)
    def add(p):
        if p not in parent:
            parent[p] = p

    # encontra raíz a partir de p
    def find(p):
        if p not in parent:
            raise ValueError(f"Ponto {p} não foi adicionado")
        while parent[p] != p:
            p = parent[p]
        return p

    # une os conjuntos de p e q | p -> q
    def union(p, q):
        ra, rb = find(p), find(q)
        if ra != rb:
            parent[ra] = rb


    # criando todos os pontos a partir do before e after de cada instr
    for block_id, block in cfg.blocks.items():
        for i in range(block.start, block.stop):
            for v in points.before[i]:
                add((i, "before", v))
            for v in points.after[i]:
                add((i, "after", v))
            for d in ir.defs(instructions[i]): # lembrar de colocar as definições soltas
                add((i, "after", d))



    # ligando o before e after de cada instrução, excluindo os casos de redefinição
    for block_id, block in cfg.blocks.items():
        for i in range(block.start, block.stop):
            instr = instructions[i]
            for v in points.before[i] & points.after[i]: # unindo after e before de cada instrução
                if v not in ir.defs(instr): # caso não tenha redefinição
                    union((i, "before", v), (i, "after", v))



   # ligando after de uma instr ao before da próxima
    for block_id, block in cfg.blocks.items():
        for i in range(block.start, block.stop - 1):
            for v in points.after[i] & points.before[i + 1]:
                union((i, "after", v), (i+1, "before", v))

        # ligando entre blocos separados
        if not cfg.blocks[block_id].successors:
            continue

        successors = cfg.blocks[block_id].successors
        for s in successors:
            last = block.stop - 1 # ultimo do bloco atual
            first = cfg.blocks[s].start # primeiro do próximo bloco
            for v in points.after[last] & points.before[first]:
                union((last, "after", v), (first, "before", v))



    # montar o resultado encontrando as raízes e separando os LRs para cada raíz
    ids = {}
    ranges = {}
    ordered_parent = sorted(parent.keys(), key=lambda p: (p[0], p[1] == "after", p[2].id)) # ordenando pela ordem das instr, before antes e id do Vreg; Só pra garantir a ordem de LR "n"
    for point in ordered_parent:
        root = find(point) # raíz
        if root not in ids:
            ids[root] = ir.VReg(cfg.function.function, len(ids)) #símbolo da funcão e id do LR | (i, after, v) -> LR
        ranges[point] = ids[root] # (i, phase, v) -> LR

    return ranges
