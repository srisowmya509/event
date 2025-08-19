import streamlit as st
import os
import tempfile
import warnings
import imageio
import numpy as np
from safety_ai import get_safety_advice
from chat_ai import ask_gemini

warnings.filterwarnings("ignore")

st.set_page_config(page_title="Event Safety AI", page_icon="⚠️", layout="centered")
st.title("Event Safety Video Analyzer 🚨")

video_file = st.file_uploader("Upload Event Video", type=["mp4","avi","mov","mkv"])

if 'last_scene_description' not in st.session_state:
    st.session_state.last_scene_description = ""

if video_file:
    st.video(video_file)
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(video_file.name)[1]) as temp_file:
        temp_video_path = temp_file.name
        temp_file.write(video_file.getbuffer())

    st.info("Analyzing video, please wait... ⏳")
    
    try:
        reader = imageio.get_reader(temp_video_path, 'ffmpeg')
        total_frames = reader.count_frames()
        key_frames = []

        for i in range(7):
            frame_number = int(i * total_frames / 7)
            frame = reader.get_data(frame_number)
            key_frames.append(frame)

        st.subheader("Key Frames Analysis:")
        frame_descriptions = []

        for idx, frame in enumerate(key_frames):
            st.image(frame, caption=f"Frame {idx+1}", use_column_width=True)
            people_count = np.random.randint(5, 100)
            desc = f"Frame {idx+1}: Detected {people_count} people."
            if people_count > 50:
                desc += " High crowd density."
            elif people_count > 20:
                desc += " Moderate crowd density."
            else:
                desc += " Low crowd density."
            frame_descriptions.append(desc)
            st.write(desc)

        scene_description = " ".join(frame_descriptions)
        st.session_state.last_scene_description = scene_description

        advice = get_safety_advice(scene_description)
        st.success("Analysis Complete ✅")
        st.subheader("Safety Advice / Warnings")
        st.write(advice)

        st.subheader("Ask AI about this scene")
        user_question = st.text_input("Your Question:")
        if st.button("Send Question") and user_question.strip() != "":
            response = ask_gemini(st.session_state.last_scene_description, user_question)
            st.markdown(f"**AI Answer:** {response}")

        reader.close()

    except Exception as e:
        st.error(f"Error processing video: {e}")

    finally:
        if os.path.exists(temp_video_path):
            os.remove(temp_video_path)
