# EDL do vídeo de 17/12 (carregamento no DF rumo ao Espírito Santo), no estilo simples que o Rafa pediu.
# (parte, início, fim, velocidade, ganho, capítulo, opções)  ganho 1 = trecho com fala (legendado)
# Prévias "Ainda nesse vídeo..." no começo, depois vinheta 8,5 s, corpo na ordem em que ele gravou, encerramento 12 s.
HOOK = [
    (2062, 17.3, 20.1, 1, 1, ""),          # cada pesada ali é mil quilos que desce
    (2066, 30.2, 34.75, 1, 1, ""),         # a gente vai aqui no Santa Maria de Jetibá
    (2073, 0.0, 4.95, 1, 1, ""),           # daqui a pouco ele vai acionar uma sirene
    (2075, 0.0, 1.6, 1, 1, ""),            # aí galera, carregado
]
BODY = [
    (2062, 0.30, 2.6, 1, 1, "Chegando no carregamento"),
    (2062, 5.0, 7.4, 1, 1, ""),
    (2062, 8.2, 10.9, 1, 1, ""),
    (2062, 12.1, 13.7, 1, 1, ""),
    (2062, 14.3, 16.0, 1, 1, ""),
    (2062, 17.3, 20.1, 1, 1, ""),
    (2062, 21.1, 26.0, 1, 1, ""),
    (2062, 27.2, 33.4, 1, 1, ""),
    (2062, 34.6, 41.55, 1, 1, ""),
    (2062, 42.0, 49.55, 1, 1, ""),
    (2065, 0.0, 10.6, 1, 1, "Do DF ao Espírito Santo"),
    (2066, 0.0, 22.3, 1, 1, ""),
    (2066, 23.2, 34.75, 1, 1, ""),
    (2070, 0.0, 4.6, 1, 1, "O carregamento"),
    (2070, 7.9, 9.1, 1, 1, ""),
    (2070, 20.0, 24.0, 1, 0.8, "", {"br": 1}),
    (2072, 0.5, 4.0, 1, 0.8, "", {"br": 1}),
    (2070, 46.9, 50.4, 1, 1, ""),
    (2073, 0.0, 13.1, 1, 1, ""),
    (2073, 15.5, 22.3, 1, 1, ""),
    (2073, 23.7, 24.45, 1, 1, "", {"bmax": 24.45}),
    (2073, 29.0, 34.5, 1, 1, ""),
    (2071, 0.3, 3.6, 1, 0.8, "", {"br": 1}),
    (2074, 0.0, 10.45, 1, 1, "Carregado!"),
    (2075, 0.0, 5.8, 1, 1, ""),
]
ABERTURA = "/home/user/work17/abertura.mp4"; ABERTURA_DUR = 8.5
ENCERRAMENTO = "/home/user/work17/enc.mp4"; ENC_DUR = 12.0
