"""เก็บเห็ดเรืองแสง: กด W A S D Q E ตามลำดับในหน้าต่าง (พัฒนาโดย SOISOI)"""
import base64

import cv2
import numpy as np

import mandrake_bot as mb

KEY_DELAY = 0.30     # เว้นระหว่างปุ่มกี่วินาที
SCAN = dict(mb.SCAN, Q=0x10, E=0x12)
_QE = cv2.imdecode(np.frombuffer(base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAACAAAAAUCAAAAADJ+mCTAAABVklEQVQoFVXBMWzMYRwA0PczUtLI3aK39yQYGKhrLN3dWYihBouIJmyikQ5NQ2JhcDFZajL1zmDSRa5lMoi4JiySi+UuBi5CIvnc97/rcO+FkVJfVh4gmRLB+p2YkQ3TkzXJlAhbS4d/nJJ9PPpr+9KcnpGKrCdCp2ZQlvVLdhapdhGyJEKnZlCWnX58Yfj5LAkhSyLenJndvfdWoVUnSAjZku1IvKoba18kSAgTkWg3jLXqBAlhIhLthrFWnSChKVshEl82NxRadYJkXxAPlisGZdntG8d7L1ZJeChbJXRqBmVZv2RnEQlhIty/cmJ4q/XTkUZz5tPLDSSEieDazXNWvjv21Ptnm0YSwkTg/LqFg36/s7YrSwiFJaGwN+/b5Q//FBJCIQmF1wuzlAeyahchq3aFsefXOfn1D3N6RiqyHmGsuXzgkKtbfyXTwr75PR7dlUz7D9N3aVNCRcBbAAAAAElFTkSuQmCC"), np.uint8), 0)
LETTERS = dict(mb.LETTERS, Q=_QE[:, :16], E=_QE[:, 16:])


def read_keys(img):
    return mb.read_keys(img, LETTERS)


def Solver():
    return mb.Solver(lambda: KEY_DELAY)
