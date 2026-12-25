from merkle_sync.tree import MerkleTree


def test_identical_data_produces_identical_root_hash():
    tree_a = MerkleTree({"a": "1", "b": "2", "c": "3"})
    tree_b = MerkleTree({"c": "3", "b": "2", "a": "1"})
    assert tree_a.root_hash() == tree_b.root_hash()


def test_different_value_changes_root_hash():
    tree_a = MerkleTree({"a": "1", "b": "2"})
    tree_b = MerkleTree({"a": "1", "b": "999"})
    assert tree_a.root_hash() != tree_b.root_hash()


def test_empty_trees_have_matching_root_hash():
    tree_a = MerkleTree({})
    tree_b = MerkleTree({})
    assert tree_a.root_hash() == tree_b.root_hash()


def test_root_matches_helper():
    tree_a = MerkleTree({"a": "1"})
    tree_b = MerkleTree({"a": "1"})
    tree_c = MerkleTree({"a": "2"})
    assert tree_a.root_matches(tree_b)
    assert not tree_a.root_matches(tree_c)


def test_diff_keys_detects_changed_value():
    tree_a = MerkleTree({"a": "1", "b": "2", "c": "3"})
    tree_b = MerkleTree({"a": "1", "b": "changed", "c": "3"})
    assert MerkleTree.diff_keys(tree_a, tree_b) == ["b"]


def test_diff_keys_detects_missing_and_extra_keys():
    tree_a = MerkleTree({"a": "1", "b": "2"})
    tree_b = MerkleTree({"a": "1", "c": "3"})
    assert MerkleTree.diff_keys(tree_a, tree_b) == ["b", "c"]


def test_diff_keys_empty_when_identical():
    tree_a = MerkleTree({"a": "1", "b": "2"})
    tree_b = MerkleTree({"a": "1", "b": "2"})
    assert MerkleTree.diff_keys(tree_a, tree_b) == []


def test_height_grows_logarithmically_with_leaf_count():
    small = MerkleTree({str(i): str(i) for i in range(4)})
    large = MerkleTree({str(i): str(i) for i in range(64)})
    assert large.height() > small.height()


def test_odd_number_of_leaves_still_produces_single_root():
    tree = MerkleTree({"a": "1", "b": "2", "c": "3"})
    assert isinstance(tree.root_hash(), str)
    assert len(tree.root_hash()) == 64  # sha256 hex digest


def test_keys_returns_sorted_list():
    tree = MerkleTree({"z": "1", "a": "2", "m": "3"})
    assert tree.keys() == ["a", "m", "z"]


def test_single_item_tree_root_is_leaf_hash_based():
    tree_a = MerkleTree({"only": "value"})
    tree_b = MerkleTree({"only": "value"})
    tree_c = MerkleTree({"only": "different"})
    assert tree_a.root_hash() == tree_b.root_hash()
    assert tree_a.root_hash() != tree_c.root_hash()
