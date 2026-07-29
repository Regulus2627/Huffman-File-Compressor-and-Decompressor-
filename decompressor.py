"""
decompressor.py
Handles decompression: .huff binary file -> restored text file

Pipeline:
1. Read .huff file
2. Extract padding, code map, binary data
3. Convert bytes back to bit string
4. Remove padding bits
5. Decode using reverse code map
6. Write restored text file
"""

import json
from huffman_core import HuffmanCoder


def decompress(input_path, output_path):
    """
    Decompress a .huff file and restore the original text.
    
    Args:
        input_path: Path to the compressed .huff file
        output_path: Path to save the restored text file
    
    Returns:
        int: Number of characters restored
    """
    coder = HuffmanCoder()

    # 1. Read compressed file
    with open(input_path, 'rb') as f:
        # Read padding byte
        padding_bytes = f.read(1)
        if not padding_bytes:
            raise ValueError("Invalid .huff file: no padding byte")
        padding = padding_bytes[0]

        # Read code map length (4 bytes)
        map_len_bytes = f.read(4)
        if len(map_len_bytes) < 4:
            raise ValueError("Invalid .huff file: no code map length")
        map_len = int.from_bytes(map_len_bytes, 'big')

        # Read code map JSON
        code_map_bytes = f.read(map_len)
        if len(code_map_bytes) < map_len:
            raise ValueError("Invalid .huff file: code map truncated")
        code_map_json = code_map_bytes.decode('utf-8')
        codes = json.loads(code_map_json)

        # Read remaining binary data
        byte_data = f.read()

    # 2. Convert bytes back to bit string
    bit_string = ''
    for byte in byte_data:
        bit_string += format(byte, '08b')

    # 3. Remove padding bits
    if padding > 0:
        bit_string = bit_string[:-padding]

    # 4. Decode bits back to text
    restored_text = coder.decode_text(bit_string, codes)

    # 5. Write restored file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(restored_text)

    return len(restored_text)
