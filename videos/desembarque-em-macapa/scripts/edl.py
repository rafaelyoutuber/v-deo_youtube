# Lista de cortes do vídeo "Desembarque em Macapá"  (parte, início, fim, velocidade, ganho do áudio, capítulo)
# Partes 1-4 e 7 são só imagem (vento/motor): áudio baixo e um pouco aceleradas.
HOOK = [
    (9, 0.0, 3.3, 1, 1.0, None),      # "Tá saindo aqui, rapaziada. Desembarcando aqui no Macapá."
    (8, 0.0, 3.2, 1, 1.0, None),      # "Olha a rampa já está no lugar ali, estamos na posição"
    (1, 4.0, 6.6, 1, 0.4, None),      # navio gigante
    (10, 3.3, 5.6, 1, 1.0, None),     # "Vamos pegar a nota ali agora"
]
BODY = [
    (1, 0.0, 15.2, 1.25, 0.35, "Navegando rumo ao Amapá"),
    (2, 0.0, 10.5, 1.25, 0.35, None),
    (3, 0.0, 13.4, 1.25, 0.35, None),
    (4, 0.0, 14.5, 1.25, 0.35, None),
    (5, 0.0, 24.0, 1, 1.0, "Hora de encostar"),
    (6, 0.0, 19.2, 1, 1.0, None),
    (6, 19.2, 40.5, 1.5, 0.45, None),
    (7, 0.0, 13.0, 1.25, 0.35, None),
    (8, 0.0, 4.0, 1, 1.0, "Desembarque!"),
    (8, 4.0, 21.4, 1.5, 0.5, None),
    (8, 21.4, 24.2, 1, 1.0, None),
    (8, 24.2, 28.7, 1.5, 0.5, None),
    (9, 0.0, 19.16, 1, 1.0, None),
    (10, 0.0, 9.37, 1, 1.0, "Pegando as notas"),
]
ABERTURA = "/home/user/macapa/abertura.mp4"; ABERTURA_DUR = 8.5
ENCERRAMENTO = "/home/user/macapa/enc.mp4"; ENC_DUR = 12.0
