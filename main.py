import streamlit as st
import cv2
import numpy as np

st.sidebar.title("Photo Labs")

<<<<<<< HEAD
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

def add_activity(name, key):

    before = st.session_state.last_settings.copy()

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

    st.session_state.last_settings = after.copy()


def record_change(name, key):
    add_activity(name, key)


def restore_settings():

    settings = DEFAULT_SETTINGS.copy()

    for activity in st.session_state.activities:

        activity["before"] = settings.copy()

        settings[activity["key"]] = activity["value"]

        activity["after"] = settings.copy()

    for key, value in settings.items():
        st.session_state[key] = value

    st.session_state.last_settings = settings.copy()


def undo():

    if st.session_state.activities:

        activity = st.session_state.activities.pop()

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

    restore_settings()


=======
>>>>>>> a90f432 (Importing requirements.txt)
def reset():
    st.session_state.blur = 0
    st.session_state.gaussian_blur = 0
    st.session_state.sharping = False
    st.session_state.remove_noise = 0
    st.session_state.flip = 0
    st.session_state.rotation = 0
    st.session_state.gaussian_noise = 0
    st.session_state.width = ""
    st.session_state.height = ""
    st.session_state.horizontal = False
    st.session_state.vertical = False


blur = st.sidebar.slider("Blur", 0, 21, key="blur")
gaussian_blur = st.sidebar.slider("Gaussian Blur", 0, 11, key="gaussian_blur")
sharping = st.sidebar.toggle("Sharping", key="sharping")
remove_noise = st.sidebar.slider("Remove Noise", 0, 5, key="remove_noise")
st.sidebar.header("Flip")
horizontal = st.sidebar.toggle("Flip Horizontally", key="horizontal")
vertical = st.sidebar.toggle("Flip Vertically",key="vertical")
rotation = st.sidebar.slider("Rotation", 0, 270, key="rotation",step=45)
gaussian_noise = st.sidebar.slider("Gaussian Noise", 0, 15, key="gaussian_noise")

st.sidebar.header("Resize")

width = st.sidebar.text_input("Width", key="width")
height = st.sidebar.text_input("Height", key="height")

st.sidebar.button("Reset", on_click=reset)
file = st.file_uploader("Image Upload")


def apply_random_filter(image):
    result = image.copy()

    if blur != 0:
        kernel_size = blur
        result = cv2.blur(result, (kernel_size, kernel_size))

    if gaussian_blur != 0:
        kernel_size = gaussian_blur
        if kernel_size % 2 == 0:
            kernel_size += 1
        result = cv2.GaussianBlur(result, (kernel_size, kernel_size), 0)

    if sharping:
        kernel_size = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
        result = cv2.filter2D(result, -1, kernel_size)

    if remove_noise != 0:
        kernel_size = remove_noise
        if kernel_size <= 1:
            kernel_size = 3
        if kernel_size % 2 == 0:
            kernel_size += 1
        result = cv2.medianBlur(result, kernel_size)
    if horizontal:
        result = cv2.flip(result,1)
    if vertical:
        result = cv2.flip(result,-1)

    if rotation != 0:
        angle = rotation
        h, w = result.shape[:2]
        center = (w // 2, h // 2)
        matrix = cv2.getRotationMatrix2D(center, angle, 1)
        result = cv2.warpAffine(result, matrix, (w, h))

    if gaussian_noise != 0:
        sigma = gaussian_noise
        noise = np.random.normal(0, sigma, result.shape)
        result = np.clip(result.astype(np.float32) + noise, 0, 255)
        result = result.astype(np.uint8)

    if width.strip() != "" and height.strip() != "":
        new_width = int(width)
        new_height = int(height)
        result = cv2.resize(result, (new_width, new_height))

    return result


if file:
    file_bytes = np.asarray(bytearray(file.read()), dtype=np.uint8)
    original_image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    if original_image is not None:
        edited = apply_random_filter(original_image)

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Before")
            st.image(original_image, channels="BGR", use_container_width=True)

        with col2:
            st.subheader("After")
            st.image(edited, channels="BGR", use_container_width=True)
            st.download_button(
                "Download Image",
                cv2.imencode(".png", edited)[1].tobytes(),
                "edited_image.png",
                "image/png"
            )
