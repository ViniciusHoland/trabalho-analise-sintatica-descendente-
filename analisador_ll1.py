import sys

VAZIO = "λ"
FIM = "$"


def ler_gramatica(caminho):
    regras = []
    with open(caminho, encoding="utf-8") as arquivo:
        for linha in arquivo:
            linha = linha.strip()
            if not linha:
                continue
            esquerda, direita = linha.split("->")
            esquerda = esquerda.strip()
            for alternativa in direita.split("|"):
                simbolos = alternativa.split()
                if simbolos == [VAZIO]:
                    simbolos = []
                regras.append((esquerda, simbolos))
    return regras


def calcular_conjuntos(regras):
    nao_terminais = []
    for esquerda, _ in regras:
        if esquerda not in nao_terminais:
            nao_terminais.append(esquerda)
    inicial = nao_terminais[0]

    nullable = set()
    first = {n: set() for n in nao_terminais}
    follow = {n: set() for n in nao_terminais}
    follow[inicial].add(FIM)

    def first_da_sequencia(sequencia):
        resultado = set()
        for simbolo in sequencia:
            if simbolo not in nao_terminais:
                resultado.add(simbolo)
                return resultado, False
            resultado |= first[simbolo]
            if simbolo not in nullable:
                return resultado, False
        return resultado, True

    mudou = True
    while mudou:
        mudou = False
        for esquerda, direita in regras:
            primeiros, anulavel = first_da_sequencia(direita)
            if anulavel and esquerda not in nullable:
                nullable.add(esquerda)
                mudou = True
            if not primeiros <= first[esquerda]:
                first[esquerda] |= primeiros
                mudou = True

    mudou = True
    while mudou:
        mudou = False
        for esquerda, direita in regras:
            for i, simbolo in enumerate(direita):
                if simbolo not in nao_terminais:
                    continue
                primeiros, anulavel = first_da_sequencia(direita[i + 1:])
                novos = set(primeiros)
                if anulavel:
                    novos |= follow[esquerda]
                if not novos <= follow[simbolo]:
                    follow[simbolo] |= novos
                    mudou = True

    return nao_terminais, nullable, first, follow, first_da_sequencia


def montar_tabela(regras, nao_terminais, follow, first_da_sequencia):
    tabela = {}
    for numero, (esquerda, direita) in enumerate(regras, start=1):
        primeiros, anulavel = first_da_sequencia(direita)
        colunas = set(primeiros)
        if anulavel:
            colunas |= follow[esquerda]
        for terminal in colunas:
            tabela.setdefault((esquerda, terminal), []).append(numero)
    eh_ll1 = all(len(v) == 1 for v in tabela.values())
    return tabela, eh_ll1


def texto_regra(regras, numero):
    esquerda, direita = regras[numero - 1]
    return f"{esquerda} → {' '.join(direita) if direita else VAZIO}"


def reconhecer(cadeia, regras, nao_terminais, tabela):
    entrada = list(cadeia) + [FIM]
    pilha = [FIM, nao_terminais[0]]
    posicao = 0
    passos = []
    while True:
        topo = pilha[-1]
        atual = entrada[posicao]
        linha_pilha = " ".join(reversed(pilha))
        linha_entrada = "".join(entrada[posicao:])
        if topo == FIM and atual == FIM:
            passos.append((linha_pilha, linha_entrada, "ACEITA"))
            return passos, True
        if topo not in nao_terminais:
            if topo == atual:
                passos.append((linha_pilha, linha_entrada, f"casar '{atual}'"))
                pilha.pop()
                posicao += 1
                continue
            passos.append((linha_pilha, linha_entrada,
                           f"ERRO no caractere {posicao + 1} ('{atual}'): esperado '{topo}'"))
            return passos, False
        celula = tabela.get((topo, atual))
        if not celula:
            passos.append((linha_pilha, linha_entrada,
                           f"ERRO no caractere {posicao + 1} ('{atual}'): M[{topo}, {atual}] vazia"))
            return passos, False
        numero = celula[0]
        passos.append((linha_pilha, linha_entrada, f"({numero}) {texto_regra(regras, numero)}"))
        pilha.pop()
        pilha.extend(reversed(regras[numero - 1][1]))


def main():
    caminho = sys.argv[1] if len(sys.argv) > 1 else "gramatica.txt"
    cadeias = sys.argv[2:] or ["a[c:c][c]", "a[c:cc][c]"]

    regras = ler_gramatica(caminho)
    nao_terminais, nullable, first, follow, first_da_sequencia = calcular_conjuntos(regras)
    tabela, eh_ll1 = montar_tabela(regras, nao_terminais, follow, first_da_sequencia)

    print("Regras numeradas:")
    for numero in range(1, len(regras) + 1):
        print(f"  {numero}. {texto_regra(regras, numero)}")

    print("\nNão terminal | NULLABLE | FIRST | FOLLOW")
    for n in nao_terminais:
        print(f"  {n:3} | {'Sim' if n in nullable else 'Não'} | "
              f"{{{', '.join(sorted(first[n]))}}} | {{{', '.join(sorted(follow[n]))}}}")

    terminais = sorted({t for (_, t) in tabela.keys()})
    print("\nTabela LL:")
    print("      " + "".join(f"{t:>8}" for t in terminais))
    for n in nao_terminais:
        celulas = ["/".join(str(x) for x in tabela.get((n, t), [])) or "-" for t in terminais]
        print(f"  {n:3} " + "".join(f"{c:>8}" for c in celulas))
    print(f"\nA gramática {'É' if eh_ll1 else 'NÃO é'} LL(1)")

    for cadeia in cadeias:
        passos, aceita = reconhecer(cadeia, regras, nao_terminais, tabela)
        print(f"\nReconhecimento de '{cadeia}' ({len(cadeia)} caracteres):")
        for pilha, entrada, acao in passos:
            print(f"  {pilha:25} | {entrada:12} | {acao}")
        print(f"  Resultado: {'ACEITA' if aceita else 'NÃO ACEITA'}")


if __name__ == "__main__":
    main()
