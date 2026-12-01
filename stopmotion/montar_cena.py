"""Monta uma cena de stop motion a partir de quadros numerados (01.png, 02.png...).

Uso: python3 montar_cena.py <pasta_dos_quadros> <duracao_em_segundos> <saida.mp4>

- Saída 1920x1080 a 24 fps (cada quadro é "segurado" pelo tempo necessário).
- O quadro fica centralizado sobre uma versão desfocada dele mesmo (preenche o 16:9).
- Efeito stop motion: a cada 2 quadros de vídeo há um leve tremido de câmera
  e uma pequena variação de luz, como fotos tiradas à mão.
"""
import glob
import random
import subprocess
import sys

from PIL import Image, ImageEnhance, ImageFilter

W, H, FPS = 1920, 1080, 24


def compor(img):
    img = img.convert("RGB")
    # fundo: a própria imagem ampliada, desfocada e escurecida
    s = max(W / img.width, H / img.height)
    bg = img.resize((int(img.width * s) + 1, int(img.height * s) + 1))
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2,
                  (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(40))).enhance(0.55)
    # frente: imagem inteira, um pouco maior que a tela para sobrar margem p/ tremido
    s = (H + 24) / img.height
    fg = img.resize((int(img.width * s), H + 24), Image.LANCZOS)
    return bg, fg


def main(pasta, dur, saida):
    quadros = sorted(glob.glob(f"{pasta}/*.png") + glob.glob(f"{pasta}/*.jpg"))
    total = int(round(dur * FPS))
    por_quadro = total / len(quadros)
    rnd = random.Random(7)
    compostos = [compor(Image.open(q)) for q in quadros]

    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
         "-pix_fmt", "yuv420p", "-crf", "18", saida],
        stdin=subprocess.PIPE)

    dx = dy = 0
    luz = 1.0
    for n in range(total):
        bg, fg = compostos[min(int(n / por_quadro), len(quadros) - 1)]
        if n % 2 == 0:  # "on twos": muda o tremido a cada 2 quadros
            dx, dy = rnd.randint(-5, 5), rnd.randint(-5, 5)
            luz = 1 + rnd.uniform(-0.025, 0.025)
        tela = bg.copy()
        tela.paste(fg, ((W - fg.width) // 2 + dx, -12 + dy))
        tela = ImageEnhance.Brightness(tela).enhance(luz)
        ff.stdin.write(tela.tobytes())
    ff.stdin.close()
    ff.wait()
    print(f"{saida}: {len(quadros)} quadros, {dur}s")


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]), sys.argv[3])
