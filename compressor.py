"""
compressor.py
Handles compression: text file -> .huff binary file

Pipeline:
1. Read input file
2. Build frequency table, heap, tree, codes (via huffman_core)
3. Encode text to binary string
4. Pad bits to byte-align
5. Write .huff file: [padding_byte][code_map_length][code_map_json][binary_data]
"""

import json
from huffman_core import HuffmanCoder


def compress(input_path, output_path):
    """
    Compress a text file and save as .huff file.
    
    Args:
        input_path: Path to the input text file
        output_path: Path to save the compressed .huff file
    
    Returns:
        tuple: (original_size, compressed_size) in bytes
    """
    # 1. Read input file
    with open(input_path, 'r', encoding='utf-8') as f:
        text = f.read()

    if not text:
        raise ValueError("Input file is empty. Nothing to compress.")

    original_size = len(text.encode('utf-8'))

    # 2. Core Huffman logic
    coder = HuffmanCoder()
    freq = coder.build_frequency_table(text)
    heap = coder.build_heap(freq)
    tree = coder.build_tree(heap)
    codes = coder.generate_codes(tree)

    # 3. Encode text to binary string
    encoded_bits = coder.encode_text(text, codes)

    # 4. Pad bits to make it byte-aligned
    padding = (8 - len(encoded_bits) % 8) % 8
    encoded_bits = encoded_bits + '0' * padding

    # 5. Convert binary string to bytes
    byte_array = bytearray()
    for i in range(0, len(encoded_bits), 8):
        byte_chunk = encoded_bits[i:i+8]
        byte_array.append(int(byte_chunk, 2))

    # 6. Write .huff file
    # Format: [padding:1B][code_map_len:4B][code_map:JSON][binary_data]
    code_map_json = json.dumps(codes)
    code_map_bytes = code_map_json.encode('utf-8')

    with open(output_path, 'wb') as f:
        # Write padding byte
        f.write(bytes([padding]))
        # Write code map length (4 bytes, big-endian)
        f.write(len(code_map_bytes).to_bytes(4, 'big'))
        # Write code map JSON
        f.write(code_map_bytes)
        # Write binary compressed data
        f.write(bytes(byte_array))

    compressed_size = len(byte_array)

    return original_size, compressed_size, codes, freq
