import os

# Precomputed b"<letter><count>" for the short runs that dominate the
# inputs, so the hot loop is one table lookup and one list append per run.
RUN = (
    [None] * 97
    + [[bytes((c,)) + str(i).encode() for i in range(32)] for c in range(97, 123)]
    + [None] * 133
)


def all_ones(data):
    """True when no two neighbouring bytes are equal (every run length 1).

    XOR of the data against itself shifted by one byte, as big integers:
    a zero byte in the result marks a repeated letter. All C speed.
    """
    diff = int.from_bytes(data[:-1], "little") ^ int.from_bytes(data[1:], "little")
    return diff.to_bytes(len(data) - 1, "little").count(0) == 0


def encode(data):
    if not data:
        return b""
    # Fast path: every run has length 1, so the encoding is the data with
    # a "1" interleaved after each letter. A short sample gates the full
    # check, so inputs with repeated letters pay almost nothing for this.
    if len(data) > 4096 and all_ones(data[:4096]) and all_ones(data):
        out = bytearray(2 * len(data))
        out[0::2] = data
        out[1::2] = b"1" * len(data)
        return out
    # General path: one pass over the bytes, flushing each finished run
    # from the table. The appended newline is a sentinel that flushes the
    # final run; it is never flushed itself.
    data = data + b"\n"
    parts = []
    append = parts.append
    run = RUN
    prev = data[0]
    count = 1
    for c in data[1:]:
        if c == prev:
            count += 1
        else:
            append(
                run[prev][count]
                if count < 32
                else bytes((prev,)) + str(count).encode()
            )
            prev = c
            count = 1
    return b"".join(parts)


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as fh:
        data = fh.read().rstrip(b"\r\n")
    result = encode(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out_name, "wb") as fh:
        fh.write(result)
        fh.write(b"\n")


if __name__ == "__main__":
    main()
