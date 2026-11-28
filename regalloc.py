"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness


def allocate(graph, registers=REGISTERS, *, trace=None):
    # transforma o pool em tupla pra garantir que da pra percorrer varias vezes sem mexer no original
    pool = tuple(registers)
    # quantidade de registradores disponiveis (o k do algoritmo)
    k = len(pool)

    # guarda os nos que ainda tao ativos no grafo
    ativos = set(graph)

    # faz uma copia do grafo pra nao alterar o dicionario que veio de fora
    copia = {}
    # copia cada no e os vizinhos dele que existem no grafo
    for no, vizinhos in graph.items():
        copia[no] = set(vizinhos) & ativos

    # pilha onde a gente vai jogando os nos conforme vai removendo no simplify
    pilha = []

    # fase de simplify: vai tirando os nos do grafo ate nao sobrar nenhum
    while copia:
        escolhido = None
        candidato = False

        # procura algum no que tenha grau menor que k
        for no, vizinhos in copia.items():
            # se achou um no com menos de k vizinhos ativos, ja pode tirar ele tranquilo
            if len(vizinhos) < k:
                escolhido = no
                break

        # se nenhum no tiver grau menor que k, tem que escolher um candidato a spill
        if escolhido is None:
            # heuristica simples: pega o no com maior grau residual no momento
            escolhido = max(copia, key=lambda n: len(copia[n]))
            candidato = True

        # tira o no escolhido da copia e pega os vizinhos ativos dele
        vizinhos_removido = copia.pop(escolhido)

        # atualiza os vizinhos que ainda tao no grafo tirando o no removido deles
        for vizinho in vizinhos_removido:
            # so tira se o vizinho ainda estiver ativo na copia
            if vizinho in copia:
                copia[vizinho].discard(escolhido)

        # bota o no na pilha pra colorir depois na ordem contraria
        pilha.append(escolhido)

        # se passaram a lista de trace nos testes, registra a remocao e se foi candidato
        if trace is not None:
            trace.append((escolhido, candidato))

    # dicionario final com o registrador de cada no (ou none se der spill)
    alocacao = {}

    # fase de select: vai desempilhando na ordem inversa e tentando dar uma cor
    while pilha:
        no = pilha.pop()

        # junta todas as cores que os vizinhos originais ja coloridos estao usando
        cores_usadas = set()
        for vizinho in graph[no]:
            cor_vizinho = alocacao.get(vizinho)
            # se o vizinho ja tem registrador (spill com none nao ocupa cor), bloqueia essa cor
            if cor_vizinho is not None:
                cores_usadas.add(cor_vizinho)

        # tenta achar a primeira cor livre no pool (mesmo se o no foi candidato a spill)
        cor_escolhida = None
        for reg in pool:
            # se o registrador nao ta sendo usado por nenhum vizinho, escolhe ele e para
            if reg not in cores_usadas:
                cor_escolhida = reg
                break

        # salva a cor achada, ou none se realmente nao sobrou nenhum registrador livre
        alocacao[no] = cor_escolhida

    # devolve o mapa final de alocacao
    return alocacao
