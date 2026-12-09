# Lista de cortes do vídeo "Meu filho vai trabalhar às férias de dezembro dele comigo. Viagem de barco passageiros"
# (parte, início, fim, velocidade, ganho do áudio, capítulo[, opções])
# Os tempos marcam a frase inteira; scripts/smartcut.py ajusta cada ponta para a pausa depois da fala.
# opções: a0 = início fixo (fala que a transcrição pegou atrasada), bmax = fim máximo (próxima fala colada)
# z = zoom de destaque; ff = selo de acelerado; br = imagem sem fala (b-roll, não ajusta pela fala)
FF = {"ff": 1}; BR = {"br": 1}
HOOK = [
    (7, 9.76, 12.86, 1, 1.0, None, {"z": 1.1}),    # "Vou andar de barco lá no Belém, eu vou."
    (27, 1.84, 3.40, 1, 1.0, None),                 # "Eu amo meu barco"
    (23, 2.22, 5.14, 1, 1.0, None, {"bmax": 5.45}),                 # "Nossa, a gente pode ficar sentado, cara."
    (16, 32.04, 33.56, 1, 1.0, None, {"z": 1.08, "bmax": 33.72}),  # "Cheguei no bebedor."
]
BODY = [
    # 1. Férias com o pai
    (1, 0.0, 3.88, 1, 0.5, "Férias com o pai", BR),
    (2, 0.0, 2.94, 1, 0.5, None, BR),
    (3, 0.0, 4.27, 1, 1.0, None),
    (3, 8.35, 8.81, 1, 1.0, None, {"a0": 7.5}),
    (4, 0.40, 7.02, 1, 1.0, None),
    (5, 3.12, 5.52, 1, 1.0, None),
    (6, 0.0, 10.50, 1, 1.0, None),
    (7, 0.0, 12.86, 1, 1.0, None),
    (7, 18.74, 20.32, 1, 1.0, None, {"z": 1.08}),
    (8, 0.0, 7.68, 1, 1.0, None),
    (8, 10.03, 13.09, 1, 1.0, None, {"a0": 9.6}),
    (8, 16.53, 21.33, 1, 1.0, None),
    # 2. Chegar cedo vale a pena
    (9, 0.0, 16.86, 1, 1.0, "Chegar cedo vale a pena"),
    (10, 0.0, 5.38, 1, 1.0, None),
    (10, 7.02, 14.70, 1, 1.0, None),
    (10, 16.16, 22.30, 1, 1.0, None),
    (10, 23.20, 31.86, 1, 1.0, None),
    (10, 33.44, 39.60, 1, 1.0, None),
    (11, 0.0, 7.92, 1, 1.0, None),
    (12, 11.91, 18.75, 1, 1.0, None, {"a0": 11.3}),
    (12, 26.68, 36.46, 1, 1.0, None, {"a0": 26.3}),
    # 3. Microfone novo!
    (13, 1.14, 27.93, 1, 1.0, "Microfone novo!", {"a0": 0.5, "bmax": 28.1}),
    (14, 0.0, 11.06, 1, 1.0, None),
    (14, 11.20, 18.05, 3, 0.0, None, FF),
    (14, 18.19, 22.09, 1, 1.0, None, {"bmax": 22.3}),
    (14, 31.05, 33.77, 1, 1.0, None),
    (15, 1.44, 7.12, 1, 1.0, None),
    (16, 0.0, 0.80, 1, 1.0, None),
    (16, 4.42, 15.72, 1, 1.0, None),
    (16, 16.0, 25.05, 4, 0.0, None, FF),
    (16, 25.23, 27.39, 1, 1.0, None),
    (16, 31.06, 34.58, 1, 1.0, None, {"z": 1.08}),
    (18, 0.0, 20.42, 1, 1.0, None, {"bmax": 20.62}),
    (18, 24.08, 29.64, 1, 1.0, None),
    (26, 0.05, 13.03, 1, 1.0, None),
    # 4. Conhecendo o barco
    (17, 2.44, 25.14, 1, 1.0, "Conhecendo o barco"),
    (19, 0.21, 10.03, 1, 1.0, None),
    (20, 0.0, 9.38, 1, 1.0, None),
    (20, 17.26, 22.34, 1, 1.0, None),
    (21, 0.0, 10.12, 1, 1.0, None),
    (21, 17.76, 22.18, 1, 1.0, None),
    (22, 0.0, 13.72, 1, 1.0, None),
    (23, 0.08, 16.04, 1, 1.0, None),
    (23, 17.50, 23.96, 1, 1.0, None),
    (23, 33.62, 42.50, 1, 1.0, None, {"bmax": 42.72}),
    (23, 44.78, 52.92, 1, 1.0, None, {"bmax": 52.98}),
    (24, 7.04, 10.02, 1, 1.0, None, {"a0": 6.5}),
    (25, 0.75, 8.93, 1, 1.0, None, {"a0": 0.3}),
    (25, 17.92, 22.90, 1, 1.0, None),
    # 5. Partiu Belém!
    (27, 0.30, 3.40, 1, 1.0, "Partiu Belém!"),
    (28, 0.0, 5.24, 1, 1.0, None),
    (29, 0.0, 8.20, 1, 0.6, None, BR),
    (30, 0.02, 12.23, 1, 1.0, None),
    (31, 0.0, 6.90, 1, 0.5, None, BR),
    (32, 0.0, 7.20, 1, 1.0, None),
    (32, 11.42, 13.38, 1, 1.0, None),
    (33, 0.0, 9.0, 1, 0.5, None, BR),
    (34, 0.0, 6.0, 1, 0.5, None, BR),
    (35, 0.0, 4.9, 1, 0.5, None, BR),
    (36, 0.0, 4.8, 1, 0.5, None, BR),
    (37, 0.0, 8.0, 1, 0.5, None, BR),
    # 6. O Enzo apresenta
    (38, 0.56, 31.38, 1, 1.0, "O Enzo apresenta"),
    (39, 0.0, 7.40, 1, 0.5, None, BR),
    (40, 0.0, 11.40, 1, 0.5, None, BR),
]
RESUMO = "/home/user/ferias/build/resumo.png"; RESUMO_DUR = 9.0
ABERTURA = "/home/user/ferias/abertura.mp4"; ABERTURA_DUR = 8.5
ENCERRAMENTO = "/home/user/ferias/enc.mp4"; ENC_DUR = 12.0
VERT = {11: 0.45, 27: 0.4}
