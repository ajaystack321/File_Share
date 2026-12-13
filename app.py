import streamlit as st
from pathlib import Path
from datetime import datetime
import hashlib
import socket
import os
import html

BASE = Path(__file__).parent
SHARED = BASE / "shared_files"
SHARED.mkdir(exist_ok=True)

st.set_page_config(
    page_title="EasyShare | File Transfer",
    page_icon="📁",
    layout="wide"
)

def get_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "localhost"

def safe_name(name):
    return Path(name.replace("\\", "/")).name

def file_id(path):
    return hashlib.sha256(path.name.encode()).hexdigest()[:12]

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg,#eef4ff,#f8fafc);
}
.block-container {
    max-width: 1050px;
    padding-top: 2rem;
}
.hero {
    background: linear-gradient(120deg,#172554,#2563eb);
    color:white;
    padding:30px;
    border-radius:20px;
    text-align:center;
}
.hero h1 {color:white;font-size:38px;}
.hero p {color:#dbeafe;}
.info {
    background:white;
    border:1px solid #dbeafe;
    border-radius:14px;
    padding:15px;
    margin:10px 0;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>📁 EasyShare</h1>
<p>Fast and Simple File Sharing Between All Your Devices</p>
</div>
""", unsafe_allow_html=True)

ip = get_ip()

st.markdown("### 🌐 Connect Your Devices")
st.info(
    f"Open this address on your other devices: "
    f"http://{ip}:8501\n\n"
    "Keep the computer running and connect all devices to the same Wi-Fi."
)

st.markdown("### 📤 Send Files")

uploaded = st.file_uploader(
    "Select files from your mobile or computer",
    accept_multiple_files=True,
    help="Choose one or more files to share."
)

if uploaded:
    if st.button("⬆️ Upload Files", type="primary", use_container_width=True):
        count = 0
        for file in uploaded:
            name = safe_name(file.name)
            if not name:
                continue

            target = SHARED / name

            # Avoid overwriting files with the same name.
            if target.exists():
                target = SHARED / (
                    f"{Path(name).stem}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
                    f"{Path(name).suffix}"
                )

            target.write_bytes(file.getvalue())
            count += 1

        st.success(f"Successfully shared {count} file(s).")
        st.rerun()

st.divider()

files = sorted(
    [p for p in SHARED.iterdir() if p.is_file()],
    key=lambda p: p.stat().st_mtime,
    reverse=True
)

st.markdown("### 📥 Receive / Download Files")
st.caption(f"{len(files)} file(s) available to all connected devices.")

if not files:
    st.markdown("""
    <div class="info">
    <h3>📂 No files shared yet</h3>
    Upload your first file to make it available on other devices.
    </div>
    """, unsafe_allow_html=True)

for path in files:
    size = path.stat().st_size
    modified = datetime.fromtimestamp(path.stat().st_mtime)
    size_text = (
        f"{size / (1024*1024):.2f} MB"
        if size >= 1024*1024
        else f"{size / 1024:.2f} KB"
    )

    with st.container(border=True):
        col1, col2, col3 = st.columns([3, 1, 1])

        with col1:
            st.markdown(f"**📄 {path.name}**")
            st.caption(f"{size_text} · {modified.strftime('%d %b %Y %I:%M %p')}")

        with col2:
            st.download_button(
                "⬇️ Download",
                data=path.read_bytes(),
                file_name=path.name,
                key=f"download_{file_id(path)}",
                use_container_width=True
            )

        with col3:
            if st.button(
                "🗑️ Delete",
                key=f"delete_{file_id(path)}",
                use_container_width=True
            ):
                path.unlink(missing_ok=True)
                st.rerun()

st.divider()

st.markdown("### 📱 How to Use")
st.markdown("""
1. Start EasyShare on your Windows computer.
2. Connect your mobile and computer to the same Wi-Fi.
3. Open the displayed IP address in your mobile browser.
4. Upload a file from either device.
5. Download that file from any other connected device.

**Important:** Files are stored in the `shared_files` folder on the host computer.
The computer must remain switched on while sharing.
""")

st.caption("EasyShare · Streamlit File Transfer · Local Network")
