import streamlit as st
import pandas as pd

st.set_page_config(page_title="LRC Error Detection", layout="centered")

st.title("📡 Longitudinal Redundancy Check (LRC)")
st.markdown("Computer Networks – Error Detection Technique")

# -------------------------
# SENDER SIDE
# -------------------------
st.header("🧑‍💻 Sender Side")

binary_data = st.text_input("Enter Binary Data Stream", value="101011001110")
cols = st.number_input("Bits per Data Block (columns)", min_value=2, max_value=8, value=4)

def generate_blocks(data, cols):
    blocks = []
    for i in range(0, len(data), cols):
        block = data[i:i+cols]
        if len(block) == cols:
            blocks.append(list(block))
    return blocks

if binary_data:
    if not all(bit in "01" for bit in binary_data):
        st.error("Please enter only binary values (0 or 1)")
        st.stop()

    data_blocks = generate_blocks(binary_data, cols)

    if len(data_blocks) == 0:
        st.warning("Not enough bits to form a data block")
        st.stop()

    df_blocks = pd.DataFrame(data_blocks)
    df_blocks.index = [f"D{i+1}" for i in range(len(df_blocks))]
    df_blocks.columns = [f"B{i+1}" for i in range(cols)]

    st.subheader("📊 Generated Data Blocks")
    st.table(df_blocks)

    # -------------------------
    # LRC CALCULATION
    # -------------------------
    lrc = []
    for col in df_blocks.columns:
        ones_count = df_blocks[col].astype(int).sum()
        lrc_bit = 0 if ones_count % 2 == 0 else 1
        lrc.append(lrc_bit)

    st.subheader("🧮 LRC Calculation (Even Parity)")
    lrc_df = pd.DataFrame([lrc], columns=df_blocks.columns, index=["LRC"])
    st.table(lrc_df)

    # -------------------------
    # TRANSMISSION FORMAT
    # -------------------------
    st.subheader("📤 Data Transmission Format")
    transmission = df_blocks.copy()
    transmission.loc["LRC"] = lrc
    st.table(transmission)

# -------------------------
# RECEIVER SIDE
# -------------------------
st.header("📥 Receiver Side")

st.markdown("""
Receiver **already has the LRC**.  
Enter the received LRC to verify whether error occurred.
""")


received_lrc = st.text_input("Enter Received LRC (e.g. 0101)")

if received_lrc:
    if len(received_lrc) != cols or not all(bit in "01" for bit in received_lrc):
        st.error("Received LRC must match column size and be binary")
        st.stop()

    received_lrc = list(map(int, received_lrc))

    error_detected = False
    error_columns = []

    for i, col in enumerate(df_blocks.columns):
        total_ones = df_blocks[col].astype(int).sum() + received_lrc[i]
        if total_ones % 2 != 0:
            error_detected = True
            error_columns.append(col)

    st.subheader("🔍 Receiver Parity Check Result")

    if error_detected:
        st.error("❌ Error Detected!")
        st.write("Parity mismatch found in columns:", ", ".join(error_columns))
    else:
        st.success("✅ No Error Detected. Data received correctly.")
