import streamlit as st
import cv2
import numpy as np
from datetime import datetime

st.set_page_config(page_title="Photo Labs", layout="wide")

st.sidebar.title("Photo Labs")

DEFAULT_SETTINGS = {
    "blur": 0,
    "gaussian_blur": 0,
    "sharping": False,
    "remove_noise": 0,
    "horizontal": False,
    "vertical": False,
    "rotation": 0,
    "gaussian_noise": 0,
    "width": "",
    "height": ""
}

if "activities" not in st.session_state:
    st.session_state.activities = []

if "activity_id" not in st.session_state:
    st.session_state.activity_id = 0

for key, value in DEFAULT_SETTINGS.items():
    st.session_state.setdefault(key, value)

if "last_settings" not in st.session_state:
    st.session_state.last_settings = {
        key: st.session_state[key]
        for key in DEFAULT_SETTINGS
    }


# --------------------------------------------------
# ACTIVITY FUNCTIONS
# --------------------------------------------------

def add_activity(name, key):

    # Previous complete settings
    before = st.session_state.last_settings.copy()

    # Current settings after the change
    after = before.copy()
    after[key] = st.session_state[key]

    st.session_state.activities.append({
        "id": st.session_state.activity_id,
        "activity": f"{name}: {st.session_state[key]}",
        "key": key,
        "value": st.session_state[key],
        "before": before,
        "after": after,
        "time": datetime.now()
    })

    st.session_state.activity_id += 1

    # Update the last known settings
    st.session_state.last_settings = after.copy()


def record_change(name, key):
    add_activity(name, key)


def restore_settings():

    settings = DEFAULT_SETTINGS.copy()

    # Rebuild the settings from the remaining activities
    for activity in st.session_state.activities:

        activity["before"] = settings.copy()

        settings[activity["key"]] = activity["value"]

        activity["after"] = settings.copy()

    # Apply the rebuilt settings
    for key, value in settings.items():
        st.session_state[key] = value

    st.session_state.last_settings = settings.copy()


def undo():

    if st.session_state.activities:

        # Remove the latest activity
        activity = st.session_state.activities.pop()

        # Restore the complete previous state
        previous_settings = activity["before"]

        for key, value in previous_settings.items():
            st.session_state[key] = value

        st.session_state.last_settings = previous_settings.copy()


def delete_activity(activity_id):

    st.session_state.activities = [
        activity
        for activity in st.session_state.activities
        if activity["id"] != activity_id
    ]

    # Rebuild settings after deleting an activity
    restore_settings()


def reset():

    st.session_state.activities = []

    for key, value in DEFAULT_SETTINGS.items():
        st.session_state[key] = value

    st.session_state.last_settings = DEFAULT_SETTINGS.copy()


blur = st.sidebar.slider(
    "Blur", 0, 21, key="blur",
    on_change=record_change,
    args=("Blur", "blur")
)

gaussian_blur = st.sidebar.slider(
    "Gaussian Blur", 0, 11, key="gaussian_blur",
    on_change=record_change,
    args=("Gaussian Blur", "gaussian_blur")
)

sharping = st.sidebar.toggle(
    "Sharpening", key="sharping",
    on_change=record_change,
    args=("Sharpening", "sharping")
)

remove_noise = st.sidebar.slider(
    "Remove Noise", 0, 5, key="remove_noise",
    on_change=record_change,
    args=("Noise Removal", "remove_noise")
)

st.sidebar.header("Flip")

horizontal = st.sidebar.toggle(
    "Flip Horizontally", key="horizontal",
    on_change=record_change,
    args=("Horizontal Flip", "horizontal")
)

vertical = st.sidebar.toggle(
    "Flip Vertically", key="vertical",
    on_change=record_change,
    args=("Vertical Flip", "vertical")
)

rotation = st.sidebar.slider(
    "Rotation", 0, 270, key="rotation", step=45,
    on_change=record_change,
    args=("Rotation", "rotation")
)

gaussian_noise = st.sidebar.slider(
    "Gaussian Noise", 0, 15, key="gaussian_noise",
    on_change=record_change,
    args=("Gaussian Noise", "gaussian_noise")
)

st.sidebar.header("Resize")

width = st.sidebar.text_input(
    "Width", key="width",
    on_change=record_change,
    args=("Width", "width")
)

height = st.sidebar.text_input(
    "Height", key="height",
    on_change=record_change,
    args=("Height", "height")
)

st.sidebar.button("Reset", on_click=reset)

st.button(
    "Undo",
    on_click=undo,
    disabled=not st.session_state.activities
)


def apply_random_filter(image):
    result = image.copy()

    if blur != 0:
        kernel_size = blur

        result = cv2.blur(
            result,
            (kernel_size, kernel_size)
        )

    if gaussian_blur != 0:
        kernel_size = gaussian_blur

        if kernel_size % 2 == 0:
            kernel_size += 1

        result = cv2.GaussianBlur(
            result,
            (kernel_size, kernel_size),
            0
        )

    if sharping:
        kernel_size = np.array([
            [0, -1, 0],
            [-1, 5, -1],
            [0, -1, 0]
        ])

        result = cv2.filter2D(
            result, -1, kernel_size
        )

    if remove_noise != 0:
        kernel_size = remove_noise

        if kernel_size <= 1:
            kernel_size = 3

        if kernel_size % 2 == 0:
            kernel_size += 1

        result = cv2.medianBlur(
            result, kernel_size
        )

    if horizontal:
        result = cv2.flip(result, 1)

    if vertical:
        result = cv2.flip(result, 0)

    if rotation != 0:
        h, w = result.shape[:2]
        center = (w // 2, h // 2)

        matrix = cv2.getRotationMatrix2D(
            center, rotation, 1
        )

        result = cv2.warpAffine(
            result, matrix, (w, h)
        )

    if gaussian_noise != 0:
        sigma = gaussian_noise

        noise = np.random.normal(
            0, sigma, result.shape
        )

        result = np.clip(
            result.astype(np.float32) + noise,
            0, 255
        )

        result = result.astype(np.uint8)

    if width.strip() != "" and height.strip() != "":
        try:
            new_width = int(width)
            new_height = int(height)

            if new_width > 0 and new_height > 0:
                result = cv2.resize(
                    result,
                    (new_width, new_height)
                )

        except ValueError:
            st.error("Please enter valid dimensions.")

    return result


file = st.file_uploader(
    "Image Upload",
    type=["png", "jpg", "jpeg"]
)

if file:

    file_bytes = np.asarray(
        bytearray(file.getvalue()),
        dtype=np.uint8
    )

    original_image = cv2.imdecode(
        file_bytes,
        cv2.IMREAD_COLOR
    )

    if original_image is not None:

        edited = apply_random_filter(original_image)

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Before")

            st.image(
                original_image,
                channels="BGR",
                use_container_width=True
            )

            st.header("History")

            for i, activity in enumerate(
                    st.session_state.activities, start=1
            ):
                timestamp = activity["time"].strftime(
                    "%H:%M:%S"
                )

                history_col, delete_col = st.columns(
                    [0.85, 0.15]
                )

                with history_col:
                    st.caption(
                        f"{i}) [{timestamp}] "
                        f"{activity['activity']}"
                    )

                with delete_col:
                    st.button(
                        "X",
                        key=f"delete_{activity['id']}",
                        on_click=delete_activity,
                        args=(activity["id"],),
                        type="tertiary",
                        help="Delete activity"
                    )

        with col2:

            st.subheader("After")

            st.image(
                edited,
                channels="BGR",
                use_container_width=True
            )

            st.download_button(
                "Download Image",
                cv2.imencode(".png", edited)[1].tobytes(),
                "edited_image.png",
                "image/png"
            )

    else:
        st.error("Could not read the uploaded image.")
