import streamlit as st
from biometric import BiometricSystem
import cv2
import numpy as np
from PIL import Image
import time

# Initialize biometric system
biometric_system = BiometricSystem()

st.title("Biometric Security System with ML Training")

# Sidebar for navigation
page = st.sidebar.selectbox("Choose a page", ["Capture Dataset", "Train Model", "Authenticate User", "View Users"])

if page == "Capture Dataset":
    st.header("Capture Dataset for Training")

    name = st.text_input("Enter user name for dataset:")
    num_samples = st.slider("Number of samples to capture:", 10, 100, 50)

    if st.button("Start Capturing Dataset"):
        if name:
            with st.spinner(f"Capturing {num_samples} samples for {name}..."):
                count = biometric_system.capture_dataset(name, num_samples)
                if count > 0:
                    st.success(f"Dataset captured successfully! {count} samples saved for {name}.")
                    # Automatically train the model after capturing dataset
                    with st.spinner("Training model on new dataset..."):
                        success = biometric_system.train_model()
                        if success:
                            st.success("Model trained successfully!")
                            st.info(f"Trained on {len(biometric_system.labels)} users: {list(biometric_system.labels.keys())}")
                        else:
                            st.error("Failed to train model.")
                else:
                    st.error("Failed to capture dataset. Check camera connection.")
        else:
            st.error("Please enter a name.")

elif page == "Train Model":
    st.header("Train the ML Model")

    if st.button("Train Model"):
        with st.spinner("Training model..."):
            success = biometric_system.train_model()
            if success:
                st.success("Model trained successfully!")
                st.info(f"Trained on {len(biometric_system.labels)} users: {list(biometric_system.labels.keys())}")
            else:
                st.error("Failed to train model. No datasets found.")

elif page == "Authenticate User":
    st.header("Authenticate User")

    run = st.checkbox("Start Webcam for Authentication")
    FRAME_WINDOW = st.image([])
    camera = cv2.VideoCapture(0)

    if run:
        while run:
            ret, frame = camera.read()
            if ret:
                # Display frame
                FRAME_WINDOW.image(frame, channels="BGR")

                # Authenticate user
                success, message = biometric_system.authenticate_user(frame)

                if success:
                    st.success(message)
                    time.sleep(2)  # Show success message for 2 seconds
                elif "No face detected" not in message:
                    st.info(message)

    if not run and camera.isOpened():
        camera.release()

elif page == "View Users":
    st.header("Enrolled Users")

    import os
    dataset_path = 'datasets'
    if os.path.exists(dataset_path):
        users = [d for d in os.listdir(dataset_path) if os.path.isdir(os.path.join(dataset_path, d))]
        if users:
            st.write("Enrolled users:")
            for user in users:
                user_path = os.path.join(dataset_path, user)
                num_samples = len([f for f in os.listdir(user_path) if f.endswith('.jpg')])
                st.write(f"- {user}: {num_samples} samples")
        else:
            st.info("No users enrolled yet.")
    else:
        st.info("No datasets directory found.")
