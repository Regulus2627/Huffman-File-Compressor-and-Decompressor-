"""
huffman_core.py
Core DSA Engine: HashMap, Min-Heap, Binary Tree, Greedy Algorithm, DFS

This module handles:
1. Building frequency table (HashMap)
2. Building min-heap from frequencies (Heap)
3. Building Huffman binary tree (Greedy + Binary Tree)
4. Generating prefix codes via DFS traversal
"""

import heapq


class HuffmanNode:
    """Represents a node in the Huffman binary tree."""
    def __init__(self, char, freq):
        self.char = char        # Character (None for internal/parent nodes)
        self.freq = freq        # Frequency of the character
        self.left = None        # Left child (binary 0)
        self.right = None       # Right child (binary 1)

    # Needed for heapq to compare nodes by frequency
    def __lt__(self, other):
        return self.freq < other.freq


class HuffmanCoder:
    """Encapsulates all Huffman coding logic."""

    def build_frequency_table(self, text):
        """
        Step 1: Count frequency of each character.
        DSA: HashMap / Dictionary
        Time: O(n) where n = length of text
        """
        freq = {}
        for char in text:
            freq[char] = freq.get(char, 0) + 1
        return freq

    def build_heap(self, freq_table):
        """
        Step 2: Build a min-heap from the frequency table.
        DSA: Min-Heap (Priority Queue) using heapq
        Time: O(m) where m = number of unique characters
        """
        heap = []
        for char, freq in freq_table.items():
            node = HuffmanNode(char, freq)
            heapq.heappush(heap, node)
        return heap

    def build_tree(self, heap):
        """
        Step 3: Build the Huffman binary tree.
        DSA: Greedy Algorithm + Binary Tree
        Time: O(m log m) - heap pop/push for each merge

        Greedy choice: always merge the 2 smallest frequency nodes.
        This guarantees optimal compression (proven by Huffman).
        """
        while len(heap) > 1:
            # Pick the two smallest frequency nodes
            left = heapq.heappop(heap)
            right = heapq.heappop(heap)

            # Merge them into a parent node
            merged = HuffmanNode(None, left.freq + right.freq)
            merged.left = left
            merged.right = right

            # Put merged node back in heap
            heapq.heappush(heap, merged)

        # Root of the Huffman tree
        return heap[0] if heap else None

    def generate_codes(self, node, current_code="", codes=None):
        """
        Step 4: Traverse tree to generate binary codes for each character.
        DSA: DFS (Depth-First Search) Tree Traversal
        Time: O(m) where m = number of unique characters

        Rule: Left = '0', Right = '1'
        Characters only exist at leaf nodes => prefix-free codes.
        """
        if codes is None:
            codes = {}

        if node is None:
            return codes

        # Leaf node: this is an actual character
        if node.char is not None:
            # Handle single character case (tree has only one node)
            codes[node.char] = current_code if current_code else "0"
            return codes

        # Recurse left (add '0') and right (add '1')
        self.generate_codes(node.left, current_code + "0", codes)
        self.generate_codes(node.right, current_code + "1", codes)

        return codes

    def encode_text(self, text, codes):
        """
        Convert text to binary string using the generated codes.
        """
        return ''.join(codes[char] for char in text)

    def decode_text(self, encoded_bits, codes):
        """
        Convert binary string back to text using reverse code lookup.
        """
        # Build reverse map: code -> character
        reverse_map = {code: char for char, code in codes.items()}

        decoded = []
        current_code = ""

        for bit in encoded_bits:
            current_code += bit
            if current_code in reverse_map:
                decoded.append(reverse_map[current_code])
                current_code = ""

        return ''.join(decoded)
