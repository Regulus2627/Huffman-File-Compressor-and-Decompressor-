"""
streamlit_app.py
Interactive web UI for Huffman Compressor & Decompressor

Features:
- Upload .txt files
- Compress with visual metrics (freq table, size comparison)
- Decompress and verify lossless
- Download compressed .huff and restored .txt files
"""

import streamlit as st
import os
import tempfile
import matplotlib.pyplot as plt
from huffman_core import HuffmanCoder
from compressor import compress
from decompressor import decompress

# Page config
st.set_page_config(
    page_title="Huffman File Compressor",
    page_icon="📦",
    layout="centered"
)

# Title
st.title("📦 Huffman File Compressor")
st.markdown("### Lossless Compression using Greedy + Min-Heap + Binary Tree + HashMap")
st.markdown("---")

# File upload
uploaded_file = st.file_uploader("📁 Upload a text file (.txt, .csv, .json)", type=['txt', 'csv', 'json'])

if uploaded_file is not None:
    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix='.txt', mode='wb') as f:
        f.write(uploaded_file.getbuffer())
        input_path = f.name

    input_filename = uploaded_file.name
    st.success(f"✅ Uploaded: **{input_filename}** ({len(uploaded_file.getvalue())} bytes)")

    col1, col2 = st.columns(2)

    # ========== COMPRESS ==========
    with col1:
        if st.button("🗜️ **Compress**", use_container_width=True):
            with st.spinner("Compressing..."):
                output_path = input_path + ".huff"

                try:
                    orig_size, comp_size, codes, freq = compress(input_path, output_path)

                    ratio = (1 - comp_size / orig_size) * 100

                    st.success("✅ Compression complete!")

                    # Metrics
                    mcol1, mcol2, mcol3 = st.columns(3)
                    mcol1.metric("Original", f"{orig_size} bytes")
                    mcol2.metric("Compressed", f"{comp_size} bytes")
                    mcol3.metric("Ratio", f"{ratio:.1f}%")

                    # Bar chart
                    fig, ax = plt.subplots(figsize=(4, 3))
                    ax.bar(['Original', 'Compressed'], [orig_size, comp_size],
                           color=['#3498db', '#2ecc71'], width=0.5)
                    ax.set_ylabel('Size (bytes)')
                    ax.set_title('File Size Comparison')
                    st.pyplot(fig)

                    # Frequency table
                    with st.expander("📊 View Frequency Table"):
                        sorted_freq = dict(sorted(freq.items(), key=lambda x: -x[1]))
                        st.json(sorted_freq)

                    # Codes table
                    with st.expander("🔑 View Huffman Codes"):
                        st.json(codes)

                    # Download button
                    with open(output_path, "rb") as f:
                        st.download_button(
                            label="⬇️ Download Compressed (.huff)",
                            data=f,
                            file_name=input_filename + ".huff",
                            mime="application/octet-stream",
                            use_container_width=True
                        )

                    # Store path for decompression
                    st.session_state['compressed_path'] = output_path
                    st.session_state['original_path'] = input_path

                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")

    # ========== DECOMPRESS ==========
    with col2:
        if st.button("🔓 **Decompress**", use_container_width=True):
            compressed_path = st.session_state.get('compressed_path', None)

            # If we haven't compressed yet, check if user uploaded .huff directly
            if compressed_path is None or not os.path.exists(compressed_path):
                st.warning("⚠️ Please compress a file first, or upload a .huff file.")
            else:
                with st.spinner("Decompressing..."):
                    restored_path = input_path + "_restored.txt"

                    try:
                        chars = decompress(compressed_path, restored_path)

                        # Verify lossless
                        with open(st.session_state['original_path'], 'r') as f1:
                            original_text = f1.read()
                        with open(restored_path, 'r') as f2:
                            restored_text = f2.read()

                        if original_text == restored_text:
                            st.success("✅ Decompressed! **File is identical to original** 🎉")
                            st.balloons()
                        else:
                            st.error("❌ Files don't match!")

                        st.metric("Characters Restored", chars)

                        # Download restored file
                        with open(restored_path, "rb") as f:
                            st.download_button(
                                label="⬇️ Download Restored File",
                                data=f,
                                file_name="restored_" + input_filename,
                                mime="text/plain",
                                use_container_width=True
                            )

                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")

    # Cleanup temp files button
    if st.button("🧹 Clear Session", use_container_width=True):
        st.session_state.clear()
        st.rerun()

st.markdown("---")
st.markdown("### 🧠 DSA Concepts Used")
dcol1, dcol2, dcol3, dcol4 = st.columns(4)
dcol1.info("🔢 **HashMap**\n\nFrequency table")
dcol2.info("📊 **Min-Heap**\n\nPriority queue")
dcol3.info("🌳 **Binary Tree**\n\nHuffman tree")
dcol4.info("🎯 **Greedy**\n\nMerge smallest")
