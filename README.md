# Merkle Tree Sync

Arvore de Merkle sobre um conjunto de pares chave-valor, usada para
detectar diferencas entre duas replicas de dados de forma eficiente,
sem precisar transferir ou comparar todo o conjunto de dados.

## Funcionalidades

- `MerkleTree(items)`: constroi a arvore a partir de um dicionario
  chave-valor, ordenando as chaves para garantir uma estrutura
  deterministica.
- `root_hash()`: retorna o hash raiz, que resume todo o conteudo da
  arvore — duas arvores com o mesmo conteudo sempre tem a mesma raiz.
- `root_matches(outra)`: compara duas arvores apenas pelo hash raiz (O(1)
  apos construcao), o jeito rapido de saber "sao iguais?" sem olhar os
  dados.
- `MerkleTree.diff_keys(a, b)`: identifica quais chaves diferem entre duas
  arvores (presentes em apenas uma, ou com valores diferentes).

## Problema resolvido

Quando duas replicas de um banco distribuido precisam verificar se estao
sincronizadas, comparar todo o conjunto de dados byte a byte e caro,
principalmente pela rede. Uma arvore de Merkle resume os dados em uma
hierarquia de hashes: se a raiz de duas arvores e igual, os dados sao
identicos (exceto por colisao de hash, praticamente impossivel com
SHA-256); se a raiz difere, o sistema pode usar os niveis intermediarios
da arvore para localizar exatamente quais ramos — e, por fim, quais
chaves — divergem, sem transferir tudo.

## Arquitetura

- `src/merkle_sync/tree.py` — `MerkleTree`: folhas sao `sha256("leaf:chave:valor")`;
  cada nivel acima combina pares com `sha256("node:esquerda:direita")`; se o
  numero de nos em um nivel for impar, o ultimo e duplicado para fechar o
  par (convencao comum em implementacoes de Merkle tree).

## Instalacao

```powershell
pip install -r requirements.txt
```

## Uso

```python
from merkle_sync.tree import MerkleTree

replica_a = MerkleTree({"user:1": "Lucas", "user:2": "Ana"})
replica_b = MerkleTree({"user:1": "Lucas", "user:2": "Ana"})

if replica_a.root_matches(replica_b):
    print("replicas sincronizadas")
else:
    print("diferencas:", MerkleTree.diff_keys(replica_a, replica_b))
```

## Testes

```powershell
pytest -v
```

11 testes cobrindo igualdade e divergencia de hash raiz, deteccao de
chaves alteradas/ausentes/extras, e comportamento com arvores vazias,
de item unico e com numero impar de folhas.

## Limitacoes conhecidas

- Esta implementacao reconstroi a arvore inteira a cada chamada; uma
  versao de producao manteria a arvore persistida e atualizaria apenas os
  caminhos afetados por cada escrita (arvore incremental).
- `diff_keys` aqui compara os dados diretamente para fins didaticos; o
  ganho real de uma Merkle tree em producao viria de comparar apenas os
  hashes dos subramos divergentes entre maquinas, nao os dados completos.

## Licenca

MIT
