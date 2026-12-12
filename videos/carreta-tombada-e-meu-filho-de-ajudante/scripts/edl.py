# Lista de cortes do vídeo "Enzo de ajudante: carreta tombada, fila e a manobra mais apertada" (brutos parte 1..35)
# (parte, início, fim, velocidade, ganho do áudio, capítulo[, opções])
# Os tempos marcam a frase inteira; scripts/smartcut.py ajusta cada ponta para a pausa depois da fala.
# opções: a0 = início fixo, bmax = fim máximo (próxima fala colada), z = zoom de destaque,
# ff = selo de acelerado, br = imagem sem fala (b-roll, não ajusta pela fala)
FF = {"ff": 1}; BR = {"br": 1}
HOOK = [
    (2, 8.7, 13.1, 1, 1.0, None),                      # "Acidente lá na frente. E tem uma carreta virada ali também"
    (30, 42.2, 48.4, 1, 1.0, None, {"z": 1.08}),      # "talvez no vídeo não pareça uma manobra tão apertada, mas vai por mim que é"
    (26, 7.2, 13.4, 1, 1.0, None, {"z": 1.08, "bmax": 13.47}),       # Enzo: "Deixa eu ligar pra minha mãe" / "Depois você liga, tô gravando o vídeo"
    (32, 1.1, 3.0, 1, 1.0, None),                      # "Olha o Enzo aí trabalhando"
]
BODY = [
    # 1. Bom dia de Guaraí
    (1, 10.3, 18.0, 1, 1.0, "Bom dia de Guaraí"),
    (1, 22.0, 29.4, 1, 1.0, None),
    (1, 53.2, 57.1, 1, 1.0, None),
    (1, 97.0, 109.4, 1, 1.0, None),
    (1, 118.6, 131.0, 1, 1.0, None),
    (1, 138.8, 157.3, 1, 1.0, None, {"z": 1.06}),
    (1, 173.7, 180.6, 1, 1.0, None),
    (1, 191.2, 204.8, 1, 1.0, None),
    # 2. Carreta tombada e 4 km de fila
    (2, 0.0, 2.3, 1, 1.0, "Carreta tombada e 4 km de fila"),
    (2, 8.7, 13.1, 1, 1.0, None),
    (2, 19.6, 28.0, 1, 1.0, None),
    (3, 17.4, 27.1, 1, 1.0, None),
    (4, 0.5, 29.0, 1, 1.0, None),
    (5, 0.0, 12.2, 1, 1.0, None),
    (6, 0.3, 7.2, 1, 1.0, None),
    (6, 11.6, 22.0, 1, 1.0, None),
    (6, 24.9, 28.8, 1, 1.0, None),
    (7, 28.2, 34.5, 1, 1.0, None),
    (7, 36.7, 57.4, 1, 1.0, None),
    (7, 60.4, 70.3, 1, 1.0, None),
    # 3. Talismã e a BR-153 duplicada
    (8, 0.0, 13.0, 1, 1.0, "Talismã e a BR-153 duplicada"),
    (8, 15.4, 30.4, 1, 1.0, None, {"bmax": 30.5}),
    (8, 37.5, 46.1, 1, 1.0, None),
    (10, 0.0, 18.7, 1, 1.0, None),
    # 4. Posto fiscal na divisa
    (11, 0.4, 20.3, 1, 1.0, "Posto fiscal na divisa"),
    (12, 0.1, 6.4, 1, 1.0, None),
    (12, 9.6, 15.7, 1, 1.0, None),
    (12, 25.6, 27.0, 1, 1.0, None),
    (12, 28.1, 34.5, 1, 1.0, None),
    (13, 0.1, 15.4, 1, 1.0, None),
    (14, 1.0, 8.3, 1, 1.0, None),
    (15, 0.0, 8.1, 1, 1.0, None),
    (16, 3.0, 9.0, 1, 0.5, None, BR),
    ("foto", 0, 0, 1, 1.0, None, {"dur": 5.0}),        # selfie do Rafa com o Enzo (parte 18)
    # 5. BR-080: montanha-russa e dormentes
    (19, 0.3, 7.1, 1, 1.0, "BR-080: montanha-russa e dormentes"),
    (19, 12.8, 15.3, 1, 1.0, None),
    (19, 33.0, 39.2, 1, 1.0, None),
    (20, 0.0, 15.9, 1, 1.0, None),
    (21, 0.0, 15.7, 1, 1.0, None),
    (22, 0.0, 12.9, 1, 1.0, None),
    (23, 17.8, 27.3, 1, 1.0, None),
    (23, 51.3, 62.8, 1, 1.0, None),
    # 6. Chegando no cliente
    (25, 0.0, 5.7, 1, 1.0, "Chegando no cliente"),
    (26, 7.2, 20.0, 1, 1.0, None),
    (27, 0.0, 15.4, 1, 1.0, None),
    (27, 37.5, 42.5, 1, 1.0, None),
    (28, 0.0, 16.8, 1, 1.0, None),
    (29, 0.1, 12.0, 1, 1.0, None),
    (29, 18.9, 37.6, 1, 1.0, None, {"bmax": 37.64}),
    (29, 38.5, 46.5, 1, 1.0, None, {"a0": 37.6}),
    # 7. A manobra mais apertada
    (30, 11.2, 16.2, 1, 1.0, "A manobra mais apertada"),
    (30, 25.5, 54.4, 1, 1.0, None),
    (30, 57.5, 78.2, 1, 1.0, None),
    (30, 78.6, 101.8, 6, 0.0, None, FF),
    (30, 102.1, 106.8, 1, 1.0, None),
    (30, 107.2, 135.8, 6, 0.0, None, FF),
    (30, 136.2, 141.4, 1, 1.0, None),
    (30, 141.8, 157.0, 6, 0.0, None, FF),
    (30, 157.3, 159.0, 1, 1.0, None),
    (30, 159.4, 170.0, 6, 0.0, None, FF),
    (30, 170.4, 189.2, 1, 1.0, None),
    (30, 189.6, 208.6, 6, 0.0, None, FF),
    (30, 208.9, 216.3, 1, 1.0, None),
    # 8. Enzo na descarga
    (32, 0.0, 30.0, 1, 1.0, "Enzo na descarga"),
    (31, 0.0, 3.75, 1, 0.6, None, BR),
    (33, 0.0, 4.35, 1, 1.0, None),
    (34, 0.0, 9.25, 1, 1.0, None),
    (35, 0.0, 13.6, 1, 1.0, None),
    (35, 26.1, 45.3, 1, 1.0, None),
    (35, 55.5, 69.2, 1, 1.0, None),
    (35, 81.9, 89.3, 1, 1.0, None),
    # despedida (o Rafa grava com o Enzo na cabine)
    (17, 1.0, 20.4, 1, 1.0, None),
]
FOTO = "/home/user/work/bruto/parte 18.jpeg"
RESUMO = "/home/user/work/build/resumo.png"; RESUMO_DUR = 9.0
ABERTURA = "/home/user/work/abertura.mp4"; ABERTURA_DUR = 8.5
ENCERRAMENTO = "/home/user/work/enc.mp4"; ENC_DUR = 12.0
VERT = {31: 0.42, 33: 0.45, 34: 0.4}
NIGHT = {}
