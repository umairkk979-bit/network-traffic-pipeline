from processing.clean_transform import normalize


def test_normalize_spaces():
    assert normalize("Destination Port") == "destination_port"


def test_normalize_slash():
    assert normalize("Flow Bytes/s") == "flow_bytes_per_s"


def test_normalize_special_characters():
    assert normalize(" Total Fwd Packets ") == "total_fwd_packets"


def test_normalize_lowercase():
    assert normalize("LABEL") == "label"


def test_normalize_repeated_separators():
    assert normalize("Flow---Duration") == "flow_duration"
