"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness
import ir


def build_interference(cfg, points, ranges):
    # cria o dicionario do grafo colocando todo lr encontrado como vertice, mesmo se ficar isolado
    grafo = {}
    for lr in ranges.values():
        # se esse lr ainda nao ta no grafo, inicializa com conjunto vazio de vizinhos
        if lr not in grafo:
            grafo[lr] = set()

    # pega a lista de instrucoes da funcao pra percorrer depois
    instrucoes = cfg.function.instructions

    # se a funcao tiver bloco de entrada, faz a clique entre os lrs vivos antes da primeira instrucao
    if cfg.entry is not None and cfg.entry in points.before:
        # junta os lrs de todos os vregs que ja chegam vivos na entrada
        lrs_entrada = []
        for v in points.before[cfg.entry]:
            lrs_entrada.append(ranges[cfg.entry, "before", v])

        # conecta cada par diferente da entrada formando uma clique
        for i in range(len(lrs_entrada)):
            for j in range(i + 1, len(lrs_entrada)):
                lr_a = lrs_entrada[i]
                lr_b = lrs_entrada[j]
                # garante que nao cria autoaresta
                if lr_a != lr_b:
                    grafo[lr_a].add(lr_b)
                    grafo[lr_b].add(lr_a)

    # agora passa por todas as instrucoes pra ver as interferencias geradas por cada definicao
    for idx, instr in enumerate(instrucoes):
        # pega os vregs definidos por essa instrucao (no maximo um na ir)
        definicoes = ir.defs(instr)

        # se a instrucao nao define nada, nem precisa fazer nada aqui
        if not definicoes:
            continue

        # se for um move, guarda o lr de origem no ponto before pra aplicar a excecao de copia
        lr_origem_move = None
        if isinstance(instr, ir.Move):
            lr_origem_move = ranges.get((idx, "before", instr.src))

        # pega quem ta vivo logo depois dessa instrucao
        vivos_depois = points.after.get(idx, set())

        # pra cada definicao da instrucao, conecta o lr dela com os outros lrs vivos depois
        for d in definicoes:
            lr_def = ranges[idx, "after", d]

            # confere todos os vregs vivos no after dessa instrucao
            for v in vivos_depois:
                lr_vivo = ranges[idx, "after", v]

                # nao liga o lr com ele mesmo (sem autoaresta)
                if lr_vivo == lr_def:
                    continue

                # excecao do move: destino nao interfere com o lr de origem nessa copia
                if lr_origem_move is not None and lr_vivo == lr_origem_move:
                    continue

                # adiciona a aresta nos dois sentidos pro grafo ficar simetrico
                grafo[lr_def].add(lr_vivo)
                grafo[lr_vivo].add(lr_def)

    # devolve o grafo de interferencia montado
    return grafo
