# Aumenta a resolução de um quadro com Real-ESRGAN x4plus (ONNX, bukuroo/RealESRGAN-ONNX), em blocos de 128 px com sobreposição.
import sys, numpy as np, cv2, onnxruntime as ort
src, dst = sys.argv[1], sys.argv[2]
s = ort.InferenceSession("/home/user/sr/x4.onnx", providers=["CPUExecutionProvider"])
img = cv2.imread(src)[:, :, ::-1].astype(np.float32) / 255
H, W = img.shape[:2]; T, O = 128, 16; st = T - 2 * O
out = np.zeros((H * 4, W * 4, 3), np.float32)
pad = np.pad(img, ((O, T + O), (O, T + O), (0, 0)), mode="reflect")
for y in range(0, H, st):
    for x in range(0, W, st):
        tile = pad[y:y + T, x:x + T].transpose(2, 0, 1)[None]
        r = s.run(None, {"image": tile})[0][0].transpose(1, 2, 0)
        h_ = min(st, H - y); w_ = min(st, W - x)
        out[y * 4:(y + h_) * 4, x * 4:(x + w_) * 4] = r[O * 4:(O + h_) * 4, O * 4:(O + w_) * 4]
cv2.imwrite(dst, (np.clip(out, 0, 1)[:, :, ::-1] * 255).round().astype(np.uint8))
print(dst, out.shape)
