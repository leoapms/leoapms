"""Gera a tela de créditos (1920x1080) sobre o último quadro desfocado."""
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1920, 1080
FONTE = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def main(fundo, saida):
    img = Image.open(fundo).convert("RGB")
    s = max(W / img.width, H / img.height)
    bg = img.resize((int(img.width * s) + 1, int(img.height * s) + 1))
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2,
                  (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(18))).enhance(0.4)

    d = ImageDraw.Draw(bg)
    ouro, branco, suave = (255, 214, 102), (255, 255, 255), (235, 225, 210)

    def centro(y, texto, fonte, cor):
        w = d.textbbox((0, 0), texto, font=fonte)[2]
        d.text(((W - w) // 2 + 3, y + 3), texto, font=fonte, fill=(0, 0, 0))  # sombra
        d.text(((W - w) // 2, y), texto, font=fonte, fill=cor)

    centro(250, "The Christmas Star", ImageFont.truetype(SERIF, 96), ouro)
    centro(430, "Made by", ImageFont.truetype(FONTE, 54), suave)
    centro(505, "Alan & Leo", ImageFont.truetype(FONTE, 130), branco)
    centro(740, "Claymation stop-motion created with AI", ImageFont.truetype(FONTE, 44), suave)
    centro(810, "Music: \"Silent Night\" (public domain)", ImageFont.truetype(FONTE, 36), suave)
    bg.save(saida)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
