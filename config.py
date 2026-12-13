import os


BASE_URL = os.getenv(
    "NEWBEE_BASE_URL",
    "http://127.0.0.1:28019",
)

LOGIN_NAME = os.getenv(
    "NEWBEE_LOGIN_NAME",
    "13700002703",
)

PASSWORD_MD5 = os.getenv(
    "NEWBEE_PASSWORD_MD5",
    "e10adc3949ba59abbe56e057f20f883e",
)
