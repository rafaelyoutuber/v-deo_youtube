# Lista de cortes do vídeo "mostrando pro meu filho como eu faço"
# (parte, início, fim, velocidade, ganho do áudio, capítulo[, opções])
# Os tempos marcam a frase inteira; scripts/smartcut.py ajusta cada ponta para a pausa depois da fala.
# opções: a0 = início fixo, bmax = fim máximo (próxima fala colada), z = zoom de destaque,
# ff = selo de acelerado, br = imagem sem fala (b-roll, não ajusta pela fala)
FF = {"ff": 1}; BR = {"br": 1}
HOOK = [
    (35, 51.0, 53.2, 1, 1.0, None, {"z": 1.1}),     # "Ó, galerinha, aqui tá meu pai, tá entregando."
    (7, 2.5, 6.9, 1, 1.0, None),                     # "Bate forte, pode bater forte. Tá vendo?"
    (6, 22.8, 27.6, 1, 1.0, None, {"z": 1.08, "bmax": 27.85}),  # "Se ele ficar muito redondo, muito bochechudo, é sinal que ele vai estar baixo"
    (40, 3.9, 5.7, 1, 1.0, None),                    # "Olha aí, pesado"
]
BODY = [
    # 1. Acordando às 5 da manhã
    (1, 9.4, 21.3, 1, 1.0, "Acordando às 5 da manhã"),
    (2, 16.7, 25.1, 1, 1.0, None),
    (3, 0.0, 5.0, 1, 1.0, None),
    (3, 8.9, 17.2, 1, 1.0, None),
    # 2. Ligando o caminhão
    (4, 3.4, 7.8, 1, 1.0, "Ligando o caminhão"),
    (4, 13.5, 28.0, 1, 1.0, None),
    (4, 30.0, 33.7, 1, 1.0, None),
    (4, 34.9, 42.8, 1, 1.0, None),
    (4, 43.6, 50.8, 2, 0.0, None, FF),
    (4, 51.3, 55.3, 1, 1.0, None),
    (4, 56.4, 65.4, 1, 1.0, None),
    (4, 70.1, 77.1, 1, 1.0, None),
    # 3. Conferindo os pneus
    (5, 0.0, 10.9, 1, 1.0, "Conferindo os pneus"),
    (6, 10.5, 37.5, 1, 1.0, None),
    (6, 39.0, 49.2, 1, 1.0, None),
    (7, 2.5, 6.9, 1, 1.0, None),
    (7, 9.0, 10.9, 1, 1.0, None),
    (9, 5.0, 14.0, 1, 1.0, None),
    (10, 0.0, 14.8, 1, 1.0, None),
    (10, 20.1, 25.1, 1, 1.0, None),
    (11, 0.0, 2.1, 1, 1.0, None),
    (13, 13.1, 39.8, 1, 1.0, None),
    # 4. Pé na estrada com o Enzo
    (15, 1.2, 14.3, 1, 1.0, "Pé na estrada com o Enzo"),
    (16, 6.6, 20.2, 1, 1.0, None, {"bmax": 20.35}),
    (16, 36.3, 38.6, 1, 1.0, None, {"bmax": 38.7}),
    (17, 0.5, 5.7, 1, 1.0, None),
    (17, 10.9, 12.9, 1, 1.0, None),
    (17, 19.3, 23.1, 1, 1.0, None),
    (17, 27.5, 35.2, 1, 1.0, None),
    (17, 36.1, 42.7, 1, 1.0, None, {"bmax": 43.2}),
    (17, 49.8, 53.2, 1, 1.0, None),
    (18, 9.1, 17.8, 1, 1.0, None),
    (18, 24.8, 27.0, 1, 1.0, None),
    # 5. Café na Vila Ligação
    (19, 0.4, 11.4, 1, 1.0, "Café na Vila Ligação"),
    (20, 0.0, 4.4, 1, 1.0, None),
    (21, 0.0, 8.0, 1, 1.0, None),
    (22, 0.0, 9.0, 1, 1.0, None),
    # 6. Pneu solteiro e um herói da estrada
    (24, 1.0, 7.5, 1, 1.0, "Pneu solteiro e um herói da estrada"),
    (24, 10.0, 19.1, 1, 1.0, None),
    (24, 21.1, 27.5, 1, 1.0, None),
    (24, 29.4, 34.7, 1, 1.0, None),
    (25, 0.3, 13.4, 1, 1.0, None),
    (26, 0.0, 2.3, 1, 1.0, None),
    (27, 0.0, 14.9, 1, 1.0, None),
    (49, 0.0, 9.45, 1, 0.5, None, BR),
    # 7. Enzo entrega a nota
    (28, 6.9, 9.8, 1, 1.0, "Enzo entrega a nota"),
    (28, 13.7, 23.7, 1, 1.0, None),
    (29, 3.9, 10.1, 1, 1.0, None),
    (31, 0.9, 10.3, 1, 1.0, None),
    (32, 4.9, 20.2, 1, 1.0, None),
    (33, 0.0, 4.9, 1, 1.0, None),
    (35, 19.5, 26.4, 1, 1.0, None),
    (35, 29.6, 34.7, 1, 1.0, None),
    (35, 40.8, 53.2, 1, 1.0, None),
    (35, 58.1, 65.6, 1, 1.0, None),
    # 8. Subindo na balança
    (36, 0.0, 14.6, 1, 1.0, "Subindo na balança"),
    (37, 0.0, 2.6, 1, 1.0, None),
    (37, 6.3, 7.7, 1, 1.0, None),
    (37, 16.7, 31.8, 1, 1.0, None),
    (37, 34.4, 38.5, 1, 1.0, None),
    (38, 5.3, 13.7, 1, 1.0, None),
    (39, 0.2, 2.0, 1, 1.0, None),
    ("foto", 0, 0, 1, 1.0, None, {"dur": 5.0}),       # foto do caminhão na balança
    (40, 1.0, 13.2, 1, 1.0, None),
    # 9. Entrando no Maranhão
    (41, 0.0, 6.6, 1, 1.0, "Entrando no Maranhão"),
    (43, 1.4, 4.9, 1, 1.0, None),
    (44, 0.3, 5.4, 1, 0.5, None, BR),
    (45, 1.0, 8.4, 1, 0.5, None, BR),
    (46, 0.0, 9.2, 1, 1.0, None),
    (47, 0.3, 11.8, 1, 1.0, None),
    (48, 0.9, 13.0, 1, 1.0, None),
]
FOTO = "/home/user/work/bruto/pbalanca.jpeg"
RESUMO = "/home/user/work/build/resumo.png"; RESUMO_DUR = 9.0
ABERTURA = "/home/user/work/abertura.mp4"; ABERTURA_DUR = 8.5
ENCERRAMENTO = "/home/user/work/enc.mp4"; ENC_DUR = 12.0
VERT = {44: 0.5}
# brutos de madrugada: clareia (gamma) para enxergar o Enzo e os pneus
NIGHT = {2: 1.35, 3: 1.3, 5: 1.15, 6: 1.5, 7: 1.5, 8: 1.5, 9: 1.3, 10: 1.4, 11: 1.45, 12: 1.45, 13: 1.25}
