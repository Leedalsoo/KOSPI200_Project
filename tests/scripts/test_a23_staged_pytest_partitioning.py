import pytest

from scripts.run_staged_clean_full_pytest import build_pytest_env, partition_nodeids


def test_partition_nodeids_splits_large_files_without_losing_or_reordering_nodes():
    nodeids = [
        "tests/z/test_last.py::test_z1",
        "tests/a/test_first.py::test_a1",
        "tests/z/test_last.py::test_z2",
        "tests/z/test_last.py::test_z3",
        "tests/a/test_first.py::test_a2",
        "tests/z/test_last.py::test_z4",
        "tests/z/test_last.py::test_z5",
    ]

    stages = partition_nodeids(nodeids, max_nodes_per_stage=2)

    assert [label for label, _ in stages] == [
        "tests/a/test_first.py__chunk_001",
        "tests/z/test_last.py__chunk_001",
        "tests/z/test_last.py__chunk_002",
        "tests/z/test_last.py__chunk_003",
    ]
    assert all(0 < len(chunk) <= 2 for _, chunk in stages)
    assert [node for _, chunk in stages for node in chunk] == [
        "tests/a/test_first.py::test_a1",
        "tests/a/test_first.py::test_a2",
        "tests/z/test_last.py::test_z1",
        "tests/z/test_last.py::test_z2",
        "tests/z/test_last.py::test_z3",
        "tests/z/test_last.py::test_z4",
        "tests/z/test_last.py::test_z5",
    ]


def test_partition_nodeids_rejects_invalid_stage_size():
    with pytest.raises(ValueError, match="MAX_NODES_PER_STAGE_MUST_BE_POSITIVE"):
        partition_nodeids(["tests/a/test_one.py::test_one"], max_nodes_per_stage=0)


def test_partition_nodeids_rejects_non_test_nodeids():
    with pytest.raises(ValueError, match="UNSUPPORTED_NODEID"):
        partition_nodeids(["src/module.py::function"], max_nodes_per_stage=10)

def test_build_pytest_env_pins_temp_and_python_bytecode_cache_under_d_drive(tmp_path):
    env = build_pytest_env(tmp_path)

    assert env["TEMP"] == str(tmp_path)
    assert env["TMP"] == str(tmp_path)
    assert env["PYTHONPYCACHEPREFIX"] == str(tmp_path / "PythonCache")
    assert (tmp_path / "PythonCache").is_dir()
