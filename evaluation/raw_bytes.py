"""Map GPT-2 vocabulary symbols back to their original bytes mechanically."""
import json


def decode_ids(ids, vocab, eos):
    # GPT-2 byte-level BPE assigns unused Unicode codepoints to remaining bytes.
    ordered = list(range(33, 127)) + list(range(161, 173)) + list(range(174, 256))
    codepoints = ordered.copy()
    for byte in range(256):
        if byte not in ordered:
            codepoints.append(256 + len(ordered) - 188)
            ordered.append(byte)
    char_to_byte = {chr(symbol): byte for symbol, byte in zip(codepoints, ordered)}
    mapping = {index: token for token, index in vocab.items()}
    if ids and ids[-1] == eos:
        ids = ids[:-1]
    try:
        return bytes(char_to_byte[char] for index in ids for char in mapping[index])
    except KeyError as error:
        raise ValueError("Continuation contains a symbol outside the GPT-2 byte alphabet.") from error


def raw_output(row, tokenizer_vocab):
    return decode_ids(row["token_ids"], json.loads(tokenizer_vocab.read_text()), 50256)
