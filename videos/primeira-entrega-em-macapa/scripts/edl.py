# Lista de cortes do vídeo "Primeira entrega em Macapá"
# (parte, início, fim, velocidade, ganho do áudio, capítulo[, opções])
# opções: z = zoom de destaque (punch-in) no trecho; ff = selo de "acelerado"
HOOK = [
    (15, 16.0, 17.6, 1, 1.0, None, {"z": 1.12}),   # "Vai começar o show."
    (20, 4.3, 6.1, 1, 1.0, None, {"z": 1.15}),     # "Aqui é o cachorro louco."
    (10, 0.0, 4.7, 1, 1.0, None),                  # "o Baiano me informou que a gente vai conseguir fazer as duas entregas hoje"
    (25, 1.8, 3.9, 1, 1.0, None),                  # "uma entrega já foi"
]
BODY = [
    # 1. Bom dia, Macapá
    (1, 0.0, 4.5, 1, 1.0, "Bom dia, Macapá!"),
    (1, 6.6, 31.9, 1, 1.0, None),
    (2, 0.0, 15.9, 1, 1.0, None),
    (2, 22.3, 42.6, 1, 1.0, None),
    (2, 44.4, 56.6, 1, 1.0, None),
    (3, 12.0, 23.3, 1, 1.0, None),
    (3, 23.6, 34.7, 1, 1.0, None),
    # 2. O Trevão
    (6, 0.0, 16.9, 1, 1.0, "O Trevão"),
    (6, 17.0, 27.0, 2.5, 0.3, None, {"ff": 1}),
    (6, 44.6, 50.4, 1, 1.0, None),
    (7, 0.0, 5.6, 1, 1.0, None),
    (7, 10.3, 12.0, 1, 1.0, None),
    (7, 20.1, 22.3, 1, 1.0, None),
    (8, 1.0, 4.0, 1.5, 0.4, None),
    (8, 8.9, 11.2, 1, 1.0, None),
    (9, 0.0, 8.0, 1, 1.0, None),
    # 3. Duas entregas hoje
    (10, 0.0, 28.9, 1, 1.0, "Duas entregas num dia só?"),
    (11, 0.0, 17.0, 1, 1.0, None),
    (13, 2.7, 10.0, 1, 1.0, None),
    # 4. Primeiro cliente
    (14, 0.0, 10.3, 1, 1.0, "Primeiro cliente"),
    (14, 13.5, 18.5, 1, 1.0, None),
    (15, 8.8, 11.0, 1, 1.0, None),
    (15, 16.0, 17.6, 1, 1.0, None, {"z": 1.12}),
    (15, 18.4, 21.6, 1, 1.0, None),
    (16, 0.0, 31.6, 1, 1.0, None),
    (17, 3.0, 9.0, 2, 0.3, None, {"ff": 1}),
    (18, 0.0, 17.3, 1, 1.0, None),
    (19, 0.8, 13.8, 1, 1.0, None),
    (20, 0.0, 8.0, 1, 1.0, None),
    (20, 11.3, 12.6, 1, 1.0, None, {"z": 1.15}),
    (20, 15.0, 19.8, 1, 1.0, None),
    (21, 0.0, 99.3, 5, 0.0, None, {"ff": 1}),
    (22, 0.0, 13.9, 2, 0.3, None, {"ff": 1}),
    (23, 0.0, 4.5, 1, 1.0, None),
    (23, 7.6, 17.8, 1, 1.0, None),
    (24, 0.0, 19.0, 1, 1.0, None),
    # 5. Entrega feita
    (25, 0.0, 13.6, 1, 1.0, "Entrega feita!"),
    (26, 0.0, 13.0, 1, 1.0, None),
    (26, 19.9, 29.3, 1, 1.0, None),
    (27, 0.0, 8.0, 1, 1.0, None),
    (28, 0.0, 10.8, 1, 1.0, None),
]
ABERTURA = "/home/user/entrega/abertura.mp4"; ABERTURA_DUR = 8.5
ENCERRAMENTO = "/home/user/entrega/enc.mp4"; ENC_DUR = 12.0
VERT = {22: 0.55}   # partes 9:16 -> tela cheia (altura relativa do centro do recorte)
