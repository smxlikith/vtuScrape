import os

import cv2
import numpy as np
import pytesseract


class ImageToText:
    def __init__(self):
        pytesseract.pytesseract.tesseract_cmd = os.getenv( "TESSERACT_CMD", "/usr/bin/tesseract" )

    @staticmethod
    def upscale_image(image, factor):
        new_width = int(image.shape[1] * factor)
        new_height = int(image.shape[0] * factor)
        upscaled_image = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
        return upscaled_image

    @staticmethod
    def preprocess_image(image):
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        lower_gray = np.array([0, 0, 30])
        upper_gray = np.array([130, 0, 150])
        mask = cv2.inRange(hsv, lower_gray, upper_gray)
        mask = cv2.bitwise_not(mask)
        gray = cv2.adaptiveThreshold(mask, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 29, 2)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 1))
        gray = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
        return gray


    @staticmethod
    def extract(image_bytes):
        np_arr = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        upscaled_image = ImageToText.upscale_image(image, 1)
        processed_image = ImageToText.preprocess_image(upscaled_image)
        custom_config = r'--oem 3 --psm 7 -c tessedit_char_whitelist=abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
        return pytesseract.image_to_string(processed_image, config=custom_config).replace("\n", "")