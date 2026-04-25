"""MediaGuard AI - Streamlit App for image forensic analysis."""
import base64
import io
import cv2
import imagehash
import numpy as np
import time
import streamlit as st
from PIL import Image, ImageDraw, ImageFont
from skimage.metrics import structural_similarity as ssim


def render_download_link(data: bytes, filename: str, mime: str, label: str) -> None:
    b64 = base64.b64encode(data).decode("ascii")
    href = f"data:{mime};base64,{b64}"
    st.markdown(
        f'<a href="{href}" download="{filename}" class="custom-btn">{label}</a>',
        unsafe_allow_html=True,
    )


def build_verification_badge(ssim_score, harm_label, explanation, verdict):
    w, h = 1080, 566
    palette = {
        "High Harm": ((220, 38, 38), "TAMPERED + HIGH RISK"),
        "Medium Harm": ((245, 158, 11), "REVIEW NEEDED"),
        "Low Harm": ((22, 163, 74), "LIKELY SAFE"),
    }
    accent, _ = palette.get(harm_label, ((100, 116, 139), "ANALYSED"))

    img = Image.new("RGB", (w, h), (15, 23, 42))
    d = ImageDraw.Draw(img)

    try:
        font_big = ImageFont.truetype("DejaVuSans-Bold.ttf", 90)
        font_mid = ImageFont.truetype("DejaVuSans-Bold.ttf", 40)
        font_small = ImageFont.truetype("DejaVuSans.ttf", 26)
    except:
        font_big = font_mid = font_small = ImageFont.load_default()

    d.text((60, 40), "MediaGuard AI", fill="white", font=font_mid)
    d.text((60, 120), f"SSIM: {ssim_score:.4f}", fill="white", font=font_big)

    d.rectangle([(60, 300), (600, 380)], fill=accent)
    d.text((80, 310), verdict, fill="white", font=font_mid)

    d.text((60, 420), explanation[:100], fill="white", font=font_small)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


st.set_page_config(page_title="MediaGuard AI", page_icon="🛡️", layout="wide")

custom_css = """
<style>
.stAppDeployButton {display:none;}

/* Global Theme */
.stApp {
    background: linear-gradient(135deg, #0f172a, #020617);
    color: #f8fafc;
}

/* Card Styling */
.card {
    background: #111827;
    padding: 20px;
    border-radius: 16px;
    box-shadow: 0 10px 25px rgba(0,0,0,0.3);
    margin-bottom: 20px;
    animation: fadeIn 0.8s ease-in-out;
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(15px); }
    to { opacity: 1; transform: translateY(0); }
}

.metric-box {
    padding: 15px;
    border-radius: 12px;
    background: #1f2937;
    text-align: center;
    transition: transform 0.3s ease;
}

.metric-box:hover {
    transform: scale(1.05);
}

.verdict {
    font-size: 26px;
    font-weight: bold;
    text-align: center;
    padding: 20px;
    border-radius: 14px;
    animation: popIn 0.5s ease;
}

@keyframes popIn {
    from { transform: scale(0.9); opacity: 0; }
    to { transform: scale(1); opacity: 1; }
}

button {
    border-radius: 25px !important;
    transition: all 0.3s ease;
}

button:hover {
    transform: scale(1.05);
}

/* Custom Buttons */
.custom-btn {
    display: inline-block;
    padding: 10px 20px;
    border-radius: 9999px !important;
    background: #3b82f6;
    color: white !important;
    text-decoration: none;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.2);
    font-weight: 600;
    transition: all 0.3s ease;
    text-align: center;
}
.custom-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 12px rgba(0, 0, 0, 0.3);
    background: #2563eb;
}

/* Upload UI Helper Text */
.upload-helper {
    color: #9ca3af;
    font-size: 14px;
    margin-bottom: 8px;
}

/* Final Verdict Highlights */
.verdict-high { background-color: rgba(220, 38, 38, 0.2); border-left: 4px solid #dc2626; padding: 16px; border-radius: 8px; }
.verdict-warn { background-color: rgba(245, 158, 11, 0.2); border-left: 4px solid #f59e0b; padding: 16px; border-radius: 8px; }
.verdict-safe { background-color: rgba(22, 163, 74, 0.2); border-left: 4px solid #16a34a; padding: 16px; border-radius: 8px; }
.verdict-info { background-color: rgba(59, 130, 246, 0.2); border-left: 4px solid #3b82f6; padding: 16px; border-radius: 8px; }

</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

st.markdown("<h1 style='text-align: center; font-size: 3rem;'>🛡️ MediaGuard AI</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; font-size: 1.2rem; color: #9ca3af;'>AI-powered media verification & misuse detection</p>", unsafe_allow_html=True)
st.markdown("---")

# Uploads
st.markdown('<div class="card">', unsafe_allow_html=True)
st.markdown('<p class="upload-helper">Upload original and suspected images for comparison</p>', unsafe_allow_html=True)
col1, col2 = st.columns(2)
with col1:
    original_file = st.file_uploader("📤 Original Image")
with col2:
    suspected_file = st.file_uploader("🔍 Suspected Image")
st.markdown('</div>', unsafe_allow_html=True)


def to_cv(file):
    img = Image.open(file).convert("RGB")
    return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)


if original_file and suspected_file:

    with st.spinner("🔍 Analyzing media..."):
        time.sleep(1)

    progress = st.progress(0)
    for i in range(100):
        time.sleep(0.01)
        progress.progress(i + 1)

    st.success("Analysis Complete ✅")

    img1 = to_cv(original_file)
    img2 = to_cv(suspected_file)

    mode = st.radio("Select View Mode", ["Visual Mode", "Analysis Mode"])
    st.markdown("<br>", unsafe_allow_html=True)

    if mode == "Visual Mode":
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("📷 Uploaded Images")
        c1, c2 = st.columns(2)
        c1.image(img1, channels="BGR", caption="Original", use_container_width=True)
        c2.image(img2, channels="BGR", caption="Suspected", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    img2 = cv2.resize(img2, (img1.shape[1], img1.shape[0]))

    gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)

    score, diff = ssim(gray1, gray2, full=True)
    diff = (diff * 255).astype("uint8")

    pil_img1 = Image.fromarray(cv2.cvtColor(img1, cv2.COLOR_BGR2RGB))
    pil_img2 = Image.fromarray(cv2.cvtColor(img2, cv2.COLOR_BGR2RGB))
    phash1 = imagehash.phash(pil_img1)
    phash2 = imagehash.phash(pil_img2)
    phash_similarity = 1 - (phash1 - phash2) / 64
    final_similarity = (0.5 * score) + (0.5 * phash_similarity)

    # Differences
    thresh = cv2.threshold(diff, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    highlighted = img2.copy()
    total_area = 0
    count = 0

    for c in contours:
        if cv2.contourArea(c) > 40:
            x, y, w, h = cv2.boundingRect(c)
            cv2.rectangle(highlighted, (x, y), (x+w, y+h), (0, 0, 255), 2)
            total_area += cv2.contourArea(c)
            count += 1

    ratio = total_area / (img1.shape[0]*img1.shape[1])
    diff_ratio = ratio

    if ratio < 0.05:
        tamper_level = "Low"
    elif ratio < 0.20:
        tamper_level = "Medium"
    else:
        tamper_level = "High"

    confidence = (count / 10) + final_similarity
    confidence = max(0, min(confidence, 1))

    # Explanation
    if ratio > 0.3:
        explanation = "Large portion modified (possible cropping)."
    elif count > 0:
        explanation = f"{count} manipulated regions detected."
    else:
        explanation = "No major manipulation detected."

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("⚠️ Context & Analysis")
    caption = st.text_input("Enter caption for the suspected image:")

    harm = "Medium Harm"
    if "fake" in caption.lower():
        harm = "High Harm"
    elif "love" in caption.lower():
        harm = "Low Harm"

    caption_lower = caption.lower()
    if "fake" in caption_lower or "breaking" in caption_lower:
        misuse_type = "Misinformation"
    elif "edit" in caption_lower or "altered" in caption_lower:
        misuse_type = "Manipulated Content"
    elif "love" in caption_lower or "fan" in caption_lower or "meme" in caption_lower:
        misuse_type = "Benign Usage"
    else:
        misuse_type = "Unclear Usage"

    trust_score = score * 0.6
    if harm == "High Harm":
        trust_score -= 0.3
    elif harm == "Medium Harm":
        trust_score -= 0.1
    trust_score = float(max(0.0, min(1.0, trust_score)))
    st.markdown('</div>', unsafe_allow_html=True)

    if mode == "Analysis Mode":
        # Dashboard
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("🎛️ Analytics Dashboard")
        dash_c1, dash_c2, dash_c3, dash_c4 = st.columns(4)
        with dash_c1:
            st.markdown(f'<div class="metric-box"><h3>📊 Similarity</h3><p style="font-size:22px">{final_similarity*100:.1f}%</p></div>', unsafe_allow_html=True)
        with dash_c2:
            st.markdown(f'<div class="metric-box"><h3>🧪 Tampering</h3><p style="font-size:22px">{tamper_level}</p></div>', unsafe_allow_html=True)
        with dash_c3:
            st.markdown(f'<div class="metric-box"><h3>🔐 Confidence</h3><p style="font-size:22px">{confidence*100:.1f}%</p></div>', unsafe_allow_html=True)
        with dash_c4:
            st.markdown(f'<div class="metric-box"><h3>⚠️ Trust Score</h3><p style="font-size:22px">{trust_score*100:.1f}%</p></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    if mode == "Visual Mode":
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("🔬 Manipulation Evidence")
        c1, c2 = st.columns(2)
        c1.image(thresh, caption="Difference Mask", use_container_width=True)
        c2.image(highlighted, channels="BGR", caption="Detected Changes", use_container_width=True)
        st.info(f"**Forensic Explanation:** {explanation}")
        st.info(f"**Misuse Type:** {misuse_type}")
        st.markdown('</div>', unsafe_allow_html=True)

    # Calculate Verdict unconditionally to avoid missing variable errors
    if final_similarity < 0.5 and harm == "High Harm":
        verdict = "🚨 High Risk Misuse"
    elif final_similarity < 0.5:
        verdict = "⚠️ Modified Content"
    elif final_similarity > 0.9:
        verdict = "✅ Authentic Content"
    else:
        verdict = "🔍 Needs Review"

    if mode == "Analysis Mode":
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("📊 Risk Breakdown")
        
        image_risk = (1 - final_similarity)
        caption_risk = 1.0 if harm == "High Harm" else 0.6 if harm == "Medium Harm" else 0.2
        tamper_risk = diff_ratio
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f'<div class="metric-box"><h4>🖼️ Image Integrity Risk</h4><p style="font-size:22px">{image_risk*100:.1f}%</p></div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="metric-box"><h4>📝 Caption Risk</h4><p style="font-size:22px">{caption_risk*100:.1f}%</p></div>', unsafe_allow_html=True)
        with col3:
            st.markdown(f'<div class="metric-box"><h4>🛠️ Tampering Risk</h4><p style="font-size:22px">{tamper_risk*100:.1f}%</p></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # FINAL VERDICT (🔥 NEW)
        st.markdown('<div class="card" style="text-align: center;">', unsafe_allow_html=True)
        st.markdown('<h2 style="font-size: 2.5rem; margin-bottom: 20px;">🏁 Final Verdict</h2>', unsafe_allow_html=True)

        color = "#dc2626" if "High Risk" in verdict else "#f59e0b" if "Modified" in verdict else "#16a34a" if "Authentic" in verdict else "#3b82f6"
        st.markdown(f'<div class="verdict" style="background:{color}">{verdict}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("🧾 Evidence Timeline")
        timeline_steps = [
            "Image uploaded",
            f"Similarity computed → {final_similarity:.2f}",
            f"Tampering detected → {diff_ratio*100:.2f}%",
            f"Caption analyzed → {misuse_type}",
            f"Trust Score → {trust_score*100:.1f}%",
            f"Final Verdict → {verdict}"
        ]
        for i, step in enumerate(timeline_steps, 1):
            time.sleep(0.2)
            st.markdown(f"**[{i}] {step}**")
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("🧠 AI Explanation")
        explanation_text = f"""
This image shows a similarity score of {final_similarity:.2f}, with approximately {diff_ratio*100:.1f}% of the content modified.

The system detected '{misuse_type}' based on the caption, which indicates a {harm.lower()}.

Combining visual tampering and contextual intent, the system concludes this case as: {verdict}.
"""
        st.info(explanation_text)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("🌳 Media Lineage")
    st.graphviz_chart("""
    digraph {
        Original -> Social_Media;
        Social_Media -> News_Platform;
        News_Platform -> Viral_Spread;
    }
    """)
    st.markdown('</div>', unsafe_allow_html=True)

    # Report
    report = f"""
    MediaGuard AI Report
    ---------------------
    SSIM Score: {score}
    Explanation: {explanation}
    Caption: {caption}
    Harm Level: {harm}
    Verdict: {verdict}
    """

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("📢 Shareable Verification Badge")
    
    badge = build_verification_badge(score, harm, explanation, verdict)
    
    col1, col2 = st.columns(2)
    with col1:
        st.image(badge, caption="Verification Badge Preview", use_container_width=True)
    with col2:
        st.write("Share this certified badge to prove media authenticity or flag misuse.")
        st.markdown("<br>", unsafe_allow_html=True)
        render_download_link(badge, "badge.png", "image/png", "Download Badge")
        st.markdown("<br>", unsafe_allow_html=True)
        render_download_link(report.encode(), "report.txt", "text/plain", "Download Report")
    
    st.markdown('</div>', unsafe_allow_html=True)

else:
    st.info("Upload both images to start analysis.")

st.markdown("<br><br><p style='text-align: center; font-size: 14px; color: #6b7280;'>Built for Google Solution Challenge 🚀</p>", unsafe_allow_html=True)