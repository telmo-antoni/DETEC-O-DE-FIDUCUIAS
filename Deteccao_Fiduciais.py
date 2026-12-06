import os
import csv
import math
import cv2
import matplotlib.pyplot as plt
from tkinter import Tk, filedialog

PCB_X = 260.0
PCB_Y = 95.0


def selecionar_imagem(titulo):
    root = Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    arquivo = filedialog.askopenfilename(title=titulo, filetypes=[("Imagens", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff")])
    root.destroy()

    if not arquivo:
        raise SystemExit("Nenhuma imagem selecionada.")

    img = cv2.imread(arquivo)
    if img is None:
        raise SystemExit(f"Não foi possível abrir a imagem:\n{arquivo}")

    return arquivo, img


def selecionar_fiduciais(img, titulo):
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    fig, ax = plt.subplots(figsize=(16, 7))
    ax.imshow(img_rgb)
    ax.set_title(f"{titulo}\nClique no fiducial INFERIOR ESQUERDO e depois no SUPERIOR DIREITO")
    ax.set_xlabel("X em pixels")
    ax.set_ylabel("Y em pixels")

    pontos = plt.ginput(2, timeout=0)
    plt.close(fig)

    if len(pontos) != 2:
        raise SystemExit("É necessário selecionar os dois fiduciais.")

    return [(float(x), float(y)) for x, y in pontos]


def angulo_linha(p1, p2):
    x1, y1 = p1
    x2, y2 = p2
    return math.degrees(math.atan2(y2 - y1, x2 - x1))


def diferenca_angular(angulo_observado, angulo_referencia):
    return (angulo_observado - angulo_referencia + 180.0) % 360.0 - 180.0


def girar_sem_cortar(img, angulo_cv):
    altura, largura = img.shape[:2]
    centro = (largura / 2.0, altura / 2.0)
    matriz = cv2.getRotationMatrix2D(centro, angulo_cv, 1.0)

    cos_a = abs(matriz[0, 0])
    sin_a = abs(matriz[0, 1])
    nova_largura = int((altura * sin_a) + (largura * cos_a))
    nova_altura = int((altura * cos_a) + (largura * sin_a))

    matriz[0, 2] += (nova_largura / 2.0) - centro[0]
    matriz[1, 2] += (nova_altura / 2.0) - centro[1]

    girada = cv2.warpAffine(img, matriz, (nova_largura, nova_altura), flags=cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    return girada


def mostrar_pontos(img, pontos, nomes, titulo):
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    fig, ax = plt.subplots(figsize=(16, 7))
    ax.imshow(img_rgb)

    for i, (ponto, nome) in enumerate(zip(pontos, nomes)):
        x, y = ponto
        ax.plot(x, y, "ro", markersize=8)
        ax.annotate(nome, (x, y), xytext=(10, -20 if i == 0 else 20), textcoords="offset points",
                    color="yellow", fontsize=10, bbox=dict(facecolor="black", alpha=0.7))

    ax.set_title(titulo)
    ax.axis("off")
    plt.tight_layout()
    plt.show()


arquivo_ref, img_ref = selecionar_imagem("Selecione a imagem de REFERÊNCIA (PCB perfeitamente alinhada)")
pontos_ref = selecionar_fiduciais(img_ref, "IMAGEM DE REFERÊNCIA")
angulo_ref = angulo_linha(pontos_ref[0], pontos_ref[1])

print(f"\nImagem de referência: {os.path.basename(arquivo_ref)}")
print(f"Ângulo da linha de referência: {angulo_ref:.4f}°")

arquivo, img = selecionar_imagem("Selecione a imagem da PCB que será analisada")
altura, largura = img.shape[:2]
print(f"\nImagem analisada: {largura} x {altura} pixels")

pontos = selecionar_fiduciais(img, "IMAGEM A ANALISAR")
angulo_obs = angulo_linha(pontos[0], pontos[1])
rotacao = diferenca_angular(angulo_obs, angulo_ref)
angulo_correcao_cv = rotacao

print("\nRESULTADO DA ANÁLISE")
print("-" * 55)
print(f"Ângulo de referência:       {angulo_ref:+.4f}°")
print(f"Ângulo observado:           {angulo_obs:+.4f}°")
print(f"Rotação em relação à ref.:  {rotacao:+.4f}°")
print(f"Ângulo aplicado no OpenCV:  {angulo_correcao_cv:+.4f}°")

img_corrigida = girar_sem_cortar(img, angulo_correcao_cv)
nomes = ["Inferior esquerdo", "Superior direito"]
resultados = []

for nome, (x_px, y_px) in zip(nomes, pontos):
    x_mm = x_px * PCB_X / largura
    y_mm = (altura - 1 - y_px) * PCB_Y / altura
    resultados.append([nome, round(x_px, 2), round(y_px, 2), round(x_mm, 3), round(y_mm, 3)])

print("\nCOORDENADAS DOS FIDUCIAIS NA IMAGEM ORIGINAL")
print("-" * 55)
for r in resultados:
    print(f"{r[0]}: X = {r[3]:.3f} mm, Y = {r[4]:.3f} mm")

mostrar_pontos(img, pontos, nomes, "Fiduciais selecionados na imagem original")

img_corrigida_rgb = cv2.cvtColor(img_corrigida, cv2.COLOR_BGR2RGB)
plt.figure(figsize=(16, 7))
plt.imshow(img_corrigida_rgb)
plt.title(f"PCB corrigida — rotação aplicada: {angulo_correcao_cv:+.4f}°")
plt.axis("off")
plt.tight_layout()
plt.show()

base, extensao = os.path.splitext(arquivo)
saida_imagem = f"{base}_corrigida{extensao}"
if not cv2.imwrite(saida_imagem, img_corrigida):
    print("Aviso: não foi possível salvar a imagem corrigida.")
else:
    print(f"\nImagem corrigida salva em: {saida_imagem}")

saida_csv = f"{base}_coordenadas.csv"
with open(saida_csv, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f, delimiter=";")
    writer.writerow(["Tipo", "Fiducial", "X_pixel", "Y_pixel", "X_mm", "Y_mm"])
    writer.writerow(["Referência", "Ângulo da linha (graus)", "", "", round(angulo_ref, 4), ""])
    writer.writerow(["Imagem analisada", "Ângulo da linha (graus)", "", "", round(angulo_obs, 4), ""])
    writer.writerow(["Resultado", "Rotação relativa (graus)", "", "", round(rotacao, 4), ""])
    writer.writerow(["Resultado", "Ângulo aplicado no OpenCV (graus)", "", "", round(angulo_correcao_cv, 4), ""])
    writer.writerow([])
    writer.writerow(["Fiducial", "X_pixel", "Y_pixel", "X_mm", "Y_mm"])
    for r in resultados:
        writer.writerow(r)

print(f"CSV salvo em: {saida_csv}")
