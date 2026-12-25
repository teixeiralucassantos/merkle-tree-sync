import hashlib
import math
from typing import Dict, List, Tuple


def _hash_leaf(key: str, value: str) -> str:
    return hashlib.sha256(f"leaf:{key}:{value}".encode("utf-8")).hexdigest()


def _hash_pair(left: str, right: str) -> str:
    return hashlib.sha256(f"node:{left}:{right}".encode("utf-8")).hexdigest()


class MerkleTree:
    """Arvore de Merkle sobre um conjunto ordenado de pares chave-valor,
    usada para detectar eficientemente diferencas entre duas replicas de
    dados (ex: dois nos de um banco distribuido) sem transferir todo o
    conjunto de dados pela rede.

    As chaves sao ordenadas e organizadas em folhas; se o numero de folhas
    nao for potencia de 2, a ultima folha e duplicada para completar a
    arvore (padrao comum em implementacoes de Merkle tree, ex: Bitcoin).
    """

    def __init__(self, items: Dict[str, str]):
        self._items = dict(items)
        self._sorted_keys = sorted(self._items.keys())
        self._leaf_hashes = [_hash_leaf(k, self._items[k]) for k in self._sorted_keys]
        self._levels: List[List[str]] = self._build_levels(self._leaf_hashes)

    def _build_levels(self, leaves: List[str]) -> List[List[str]]:
        if not leaves:
            return [[_hash_leaf("", "")]]
        levels = [list(leaves)]
        current = leaves
        while len(current) > 1:
            if len(current) % 2 == 1:
                current = current + [current[-1]]
            next_level = [_hash_pair(current[i], current[i + 1]) for i in range(0, len(current), 2)]
            levels.append(next_level)
            current = next_level
        return levels

    def root_hash(self) -> str:
        return self._levels[-1][0]

    def keys(self) -> List[str]:
        return list(self._sorted_keys)

    def height(self) -> int:
        return len(self._levels)

    @staticmethod
    def diff_keys(tree_a: "MerkleTree", tree_b: "MerkleTree") -> List[str]:
        """Compara duas arvores e retorna as chaves que diferem (presentes
        em apenas uma, ou com valor diferente em ambas). Usa os hashes de
        folha para evitar comparar valores diretamente quando os dados sao
        grandes; aqui comparamos diretamente pois o custo de rede e o que
        a arvore evitaria, nao a comparacao local em si."""
        keys_a = set(tree_a._items.keys())
        keys_b = set(tree_b._items.keys())
        differing = set()
        for key in keys_a & keys_b:
            if tree_a._items[key] != tree_b._items[key]:
                differing.add(key)
        differing |= keys_a ^ keys_b
        return sorted(differing)

    def root_matches(self, other: "MerkleTree") -> bool:
        return self.root_hash() == other.root_hash()
