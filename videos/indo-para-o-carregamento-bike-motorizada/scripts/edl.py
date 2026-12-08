# Lista de cortes do vídeo "Indo para o carregamento e voltando na bike motorizada"
# (parte, início, fim, velocidade, ganho do áudio, capítulo[, opções])
# opções: z = zoom de destaque; ff = selo de acelerado (tripé/celular sendo ajeitado, trechos sem fala)
FF = {"ff": 1}
HOOK = [
    (29, 4.7, 10.4, 1, 1.0, None, {"z": 1.12}),   # "Vamos lá no QTH, 35 quilômetros aí na pancada"
    (35, 4.6, 7.9, 1, 1.0, None, {"z": 1.12}),    # "porque nós faz média até de bicicleta"
    (38, 0.1, 2.9, 1, 1.0, None),                 # "Olha aí, rapaziada, chegamos"
]
BODY = [
    # 1. Bom dia, rapaziada!
    (1, 0.0, 1.4, 1, 1.0, "Bom dia, rapaziada!"),
    (1, 6.1, 32.7, 1, 1.0, None),
    (1, 32.7, 45.8, 4, 0.0, None, FF),
    (1, 45.8, 53.4, 1, 1.0, None),
    (2, 0.0, 11.7, 4, 0.0, None, FF),
    (2, 11.7, 14.7, 1, 1.0, None),
    (3, 2.0, 7.6, 1, 1.0, None),
    (4, 0.0, 19.9, 1, 1.0, None),
    # 2. Rumo a Mazagão
    (5, 0.2, 12.7, 1, 1.0, "Rumo a Mazagão"),
    (5, 14.0, 23.4, 1, 1.0, None),
    (6, 0.2, 12.6, 1, 1.0, None),
    (6, 13.1, 17.2, 1, 1.0, None),
    (6, 20.3, 24.8, 1, 1.0, None),
    (6, 27.7, 29.2, 1, 1.0, None),
    (6, 35.0, 43.0, 1, 1.0, None),
    (7, 0.0, 24.2, 1, 1.0, None),
    (7, 27.5, 32.0, 1, 1.0, None),
    (7, 32.0, 44.2, 2, 0.3, None, FF),
    (7, 44.2, 46.0, 1, 1.0, None, {"z": 1.08}),
    (7, 46.0, 60.6, 4, 0.0, None, FF),
    (8, 0.6, 2.3, 1, 1.0, None),
    (10, 3.0, 10.2, 1, 1.0, None),
    (11, 0.4, 3.3, 1, 1.0, None),
    (12, 0.0, 9.4, 1, 1.0, None),
    # 3. Na madeireira
    (13, 0.0, 6.1, 2, 0.3, "Chegando na madeireira", FF),
    (14, 0.0, 4.2, 1, 1.0, None),
    (17, 0.0, 4.4, 1, 1.0, None),
    (17, 7.2, 11.9, 1, 1.0, None),
    (18, 0.0, 16.2, 1, 1.0, None),
    (19, 0.0, 8.2, 1, 1.0, None),
    (19, 9.5, 12.7, 1, 1.0, None),
    (19, 13.3, 21.0, 1, 1.0, None),
    (20, 0.0, 2.2, 1, 1.0, None),
    (20, 2.2, 6.0, 3, 0.0, None, FF),
    (20, 6.0, 8.6, 1, 1.0, None),
    (20, 9.8, 11.8, 1, 1.0, None),
    (20, 12.8, 15.6, 1, 1.0, None),
    # 4. Hora do carregamento
    (21, 0.0, 1.8, 1, 1.0, "Hora do carregamento"),
    (21, 1.8, 8.1, 3, 0.0, None, FF),
    (21, 8.1, 9.5, 1, 1.0, None),
    (21, 12.5, 20.2, 1, 1.0, None),
    (22, 0.0, 8.5, 1, 1.0, None),
    (23, 0.0, 3.0, 1, 1.0, None),
    (23, 3.0, 8.3, 3, 0.0, None, FF),
    # 5. A bike motorizada
    (24, 0.0, 14.8, 1, 1.0, "A bike motorizada"),
    (25, 0.0, 35.4, 1, 1.0, None),
    (26, 2.3, 12.8, 1, 1.0, None),
    (27, 0.0, 6.6, 4, 0.0, None, FF),
    (27, 6.6, 8.9, 1, 1.0, None),
    (27, 8.9, 13.0, 4, 0.0, None, FF),
    (27, 13.0, 17.0, 1, 1.0, None),
    (27, 17.0, 21.8, 4, 0.0, None, FF),
    (27, 21.8, 27.4, 1, 1.0, None),
    (27, 27.4, 64.2, 4, 0.0, None, FF),
    (27, 64.2, 67.1, 1, 1.0, None),
    (27, 67.1, 73.5, 4, 0.0, None, FF),
    (28, 0.0, 13.2, 1, 1.0, None),
    (28, 13.2, 15.3, 4, 0.0, None, FF),
    (28, 15.3, 17.9, 1, 1.0, None),
    (28, 17.9, 19.6, 4, 0.0, None, FF),
    (28, 19.6, 21.3, 1, 1.0, None),
    # 6. Partiu Macapá de bike!
    (29, 0.0, 10.4, 1, 1.0, "Partiu Macapá de bike!"),
    (29, 11.9, 17.6, 1, 1.0, None),
    (29, 17.6, 19.0, 4, 0.0, None, FF),
    (29, 19.0, 20.3, 1, 1.0, None, {"z": 1.1}),
    (29, 20.3, 30.9, 3, 0.3, None, FF),
    (30, 0.0, 10.3, 1, 1.0, None),
    (30, 10.3, 16.5, 3, 0.3, None, FF),
    (30, 16.5, 19.2, 1, 1.0, None),
    (30, 19.2, 46.8, 4, 0.0, None, FF),
    (32, 0.0, 11.3, 1, 1.0, None),
    (33, 0.0, 10.0, 3, 0.3, None, FF),
    (33, 10.0, 12.6, 1, 1.0, None),
    (33, 12.6, 16.5, 3, 0.3, None, FF),
    (33, 16.5, 21.0, 1, 1.0, None),
    (33, 21.0, 34.7, 3, 0.3, None, FF),
    (33, 34.7, 36.4, 1, 1.0, None),
    (33, 36.4, 41.8, 4, 0.0, None, FF),
    (34, 0.0, 10.9, 1, 1.0, None),
    (34, 11.9, 34.0, 1, 1.0, None),
    (34, 34.0, 38.0, 1, 0.6, None),
    (35, 0.0, 8.0, 1, 1.0, None, {"z": 1.06}),
    (35, 8.0, 13.2, 3, 0.3, None, FF),
    (36, 0.0, 20.1, 3, 0.3, None, FF),
    (37, 0.0, 6.6, 2, 0.3, None, FF),
    # 7. Chegamos! Compensou?
    (38, 0.0, 11.9, 1, 1.0, "Chegamos! Compensou?"),
    (39, 0.0, 3.0, 1, 1.0, None),
    (39, 3.0, 6.6, 1, 1.0, None),
    (39, 6.6, 9.4, 1, 1.0, None),
    (39, 9.4, 12.4, 4, 0.0, None, FF),
    (39, 12.4, 20.3, 1, 1.0, None),
]
RESUMO = "/home/user/bike/raw/pcapa.jpg"; RESUMO_DUR = 9.0   # foto da bike (40) no resumo
ABERTURA = "/home/user/bike/abertura.mp4"; ABERTURA_DUR = 8.5
ENCERRAMENTO = "/home/user/bike/enc.mp4"; ENC_DUR = 12.0
VERT = {}
