"""Read-only comparison of the two independently installed host builds."""

import hashlib, json, re, subprocess, sys
from pathlib import Path


def inspect(root):
    p = root / "src/Kline/Packages/KlineCore/.build/release/kline-host"
    subprocess.run(["codesign", "--verify", "--strict", p], check=True)
    layout = subprocess.check_output(["otool", "-l", p], text=True)
    signature = int(
        re.search(r"cmd LC_CODE_SIGNATURE\s+cmdsize \d+\s+dataoff (\d+)", layout)[1]
    )
    strings = int(
        re.search(
            r"cmd LC_SYMTAB\s+cmdsize \d+\s+symoff \d+\s+nsyms \d+\s+stroff (\d+)",
            layout,
        )[1]
    )
    uuid = subprocess.check_output(
        ["xcrun", "dwarfdump", "--uuid", p], text=True
    ).split()[1]
    raw = p.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    logs = [
        json.loads(line)
        for line in (root / "install3").read_text().splitlines()
        if line.startswith("{")
    ]
    if logs[1]["manifest"]["binary_sha256"] != digest or logs[2]["same"] is not True:
        raise ValueError("installed build mismatch")
    return raw, dict(
        digest=digest,
        uuid=uuid,
        signature_offset=signature,
        string_table=strings,
        signature_verified=True,
        root_occurrences=raw[strings:signature].count(bytes(root)),
    )


if __name__ == "__main__":
    a, b = map(Path, sys.argv[1:])
    x, first = inspect(a)
    y, second = inspect(b)
    i, j = first["string_table"], first["signature_offset"]
    print(
        json.dumps(
            dict(
                first=first,
                second=second,
                identical=x == y,
                matching_offsets=(i, j)
                == (second["string_table"], second["signature_offset"]),
                prefix_equal=x[:i] == y[:i],
                string_table_after_path_substitution_equal=x[i:j].replace(
                    bytes(a), b"<build>"
                )
                == y[i:j].replace(bytes(b), b"<build>"),
                signature_equal=x[j:] == y[j:],
            ),
            indent=2,
        )
    )
